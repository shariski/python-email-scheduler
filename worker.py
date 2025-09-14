from dotenv import load_dotenv
load_dotenv()

from app import create_app
from app.workers.email_worker import start_email_worker

app = create_app()

if __name__ == "__main__":
    start_email_worker(app)