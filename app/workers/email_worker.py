import threading
import time

from app.services import send_email, enqueue, dequeue, reset, acknowledge

def worker_loop(app):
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

                    success = send_email(task)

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

def start_email_worker(app):
    t = threading.Thread(target=worker_loop, args=(app,), daemon=True)
    t.start()
    t.join()