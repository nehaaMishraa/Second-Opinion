from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    cases = db.relationship('MedicalCase', backref='author', lazy=True)

class MedicalCase(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    past_history = db.Column(db.Text, nullable=False) 
    current_recommendation = db.Column(db.Text, nullable=False) 
    patient_preferences = db.Column(db.Text, nullable=True) 
    ai_analysis = db.Column(db.Text) 
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # NEW: Link to all chat messages for this case
    messages = db.relationship('CaseMessage', backref='case', lazy=True, cascade="all, delete-orphan")

# NEW: Model to store follow-up chat history
class CaseMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(db.Integer, db.ForeignKey('medical_case.id'), nullable=False)
    role = db.Column(db.String(50), nullable=False) # Will be either 'user' or 'ai'
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)