from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone

db = SQLAlchemy()

class Teacher(db.Model):
    id         = db.Column(db.Integer, primary_key=True)
    username   = db.Column(db.String(80), unique=True, nullable=False)
    password   = db.Column(db.String(200), nullable=False)
    name       = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)

class Student(db.Model):
    id             = db.Column(db.Integer, primary_key=True)
    roll_number    = db.Column(db.String(20), unique=True, nullable=False)
    name           = db.Column(db.String(100), nullable=False)
    parent_mobile  = db.Column(db.String(15), nullable=False)
    department     = db.Column(db.String(100), nullable=False)
    semester       = db.Column(db.Integer, nullable=False)

    attendances    = db.relationship('Attendance', backref='student', lazy=True)
    notifications  = db.relationship('Notification', backref='student', lazy=True)

class Attendance(db.Model):
    id             = db.Column(db.Integer, primary_key=True)
    student_id     = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    subject        = db.Column(db.String(100), nullable=False)
    lecture_number = db.Column(db.Integer, nullable=False)
    date           = db.Column(db.Date, nullable=False)
    status         = db.Column(db.String(10), nullable=False)  # 'Present' or 'Absent'

    # FIX #1: Unique constraint prevents duplicate attendance for the same lecture
    __table_args__ = (
        db.UniqueConstraint('student_id', 'subject', 'lecture_number', 'date',
                            name='uq_attendance_per_lecture'),
    )

class Notification(db.Model):
    id         = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    type       = db.Column(db.String(50), nullable=False)
    message    = db.Column(db.Text, nullable=False)
    # FIX #8: Use timezone-aware default instead of deprecated utcnow
    date       = db.Column(db.DateTime, nullable=False,
                           default=lambda: datetime.now(timezone.utc))
