import os
import random
import pandas as pd
from app import create_app
from models import db
from models.user import User
from models.student import Student
from models.academic_record import AcademicRecord
from models.prediction import Prediction
from models.support_action import SupportAction
from models.notification import Notification
from models.goal import Goal
from ml.data_generator import generate_synthetic_dataset
from ml.train import train_and_evaluate_models
from ml.predictor import predict_support_signal
from ml.explainability import explain_student_prediction

FIRST_NAMES = ['Alex', 'Jordan', 'Taylor', 'Morgan', 'Casey', 'Riley', 'Sam', 'Avery', 'Dakota', 'Quinn', 'Skyler', 'Cameron', 'Reese', 'Rowan', 'Finley', 'Emerson', 'Hayden', 'Peyton', 'Logan', 'Alexis']
LAST_NAMES = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore', 'Jackson', 'Martin']
DEPARTMENTS = ['Computer Science', 'Data Science', 'Electrical Engineering', 'Information Technology', 'Software Engineering']
PROGRAMS = ['B.Sc. Computer Science', 'B.Sc. Artificial Intelligence', 'B.Sc. Software Engineering', 'B.Tech Data Science']

def seed_database():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, 'data', 'synthetic_students.csv')
    model_path = os.path.join(base_dir, 'ml', 'model.pkl')
    metrics_path = os.path.join(base_dir, 'ml', 'model_metrics.json')
    
    print("Step 1: Generating synthetic dataset...")
    df = generate_synthetic_dataset(data_path, num_samples=250, seed=42)
    
    print("Step 2: Training ML Pipeline & evaluating algorithms...")
    train_and_evaluate_models(data_path, model_path, metrics_path)
    
    app = create_app()
    with app.app_context():
        print("Step 3: Resetting database tables...")
        db.drop_all()
        db.create_all()
        
        # 1. Create Default Users
        admin_user = User(full_name='Dr. Marcus Vance (Admin)', email='admin@studentsuccess.ai', role='admin')
        admin_user.set_password('AdminPass2026!')
        
        educator_user = User(full_name='Prof. Elena Rostova', email='educator@studentsuccess.ai', role='educator')
        educator_user.set_password('EducatorPass2026!')
        
        student_user = User(full_name='Alex Rivera', email='alex@student.edu', role='student')
        student_user.set_password('StudentPass2026!')
        
        db.session.add_all([admin_user, educator_user, student_user])
        db.session.commit()
        
        print("Created default demo login accounts:")
        print("  - Admin: admin@studentsuccess.ai / AdminPass2026!")
        print("  - Educator: educator@studentsuccess.ai / EducatorPass2026!")
        print("  - Student: alex@student.edu / StudentPass2026!")
        
        # 2. Seed Student Records from CSV
        print("Step 4: Seeding student profiles and running ML predictions...")
        
        for idx, row in df.iterrows():
            if idx == 0:
                # First student is tied to student_user
                first_name = 'Alex'
                last_name = 'Rivera'
                email = 'alex@student.edu'
                uid = student_user.id
            else:
                first_name = random.choice(FIRST_NAMES)
                last_name = random.choice(LAST_NAMES)
                email = f"{first_name.lower()}.{last_name.lower()}{idx}@university.edu"
                uid = None
                
            student = Student(
                student_code=row['student_code'],
                first_name=first_name,
                last_name=last_name,
                email=email,
                department=random.choice(DEPARTMENTS),
                program=random.choice(PROGRAMS),
                year=random.choice([1, 2, 3, 4]),
                semester=random.choice([1, 2, 3, 4, 5, 6, 7, 8]),
                user_id=uid
            )
            db.session.add(student)
            db.session.flush() # get student.id
            
            # Historical academic records for trend visualization
            prev_gpa_hist = max(1.5, row['prev_gpa'] - 0.2)
            prev_attn_hist = max(50.0, row['attendance_pct'] - 4.0)
            
            rec1 = AcademicRecord(
                student_id=student.id,
                attendance_pct=float(np.round(prev_attn_hist, 1)),
                prev_gpa=float(np.round(prev_gpa_hist, 2)),
                current_gpa=float(np.round(prev_gpa_hist, 2)),
                internal_assessment=float(row['internal_assessment']),
                assignment_completion=float(row['assignment_completion']),
                study_consistency=float(row['study_consistency']),
                failed_subjects=int(row['failed_subjects']),
                participation=float(row['participation']),
                semester_performance=float(row['semester_performance']),
                subject_load=int(row['subject_load']),
                semester_label='Previous Term'
            )
            
            latest_rec = AcademicRecord(
                student_id=student.id,
                attendance_pct=float(row['attendance_pct']),
                prev_gpa=float(row['prev_gpa']),
                current_gpa=float(row['current_gpa']),
                internal_assessment=float(row['internal_assessment']),
                assignment_completion=float(row['assignment_completion']),
                study_consistency=float(row['study_consistency']),
                failed_subjects=int(row['failed_subjects']),
                participation=float(row['participation']),
                semester_performance=float(row['semester_performance']),
                subject_load=int(row['subject_load']),
                semester_label='Current Term'
            )
            
            db.session.add_all([rec1, latest_rec])
            
            # Predict & Explain
            feat_dict = latest_rec.to_feature_dict()
            pred_res = predict_support_signal(feat_dict, model_path)
            exp_res = explain_student_prediction(feat_dict, model_path)
            
            prediction = Prediction(
                student_id=student.id,
                risk_level=pred_res['risk_level'],
                risk_score=pred_res['risk_score'],
                health_score=pred_res['health_score'],
                confidence=pred_res['confidence'],
                probabilities_json=str(pred_res['probabilities']).replace("'", '"'),
                explainability_json=str(exp_res).replace("'", '"')
            )
            db.session.add(prediction)
            
            # Create sample support action if MODERATE or HIGH risk
            if pred_res['risk_level'] in ['MODERATE', 'HIGH']:
                sa = SupportAction(
                    student_id=student.id,
                    educator_id=educator_user.id,
                    category='Attendance Support' if row['attendance_pct'] < 75 else 'Academic Tutoring',
                    title=f"Academic consultation for {student.full_name}",
                    notes=f"Identified support need in {exp_res['top_negative_factors'][0] if exp_res['top_negative_factors'] else 'attendance'}. Scheduled follow-up session.",
                    status='OPEN',
                    priority='HIGH' if pred_res['risk_level'] == 'HIGH' else 'MEDIUM'
                )
                db.session.add(sa)
                
            # Create demo goals for Alex
            if idx == 0:
                g1 = Goal(student_id=student.id, title="Maintain >85% attendance across all modules", category="Attendance", progress_pct=88)
                g2 = Goal(student_id=student.id, title="Complete pending Data Structures assignment", category="Assignment", progress_pct=75)
                g3 = Goal(student_id=student.id, title="Improve Mathematics mid-term score", category="Academic", progress_pct=60)
                db.session.add_all([g1, g2, g3])
                
        db.session.commit()
        print(f"Successfully seeded {len(df)} students into SQLite database!")

import numpy as np
if __name__ == '__main__':
    seed_database()
