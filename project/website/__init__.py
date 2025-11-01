from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from os import path
from flask_login import LoginManager
from flask_mail import Mail, Message

mail = Mail()

db = SQLAlchemy()
DB_NAME = "database.db"

def create_app():
  app = Flask(__name__)
  app.config["SECRET_KEY"] = "METCHHHH"
  app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_NAME}"
  app.config['MAIL_SERVER'] = 'smtp.gmail.com'
  app.config['MAIL_PORT'] = 465
  app.config['MAIL_PASSWORD'] = 'hidl gfac uezq zazz'
  app.config['MAIL_USERNAME'] = 'Nehemiahdamian@gmail.com'
  app.config['MAIL_USE_TLS'] = False
  app.config['MAIL_USE_SSL'] = True

  mail.init_app(app)


  db.init_app(app)


  from .admin import admin
  from .user import user

  app.register_blueprint(admin, url_prefix = "/")
  app.register_blueprint(user, url_prefix = "/")

  from .models import Admin

  with app.app_context():
      create_database()


  login_manager = LoginManager()
  login_manager.login_view = 'admin.login'
  login_manager.init_app(app)

  @login_manager.user_loader
  def load_user(id):
    return Admin.query.get(int(id))

  return app

def create_database():
    # Create tables only if the database file doesn't exist
    if not path.exists(DB_NAME):
        db.create_all()
        print("Database created")




