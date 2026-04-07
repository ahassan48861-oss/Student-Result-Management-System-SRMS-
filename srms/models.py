from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class Admin(UserMixin, db.Model):
    __tablename__ = 'admin'
    id            = db.Column(db.Integer, primary_key=True)
    username      = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

class Student(db.Model):
    __tablename__ = 'students'
    id            = db.Column(db.Integer, primary_key=True)
    roll_number   = db.Column(db.String(30), unique=True, nullable=False)
    name          = db.Column(db.String(120), nullable=False)
    class_name    = db.Column(db.String(60), nullable=False)
    section       = db.Column(db.String(20))
    date_of_birth = db.Column(db.String(20))
    contact       = db.Column(db.String(30))
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    results       = db.relationship('Result', backref='student', lazy=True, cascade='all, delete-orphan')

class Subject(db.Model):
    __tablename__ = 'subjects'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    total_marks = db.Column(db.Integer, nullable=False)
    pass_marks  = db.Column(db.Integer, nullable=False)
    results     = db.relationship('Result', backref='subject', lazy=True, cascade='all, delete-orphan')

class Result(db.Model):
    __tablename__ = 'results'
    id             = db.Column(db.Integer, primary_key=True)
    student_id     = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    subject_id     = db.Column(db.Integer, db.ForeignKey('subjects.id'), nullable=False)
    marks_obtained = db.Column(db.Integer, nullable=False)
    grade          = db.Column(db.String(5))
    grade_points   = db.Column(db.Float)
    status         = db.Column(db.String(10))
