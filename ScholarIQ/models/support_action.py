from datetime import datetime
from models import db

class SupportAction(db.Model):
    __tablename__ = 'support_actions'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    educator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    category = db.Column(db.String(50), nullable=False) # 'Attendance Support', 'Academic Tutoring', 'Assignment Plan', 'Performance Review'
    title = db.Column(db.String(150), nullable=False)
    notes = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default='OPEN') # 'OPEN', 'IN_PROGRESS', 'RESOLVED'
    priority = db.Column(db.String(20), nullable=False, default='MEDIUM') # 'LOW', 'MEDIUM', 'HIGH'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    resolved_at = db.Column(db.DateTime, nullable=True)

    def __repr__(self):
        return f'<SupportAction {self.category} for Student {self.student_id}>'
