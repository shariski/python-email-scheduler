import threading
from flask import Flask, jsonify, request
from worker.db import db
from worker.worker import queue_worker
from worker.migrate import migrate
from worker.email import mail

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_pyfile("config.py", silent=True)

    db.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)
    
    threading.Thread(target=queue_worker, args=(app,), daemon=True).start()

    return app