import time
import requests

from datetime import datetime, timedelta, timezone
from worker.models import EmailQueue
from worker.db import db
from worker.email import send_email
from sqlalchemy import update, select, exists

def dequeue(limit=10):
    now = datetime.now(timezone.utc) 

    with db.session() as session, session.begin():
        tasks = (
            session.query(EmailQueue.id, EmailQueue.status, EmailQueue.timestamp, EmailQueue.retries, EmailQueue.executions)
            .filter(
                EmailQueue.status == "pending", 
                EmailQueue.timestamp <= now
            )
            .order_by(EmailQueue.timestamp.asc())
            .limit(limit)
            .with_for_update(skip_locked=True)
            .all()
        )

        if not tasks:
            return []

        ids = [task.id for task in tasks]
        session.query(EmailQueue).filter(
            EmailQueue.id.in_(ids)
        ).update(
            {EmailQueue.executions: EmailQueue.executions + 1, EmailQueue.status: "process"}, 
            synchronize_session=False
        )

        return tasks

def enqueue(tasks):
    with db.session() as session, session.begin():
        for task in tasks:
            delay_minutes = min(2 ** task.retries, 60)
            session.query(EmailQueue).filter(
                EmailQueue.id == task.id
            ).update(
                {
                    EmailQueue.retries: EmailQueue.retries + 1,
                    EmailQueue.status: "pending",
                    EmailQueue.timestamp: datetime.now(timezone.utc) + timedelta(minutes=delay_minutes)
                }, 
                synchronize_session=False
            )

def reset():
    with db.session() as session, session.begin():
        session.query(EmailQueue).filter(
            EmailQueue.status == "process"
        ).update(
            {EmailQueue.status: "pending"},
            synchronize_session=False
        )

def acknowledge(ids):
    with db.session() as session, session.begin():
        session.query(EmailQueue).filter(
            EmailQueue.id.in_(ids)
        ).update(
            {EmailQueue.status: "success"}, 
            synchronize_session=False
        )

def queue_worker(app):
    with app.app_context():
        reset()
        while True:
            tasks = dequeue()

            if not tasks:
                print("No tasks found. Sleeping for 10 seconds.")
                time.sleep(10)
                continue

            success_ids = []
            failed_tasks = []

            for task in tasks:
                try:
                    print(f"Processing task ID: {task.id}")
                    print(task)

                    payload = { "id": task.id }
                    success = send_email(payload)

                    if not success:
                        raise Exception("Failed to send email")

                    success_ids.append(task.id)
                except Exception as e:
                    print(f"Bad response: {e}")
                    failed_tasks.append(task)
            
            if len(failed_tasks) > 0:
                enqueue(failed_tasks)

            if len(success_ids) > 0:
                acknowledge(success_ids)

            print("Worker loop completed.")

            time.sleep(1)