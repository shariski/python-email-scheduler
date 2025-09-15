from .index import index_bp
from .users import users_bp
from .auth import auth_bp
from .email import email_bp

def register_routes(app):
    app.register_blueprint(index_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(email_bp)
