from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

# Association tables
participant_sports = db.Table('participant_sports',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('sport_id', db.Integer, db.ForeignKey('sport.id'), primary_key=True)
)

team_members = db.Table('team_members',
    db.Column('user_id', db.Integer, db.ForeignKey('user.id'), primary_key=True),
    db.Column('team_id', db.Integer, db.ForeignKey('team.id'), primary_key=True)
)

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(60), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    approval_status = db.Column(db.String(20), default='Pending') 
    is_blocked = db.Column(db.Boolean, default=False) # Admin control
    
    # Profile Details
    past_achievements = db.Column(db.Text, nullable=True) # For participants
    expertise = db.Column(db.Text, nullable=True) # For coaches
    availability = db.Column(db.String(100), nullable=True)
    
    # FIX: Removed lazy='dynamic' so Jinja |length filter works perfectly
    registered_sports = db.relationship('Sport', secondary=participant_sports, backref=db.backref('participants'))
    teams = db.relationship('Team', secondary=team_members, backref=db.backref('players'))

class Sport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    coach_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=True)
    coach = db.relationship('User', foreign_keys=[coach_id], backref='managed_sport')

class Team(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    sport_id = db.Column(db.Integer, db.ForeignKey('sport.id'), nullable=False)
    coach_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    wins = db.Column(db.Integer, default=0) # For Leaderboard

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    date = db.Column(db.String(50), nullable=False)
    sport_id = db.Column(db.Integer, db.ForeignKey('sport.id'), nullable=False)
    sport = db.relationship('Sport', backref='events')

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    sender = db.relationship('User', foreign_keys=[sender_id])
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)