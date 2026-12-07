import os
import json
import numpy as np

from ml.predictor import load_model

FEATURE_LABELS = {
    'attendance_pct': 'Lecture & Lab Attendance Rate',
    'prev_gpa': 'Prior Semester GPA',
    'current_gpa': 'Current Cumulative GPA',
    'internal_assessment': 'Internal Assessment Score',
    'assignment_completion': 'Assignment Submission Rate',
    'study_consistency': 'Learning Management Platform Engagement',
    'failed_subjects': 'Unresolved Course Backlogs',
    'participation': 'Classroom Participation Index',
    'semester_performance': 'Mid-Semester Exam Score',
    'subject_load': 'Enrolled Credit Load'
}

def get_global_feature_importances(metrics_path=None):
    if metrics_path is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        metrics_path = os.path.join(base_dir, 'ml', 'model_metrics.json')
        
    if os.path.exists(metrics_path):
        with open(metrics_path, 'r') as f:
            metrics = json.load(f)
            return metrics.get('selected_model_metrics', {}).get('feature_importance', {})
            
    return {}

def explain_student_prediction(feature_dict, model_path=None):
    """
    Produces local feature impact breakdown and explainable text for a single student profile.
    Calculates normalized influence score per feature based on feature values and model feature weights.
    """
    payload = load_model(model_path)
    model = payload['model']
    feature_names = payload['feature_names']
    
    # Global feature importances
    if hasattr(model, 'feature_importances_'):
        importances = model.feature_importances_
    else:
        importances = np.ones(len(feature_names)) / len(feature_names)
        
    global_imp_dict = dict(zip(feature_names, importances))
    
    contributions = []
    
    # Baseline expected standard values
    benchmarks = {
        'attendance_pct': 85.0,
        'prev_gpa': 3.2,
        'current_gpa': 3.2,
        'internal_assessment': 75.0,
        'assignment_completion': 85.0,
        'study_consistency': 75.0,
        'failed_subjects': 0.0,
        'participation': 75.0,
        'semester_performance': 75.0,
        'subject_load': 4.0
    }
    
    for feat in feature_names:
        val = float(feature_dict.get(feat, 0.0))
        bench = benchmarks.get(feat, 50.0)
        weight = global_imp_dict.get(feat, 0.1)
        
        # Determine deviance from benchmark
        if feat == 'failed_subjects':
            delta = val - bench  # higher failed subjects is negative
            impact_score = -1.0 * delta * weight * 25.0
        elif 'gpa' in feat:
            delta = val - bench
            impact_score = delta * weight * 30.0
        else:
            delta = (val - bench) / 100.0
            impact_score = delta * weight * 100.0
            
        # Direction
        if impact_score >= 1.5:
            impact_type = 'positive'
            desc = f"Strong indicator: {FEATURE_LABELS.get(feat, feat)} is performing well ({val})."
        elif impact_score <= -1.5:
            impact_type = 'negative'
            desc = f"Primary concern: {FEATURE_LABELS.get(feat, feat)} is below target threshold ({val})."
        else:
            impact_type = 'neutral'
            desc = f"Stable factor: {FEATURE_LABELS.get(feat, feat)} aligns with institutional average ({val})."
            
        contributions.append({
            'feature': feat,
            'label': FEATURE_LABELS.get(feat, feat),
            'value': val,
            'benchmark': bench,
            'importance_weight': float(np.round(weight, 4)),
            'impact_score': float(np.round(impact_score, 2)),
            'impact_type': impact_type,
            'explanation': desc
        })
        
    # Sort contributions by absolute impact score descending
    contributions.sort(key=lambda x: abs(x['impact_score']), reverse=True)
    
    # Generate human-readable narrative
    negative_factors = [c['label'] for c in contributions if c['impact_type'] == 'negative']
    positive_factors = [c['label'] for c in contributions if c['impact_type'] == 'positive']
    
    if negative_factors:
        narrative = f"Support signal is primarily influenced by patterns in {', '.join(negative_factors[:2])}. "
        if positive_factors:
            narrative += f"However, positive trends in {positive_factors[0]} provide a stable foundation for targeted intervention."
    else:
        narrative = "Academic indicators reflect consistent performance across attendance, engagement, and assignment submissions."

    return {
        'contributions': contributions,
        'top_negative_factors': negative_factors[:3],
        'top_positive_factors': positive_factors[:3],
        'narrative': narrative
    }
