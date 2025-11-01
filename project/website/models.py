from . import db
from flask_login import UserMixin
from sqlalchemy.sql import func
import pytz
from datetime import datetime
from pytz import timezone



class User_regs(db.Model):
  id = db.Column(db.Integer, primary_key = True)
  fullname = db.Column(db.String(100))
  student_id = db.Column(db.Integer)
  logs = db.relationship('StudentLog', backref='user')  
  archived = db.Column(db.Boolean, default=False)

  
  def __repr__(self) -> str:
    return f"Task{self.id}"


local_timezone = pytz.timezone('Asia/Manila')

class StudentLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    activity = db.Column(db.String(255))
    timestamp = db.Column(db.DateTime, default=datetime.now(local_timezone))
    time_out = db.Column(db.DateTime, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user_regs.student_id'), nullable=False)
    def __repr__(self) -> str:
        return f"Task{self.id}"

class Admin(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique = True)
    password = db.Column(db.String(150))
    first_name = db.Column(db.String(150))
    

    
   