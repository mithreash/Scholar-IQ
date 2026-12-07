import os
import pandas as pd
import numpy as np

def generate_synthetic_dataset(output_path=None, num_samples=350, seed=42):
    np.random.seed(seed)
    
    # Generate realistic features
    attendance_pct = np.random.beta(5, 2, num_samples) * 50 + 50 # skewed towards 70-100
    prev_gpa = np.clip(np.random.normal(3.1, 0.5, num_samples), 1.5, 4.0)
    
    # Current GPA correlated with attendance & prev_gpa
    gpa_noise = np.random.normal(0, 0.25, num_samples)
    current_gpa = np.clip(0.6 * prev_gpa + 0.02 * attendance_pct + gpa_noise - 0.5, 1.2, 4.0)
    
    internal_assessment = np.clip(attendance_pct * 0.7 + np.random.normal(15, 10, num_samples), 25, 100)
    assignment_completion = np.clip(attendance_pct * 0.8 + np.random.normal(10, 12, num_samples), 20, 100)
    study_consistency = np.clip(current_gpa * 20 + np.random.normal(10, 10, num_samples), 15, 100)
    
    # Failed subjects higher when GPA/attendance low
    failed_prob = np.clip((3.2 - current_gpa) * 0.4 + (85 - attendance_pct) * 0.015, 0.02, 0.8)
    failed_subjects = np.random.binomial(4, failed_prob)
    
    participation = np.clip(study_consistency * 0.6 + np.random.normal(25, 10, num_samples), 20, 100)
    semester_performance = np.clip(current_gpa * 22 + internal_assessment * 0.15 + np.random.normal(0, 5, num_samples), 30, 100)
    subject_load = np.random.choice([3, 4, 5, 6], size=num_samples, p=[0.1, 0.3, 0.4, 0.2])
    
    # Calculate composite score to generate risk labels responsibly
    # Lower score = higher risk / support need
    score = (
        0.25 * (attendance_pct / 100.0) +
        0.25 * (current_gpa / 4.0) +
        0.15 * (assignment_completion / 100.0) +
        0.15 * (study_consistency / 100.0) +
        0.10 * (internal_assessment / 100.0) -
        0.10 * (failed_subjects / 4.0)
    )
    
    risk_labels = []
    for s in score:
        if s >= 0.72:
            risk_labels.append('LOW')
        elif s >= 0.54:
            risk_labels.append('MODERATE')
        else:
            risk_labels.append('HIGH')
            
    df = pd.DataFrame({
        'student_code': [f'STU-{1000 + i}' for i in range(num_samples)],
        'attendance_pct': np.round(attendance_pct, 1),
        'prev_gpa': np.round(prev_gpa, 2),
        'current_gpa': np.round(current_gpa, 2),
        'internal_assessment': np.round(internal_assessment, 1),
        'assignment_completion': np.round(assignment_completion, 1),
        'study_consistency': np.round(study_consistency, 1),
        'failed_subjects': failed_subjects,
        'participation': np.round(participation, 1),
        'semester_performance': np.round(semester_performance, 1),
        'subject_load': subject_load,
        'risk_level': risk_labels
    })
    
    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        df.to_csv(output_path, index=False)
        print(f"Synthetic dataset created with {len(df)} records at {output_path}")
        
    return df

if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    target_path = os.path.join(base_dir, 'data', 'synthetic_students.csv')
    generate_synthetic_dataset(target_path)
