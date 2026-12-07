from datetime import datetime
from models import db

class Goal(db.Model):
    __tablename__ = 'goals'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), default='Academic') # 'Attendance', 'Assignment', 'Exam', 'Study Habits'
    target_date = db.Column(db.String(50), nullable=True)
    progress_pct = db.Column(db.Integer, default=0) # 0-100
    is_completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Goal {self.title} ({self.progress_pct}%)>'
