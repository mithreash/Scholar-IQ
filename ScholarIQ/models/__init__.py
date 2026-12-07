from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Import all models to register SQLAlchemy relationships
from models.user import User
from models.student import Student
from models.academic_record import AcademicRecord
from models.prediction import Prediction
from models.support_action import SupportAction
from models.notification import Notification
from models.goal import Goal
