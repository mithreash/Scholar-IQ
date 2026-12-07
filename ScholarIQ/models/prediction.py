import json
from datetime import datetime
from models import db

class Prediction(db.Model):
    __tablename__ = 'predictions'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    risk_level = db.Column(db.String(20), nullable=False) # 'LOW', 'MODERATE', 'HIGH'
    risk_score = db.Column(db.Float, nullable=False) # 0-100 scale
    health_score = db.Column(db.Float, nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    probabilities_json = db.Column(db.Text, nullable=False)
    explainability_json = db.Column(db.Text, nullable=False)
    evaluated_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def probabilities(self):
        return json.loads(self.probabilities_json) if self.probabilities_json else {}

    @property
    def explainability(self):
        return json.loads(self.explainability_json) if self.explainability_json else {}

    def __repr__(self):
        return f'<Prediction Student:{self.student_id} Risk:{self.risk_level} ({self.risk_score})>'
