import io
import csv
from flask import Blueprint, jsonify, request, Response
from flask_login import login_required
from models import db
from models.student import Student
from models.academic_record import AcademicRecord
from models.prediction import Prediction
from ml.predictor import predict_support_signal
from ml.explainability import explain_student_prediction

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/search')
@login_required
def search():
    query = request.args.get('q', '').strip()
    if not query or len(query) < 2:
        return jsonify([])
        
    pattern = f"%{query}%"
    students = Student.query.filter(
        (Student.first_name.ilike(pattern)) |
        (Student.last_name.ilike(pattern)) |
        (Student.student_code.ilike(pattern)) |
        (Student.department.ilike(pattern)) |
        (Student.program.ilike(pattern))
    ).limit(10).all()
    
    results = []
    for s in students:
        pred = s.latest_prediction
        results.append({
            'id': s.id,
            'title': s.full_name,
            'subtitle': f"{s.student_code} • {s.program} ({s.department})",
            'risk_level': pred.risk_level if pred else 'LOW',
            'url': f"/educator/student/{s.id}"
        })
        
    return jsonify(results)

@api_bp.route('/analytics')
@login_required
def analytics():
    students = Student.query.all()
    
    risk_distribution = {'LOW': 0, 'MODERATE': 0, 'HIGH': 0}
    dept_distribution = {}
    gpa_bins = {'< 2.5': 0, '2.5 - 3.0': 0, '3.0 - 3.5': 0, '3.5 - 4.0': 0}
    
    for s in students:
        pred = s.latest_prediction
        rec = s.latest_academic_record
        
        if pred and pred.risk_level in risk_distribution:
            risk_distribution[pred.risk_level] += 1
        else:
            risk_distribution['LOW'] += 1
            
        dept = s.department
        dept_distribution[dept] = dept_distribution.get(dept, 0) + 1
        
        if rec:
            gpa = rec.current_gpa
            if gpa < 2.5:
                gpa_bins['< 2.5'] += 1
            elif gpa < 3.0:
                gpa_bins['2.5 - 3.0'] += 1
            elif gpa < 3.5:
                gpa_bins['3.0 - 3.5'] += 1
            else:
                gpa_bins['3.5 - 4.0'] += 1
                
    return jsonify({
        'risk_distribution': risk_distribution,
        'department_distribution': dept_distribution,
        'gpa_distribution': gpa_bins
    })

@api_bp.route('/predict/<int:student_id>', methods=['POST'])
@login_required
def predict_student(student_id):
    student = Student.query.get_or_404(student_id)
    rec = student.latest_academic_record
    
    if not rec:
        return jsonify({'error': 'No academic record found for student.'}), 400
        
    pred_res = predict_support_signal(rec.to_feature_dict())
    exp_res = explain_student_prediction(rec.to_feature_dict())
    
    pred = Prediction(
        student_id=student.id,
        risk_level=pred_res['risk_level'],
        risk_score=pred_res['risk_score'],
        health_score=pred_res['health_score'],
        confidence=pred_res['confidence'],
        probabilities_json=str(pred_res['probabilities']).replace("'", '"'),
        explainability_json=str(exp_res).replace("'", '"')
    )
    db.session.add(pred)
    db.session.commit()
    
    return jsonify({
        'prediction': pred_res,
        'explanation': exp_res
    })

@api_bp.route('/export/csv')
@login_required
def export_csv():
    students = Student.query.all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Header row
    writer.writerow([
        'Student ID', 'Full Name', 'Email', 'Department', 'Program', 'Year', 'Semester',
        'Attendance %', 'Current GPA', 'Previous GPA', 'Internal Assessment',
        'Assignment Completion %', 'Study Consistency %', 'Failed Subjects',
        'AI Risk Level', 'Academic Health Score', 'Last Updated'
    ])
    
    for s in students:
        rec = s.latest_academic_record
        pred = s.latest_prediction
        
        writer.writerow([
            s.student_code,
            s.full_name,
            s.email,
            s.department,
            s.program,
            s.year,
            s.semester,
            rec.attendance_pct if rec else 'N/A',
            rec.current_gpa if rec else 'N/A',
            rec.prev_gpa if rec else 'N/A',
            rec.internal_assessment if rec else 'N/A',
            rec.assignment_completion if rec else 'N/A',
            rec.study_consistency if rec else 'N/A',
            rec.failed_subjects if rec else 0,
            pred.risk_level if pred else 'LOW',
            pred.health_score if pred else 75.0,
            rec.updated_at.strftime('%Y-%m-%d') if rec and rec.updated_at else 'N/A'
        ])
        
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=student_success_report.csv'}
    )
