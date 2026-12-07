import os
import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db
from models.user import User
from models.student import Student
from models.academic_record import AcademicRecord
from models.prediction import Prediction
from utils.security import role_required
from ml.train import train_and_evaluate_models

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
@login_required
@role_required('admin')
def dashboard():
    students = Student.query.all()
    
    # Institution metrics
    total_students = len(students)
    total_users = User.query.count()
    
    # Department distribution
    dept_counts = {}
    for s in students:
        dept_counts[s.department] = dept_counts.get(s.department, 0) + 1
        
    # Risk breakdown
    risk_counts = {'LOW': 0, 'MODERATE': 0, 'HIGH': 0}
    for s in students:
        pred = s.latest_prediction
        if pred and pred.risk_level in risk_counts:
            risk_counts[pred.risk_level] += 1
        else:
            risk_counts['LOW'] += 1

    return render_template('admin/dashboard.html',
                           total_students=total_students,
                           total_users=total_users,
                           dept_counts=dept_counts,
                           risk_counts=risk_counts)

@admin_bp.route('/model-intelligence')
@login_required
@role_required('admin')
def model_intelligence():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    metrics_path = os.path.join(base_dir, 'ml', 'model_metrics.json')
    
    metrics = {}
    if os.path.exists(metrics_path):
        with open(metrics_path, 'r') as f:
            metrics = json.load(f)
            
    return render_template('admin/model_intelligence.html', metrics=metrics)

@admin_bp.route('/model-intelligence/retrain', methods=['POST'])
@login_required
@role_required('admin')
def retrain_model():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data', 'synthetic_students.csv')
    model_path = os.path.join(base_dir, 'ml', 'model.pkl')
    metrics_path = os.path.join(base_dir, 'ml', 'model_metrics.json')
    
    try:
        metrics = train_and_evaluate_models(data_path, model_path, metrics_path)
        flash(f"ML Pipeline re-trained successfully! Selected Model: {metrics['selected_model']} (Accuracy: {metrics['selected_model_metrics']['accuracy']*100:.1f}%)", "success")
    except Exception as e:
        flash(f"Error during model retraining: {str(e)}", "danger")
        
    return redirect(url_for('admin.model_intelligence'))

@admin_bp.route('/data-quality')
@login_required
@role_required('admin')
def data_quality():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    metrics_path = os.path.join(base_dir, 'ml', 'model_metrics.json')
    
    metrics = {}
    if os.path.exists(metrics_path):
        with open(metrics_path, 'r') as f:
            metrics = json.load(f)
            
    audit = metrics.get('dataset_info', {}).get('data_quality_audit', {})
    return render_template('admin/data_quality.html', audit=audit, dataset_info=metrics.get('dataset_info', {}))

@admin_bp.route('/users')
@login_required
@role_required('admin')
def users():
    user_list = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=user_list)

@admin_bp.route('/reports')
@login_required
@role_required('admin')
def reports():
    students = Student.query.all()
    return render_template('admin/reports.html', students=students)
