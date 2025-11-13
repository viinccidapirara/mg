from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from app.models import db, User
from app.routes.main import bp as main_bp
from app.routes.auth import bp as auth_bp
from app.routes.wallet import bp as wallet_bp
from app.routes.ads import bp as ads_bp
from app.routes.admin import bp as admin_bp
from config import Config

login_manager = LoginManager()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def create_app(config_name=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    db.init_app(app)
    Migrate(app, db)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(wallet_bp)
    app.register_blueprint(ads_bp)
    app.register_blueprint(admin_bp)
    return app