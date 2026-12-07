from datetime import datetime
from models import db

class Student(db.Model):
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    student_code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    department = db.Column(db.String(100), nullable=False)
    program = db.Column(db.String(100), nullable=False)
    year = db.Column(db.Integer, nullable=False, default=1)
    semester = db.Column(db.Integer, nullable=False, default=1)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    academic_records = db.relationship('AcademicRecord', backref='student', lazy=True, cascade='all, delete-orphan')
    predictions = db.relationship('Prediction', backref='student', lazy=True, cascade='all, delete-orphan')
    support_actions = db.relationship('SupportAction', backref='student', lazy=True, cascade='all, delete-orphan')
    goals = db.relationship('Goal', backref='student', lazy=True, cascade='all, delete-orphan')

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def latest_academic_record(self):
        return AcademicRecord.query.filter_by(student_id=self.id).order_by(AcademicRecord.updated_at.desc()).first()

    @property
    def latest_prediction(self):
        return Prediction.query.filter_by(student_id=self.id).order_by(Prediction.evaluated_at.desc()).first()

    def __repr__(self):
        return f'<Student {self.student_code} - {self.full_name}>'

from models.academic_record import AcademicRecord
from models.prediction import Prediction
