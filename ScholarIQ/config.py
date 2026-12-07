import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'student-success-ai-super-secret-key-2026'
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(BASE_DIR, 'instance', 'student_success.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # ML settings
    MODEL_PATH = os.path.join(BASE_DIR, 'ml', 'model.pkl')
    METRICS_PATH = os.path.join(BASE_DIR, 'ml', 'model_metrics.json')
    DATA_PATH = os.path.join(BASE_DIR, 'data', 'synthetic_students.csv')
