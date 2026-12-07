import pandas as pd
import numpy as np

FEATURE_COLUMNS = [
    'attendance_pct',
    'prev_gpa',
    'current_gpa',
    'internal_assessment',
    'assignment_completion',
    'study_consistency',
    'failed_subjects',
    'participation',
    'semester_performance',
    'subject_load'
]

LABEL_MAPPING = {'LOW': 0, 'MODERATE': 1, 'HIGH': 2}
LABEL_INV_MAPPING = {0: 'LOW', 1: 'MODERATE', 2: 'HIGH'}

def validate_data(df):
    """
    Data quality validation function for the dataset.
    Returns audit statistics and cleaned DataFrame.
    """
    missing_counts = df[FEATURE_COLUMNS].isnull().sum().to_dict()
    total_records = len(df)
    
    # Fill missing numeric values with medians if any
    cleaned_df = df.copy()
    for col in FEATURE_COLUMNS:
        if cleaned_df[col].isnull().sum() > 0:
            median_val = cleaned_df[col].median()
            cleaned_df[col] = cleaned_df[col].fillna(median_val)
            
    # Clip ranges to valid domain bounds
    cleaned_df['attendance_pct'] = cleaned_df['attendance_pct'].clip(0, 100)
    cleaned_df['prev_gpa'] = cleaned_df['prev_gpa'].clip(0.0, 4.0)
    cleaned_df['current_gpa'] = cleaned_df['current_gpa'].clip(0.0, 4.0)
    cleaned_df['internal_assessment'] = cleaned_df['internal_assessment'].clip(0, 100)
    cleaned_df['assignment_completion'] = cleaned_df['assignment_completion'].clip(0, 100)
    cleaned_df['study_consistency'] = cleaned_df['study_consistency'].clip(0, 100)
    cleaned_df['failed_subjects'] = cleaned_df['failed_subjects'].clip(0, 10)
    cleaned_df['participation'] = cleaned_df['participation'].clip(0, 100)
    cleaned_df['semester_performance'] = cleaned_df['semester_performance'].clip(0, 100)
    cleaned_df['subject_load'] = cleaned_df['subject_load'].clip(1, 10)

    quality_audit = {
        'total_records': total_records,
        'missing_values': missing_counts,
        'clean_records': len(cleaned_df),
        'completeness_pct': float(np.round((1.0 - (sum(missing_counts.values()) / (total_records * len(FEATURE_COLUMNS)))) * 100, 2))
    }
    
    return cleaned_df, quality_audit

def prepare_features_and_labels(df):
    cleaned_df, audit = validate_data(df)
    X = cleaned_df[FEATURE_COLUMNS].values
    y = np.array([LABEL_MAPPING[label] for label in cleaned_df['risk_level']])
    return X, y, audit, cleaned_df
