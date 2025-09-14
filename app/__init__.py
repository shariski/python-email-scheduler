from flask import Flask
from .config import Config
from .db import db
from .migrate import migrate
from .mail import mail

def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db=db)
    mail.init_app(app)
    
    from .routes import register_routes
    register_routes(app)

    return app