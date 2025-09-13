import time
from flask import Flask, jsonify, request
from worker.db import db
from worker.models import Users
from worker.worker import queue_worker
from flask_migrate import Migrate
import threading

migrate = Migrate()

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_pyfile("config.py", silent=True)

    db.init_app(app)
    migrate.init_app(app, db)
    
    threading.Thread(target=queue_worker, args=(app,), daemon=True).start()

    return app