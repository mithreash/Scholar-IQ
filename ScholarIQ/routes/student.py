from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from models import db
from models.student import Student
from models.academic_record import AcademicRecord
from models.prediction import Prediction
from models.goal import Goal
from utils.security import role_required
from ml.explainability import explain_student_prediction

student_bp = Blueprint('student', __name__, url_prefix='/student')

@student_bp.route('/dashboard')
@login_required
@role_required(['student', 'educator', 'admin'])
def dashboard():
    # If student role, get tied student profile or fallback to demo student Alex
    student = None
    if current_user.role == 'student':
        student = Student.query.filter_by(user_id=current_user.id).first()
        
    if not student:
        student = Student.query.first()
        
    if not student:
        flash("No student profiles available.", "warning")
        return redirect(url_for('main.index'))
        
    latest_rec = student.latest_academic_record
    latest_pred = student.latest_prediction
    
    # Calculate Academic Health Score (0-100)
    health_score = latest_pred.health_score if latest_pred else 78.0
    risk_signal = latest_pred.risk_level if latest_pred else 'LOW'
    
    # Fetch explainability for custom AI insight statement
    explanation = None
    if latest_rec:
        explanation = explain_student_prediction(latest_rec.to_feature_dict())
        
    # Get student goals
    goals = Goal.query.filter_by(student_id=student.id).all()
    if not goals:
        # Create default demo goals if none exist
        g1 = Goal(student_id=student.id, title="Maintain >85% attendance across all modules", category="Attendance", progress_pct=88)
        g2 = Goal(student_id=student.id, title="Submit pending Data Structures assignment", category="Assignment", progress_pct=75)
        g3 = Goal(student_id=student.id, title="Improve Mathematics mid-term score", category="Academic", progress_pct=60)
        db.session.add_all([g1, g2, g3])
        db.session.commit()
        goals = [g1, g2, g3]

    # Academic history for line chart visualizations
    history_records = AcademicRecord.query.filter_by(student_id=student.id).order_by(AcademicRecord.id.asc()).all()
    
    semesters = [r.semester_label for r in history_records] or ['Sem 1', 'Sem 2', 'Sem 3', 'Current']
    gpa_trend = [r.current_gpa for r in history_records] or [3.1, 3.3, 3.4, latest_rec.current_gpa if latest_rec else 3.5]
    attendance_trend = [r.attendance_pct for r in history_records] or [80, 82, 85, latest_rec.attendance_pct if latest_rec else 88]

    return render_template('student/dashboard.html',
                           student=student,
                           record=latest_rec,
                           prediction=latest_pred,
                           health_score=health_score,
                           risk_signal=risk_signal,
                           explanation=explanation,
                           goals=goals,
                           semesters=semesters,
                           gpa_trend=gpa_trend,
                           attendance_trend=attendance_trend)

@student_bp.route('/goal/update', methods=['POST'])
@login_required
@role_required(['student', 'educator', 'admin'])
def update_goal():
    goal_id = request.form.get('goal_id')
    progress = request.form.get('progress_pct', type=int)
    
    goal = Goal.query.get(goal_id)
    if goal:
        goal.progress_pct = max(0, min(100, progress))
        if goal.progress_pct >= 100:
            goal.is_completed = True
        db.session.commit()
        return jsonify({'status': 'success', 'goal_id': goal.id, 'progress_pct': goal.progress_pct})
        
    return jsonify({'status': 'error', 'message': 'Goal not found'}), 404
