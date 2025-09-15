from datetime import datetime, timezone, timedelta
from app.models import EmailQueue
from app.db import db

def dequeue(limit=10):
    now = datetime.now(timezone.utc) 

    with db.session() as session, session.begin():
        tasks = (
            session.query(EmailQueue.id, EmailQueue.email_subject, EmailQueue.email_content, EmailQueue.status, EmailQueue.timestamp, EmailQueue.retries, EmailQueue.executions)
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

def save_task(data):
    task = EmailQueue(**data)
    with db.session() as session, session.begin():
        session.add(task)
    
    return data

def get_queues(status="pending", limit=100):
    with db.session() as session, session.begin():
        tasks = (
            session.query(EmailQueue.id, EmailQueue.event_id, EmailQueue.email_subject, EmailQueue.email_content, EmailQueue.status, EmailQueue.timestamp, EmailQueue.retries, EmailQueue.executions, EmailQueue.created_at)
            .filter(EmailQueue.status == status)
            .order_by(EmailQueue.timestamp.asc())
            .limit(limit)
            .all()
        )

        return tasks