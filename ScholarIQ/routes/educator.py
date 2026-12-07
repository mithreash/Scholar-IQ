from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db
from models.student import Student
from models.academic_record import AcademicRecord
from models.prediction import Prediction
from models.support_action import SupportAction
from utils.security import role_required
from ml.explainability import explain_student_prediction
from ml.predictor import predict_support_signal

educator_bp = Blueprint('educator', __name__, url_prefix='/educator')

@educator_bp.route('/dashboard')
@login_required
@role_required(['educator', 'admin'])
def dashboard():
    students = Student.query.all()
    
    # Calculate Overview KPIs
    total_students = len(students)
    
    low_risk = 0
    mod_risk = 0
    high_risk = 0
    gpa_sum = 0.0
    rec_count = 0
    
    student_list = []
    for s in students:
        rec = s.latest_academic_record
        pred = s.latest_prediction
        
        if rec:
            gpa_sum += rec.current_gpa
            rec_count += 1
            
        risk = pred.risk_level if pred else 'LOW'
        if risk == 'LOW':
            low_risk += 1
        elif risk == 'MODERATE':
            mod_risk += 1
        elif risk == 'HIGH':
            high_risk += 1
            
        student_list.append({
            'id': s.id,
            'student_code': s.student_code,
            'full_name': s.full_name,
            'program': s.program,
            'department': s.department,
            'attendance': rec.attendance_pct if rec else 0.0,
            'gpa': rec.current_gpa if rec else 0.0,
            'risk_level': risk,
            'risk_score': pred.risk_score if pred else 50.0,
            'last_updated': rec.updated_at.strftime('%b %d, %Y') if rec and rec.updated_at else 'N/A'
        })
        
    avg_gpa = float(round(gpa_sum / rec_count, 2)) if rec_count > 0 else 0.0
    requiring_attention = mod_risk + high_risk
    showing_improvement = low_risk
    
    return render_template('educator/dashboard.html',
                           total_students=total_students,
                           showing_improvement=showing_improvement,
                           requiring_attention=requiring_attention,
                           avg_gpa=avg_gpa,
                           low_risk=low_risk,
                           mod_risk=mod_risk,
                           high_risk=high_risk,
                           students=student_list)

@educator_bp.route('/student/<int:student_id>')
@login_required
@role_required(['educator', 'admin'])
def student_detail(student_id):
    student = Student.query.get_or_404(student_id)
    latest_rec = student.latest_academic_record
    latest_pred = student.latest_prediction
    
    # If prediction missing or outdated, run on-the-fly inference
    if latest_rec and not latest_pred:
        pred_res = predict_support_signal(latest_rec.to_feature_dict())
        exp_res = explain_student_prediction(latest_rec.to_feature_dict())
        latest_pred = Prediction(
            student_id=student.id,
            risk_level=pred_res['risk_level'],
            risk_score=pred_res['risk_score'],
            health_score=pred_res['health_score'],
            confidence=pred_res['confidence'],
            probabilities_json=str(pred_res['probabilities']).replace("'", '"'),
            explainability_json=str(exp_res).replace("'", '"')
        )
        db.session.add(latest_pred)
        db.session.commit()
        
    explanation = None
    if latest_rec:
        explanation = explain_student_prediction(latest_rec.to_feature_dict())
        
    support_actions = SupportAction.query.filter_by(student_id=student.id).order_by(SupportAction.created_at.desc()).all()
    history_records = AcademicRecord.query.filter_by(student_id=student.id).order_by(AcademicRecord.id.asc()).all()

    return render_template('educator/student_detail.html',
                           student=student,
                           record=latest_rec,
                           prediction=latest_pred,
                           explanation=explanation,
                           support_actions=support_actions,
                           history_records=history_records)

@educator_bp.route('/support/create', methods=['POST'])
@login_required
@role_required(['educator', 'admin'])
def create_support_action():
    student_id = request.form.get('student_id', type=int)
    category = request.form.get('category')
    title = request.form.get('title')
    notes = request.form.get('notes')
    priority = request.form.get('priority', 'MEDIUM')
    
    if not student_id or not category or not title:
        flash("Category and Title are required to record a support action.", "danger")
        return redirect(url_for('educator.student_detail', student_id=student_id))
        
    action = SupportAction(
        student_id=student_id,
        educator_id=current_user.id,
        category=category,
        title=title,
        notes=notes,
        priority=priority,
        status='OPEN'
    )
    db.session.add(action)
    db.session.commit()
    
    flash("Support action successfully recorded in student timeline.", "success")
    return redirect(url_for('educator.student_detail', student_id=student_id))

@educator_bp.route('/support-center')
@login_required
@role_required(['educator', 'admin'])
def support_center():
    actions = SupportAction.query.order_by(SupportAction.created_at.desc()).all()
    open_count = sum(1 for a in actions if a.status == 'OPEN')
    in_progress = sum(1 for a in actions if a.status == 'IN_PROGRESS')
    resolved = sum(1 for a in actions if a.status == 'RESOLVED')
    
    return render_template('educator/support_center.html',
                           actions=actions,
                           open_count=open_count,
                           in_progress=in_progress,
                           resolved=resolved)

@educator_bp.route('/support/status/<int:action_id>', methods=['POST'])
@login_required
@role_required(['educator', 'admin'])
def update_support_status(action_id):
    action = SupportAction.query.get_or_404(action_id)
    new_status = request.form.get('status')
    if new_status in ['OPEN', 'IN_PROGRESS', 'RESOLVED']:
        action.status = new_status
        if new_status == 'RESOLVED':
            action.resolved_at = datetime.utcnow()
        db.session.commit()
        flash("Support action status updated.", "success")
    return redirect(url_for('educator.support_center'))
