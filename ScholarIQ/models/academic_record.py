from datetime import datetime
from models import db

class AcademicRecord(db.Model):
    __tablename__ = 'academic_records'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    attendance_pct = db.Column(db.Float, nullable=False, default=85.0)
    prev_gpa = db.Column(db.Float, nullable=False, default=3.2)
    current_gpa = db.Column(db.Float, nullable=False, default=3.2)
    internal_assessment = db.Column(db.Float, nullable=False, default=75.0)
    assignment_completion = db.Column(db.Float, nullable=False, default=80.0)
    study_consistency = db.Column(db.Float, nullable=False, default=75.0)
    failed_subjects = db.Column(db.Integer, nullable=False, default=0)
    participation = db.Column(db.Float, nullable=False, default=75.0)
    semester_performance = db.Column(db.Float, nullable=False, default=75.0)
    subject_load = db.Column(db.Integer, nullable=False, default=4)
    semester_label = db.Column(db.String(20), nullable=False, default='Sem 1')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_feature_dict(self):
        return {
            'attendance_pct': self.attendance_pct,
            'prev_gpa': self.prev_gpa,
            'current_gpa': self.current_gpa,
            'internal_assessment': self.internal_assessment,
            'assignment_completion': self.assignment_completion,
            'study_consistency': self.study_consistency,
            'failed_subjects': self.failed_subjects,
            'participation': self.participation,
            'semester_performance': self.semester_performance,
            'subject_load': self.subject_load
        }

    def __repr__(self):
        return f'<AcademicRecord Student:{self.student_id} GPA:{self.current_gpa} Attn:{self.attendance_pct}%>'
