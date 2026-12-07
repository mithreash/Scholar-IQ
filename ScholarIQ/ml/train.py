import os
import json
import joblib
import pandas as pd
import numpy as np
from datetime import datetime

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, roc_auc_score
)

from ml.data_generator import generate_synthetic_dataset
from ml.data_preprocessing import (
    FEATURE_COLUMNS, LABEL_MAPPING, LABEL_INV_MAPPING,
    validate_data, prepare_features_and_labels
)

def train_and_evaluate_models(data_path, model_output_path, metrics_output_path):
    # 1. Load or Generate Dataset
    if not os.path.exists(data_path):
        print(f"Dataset not found at {data_path}, generating synthetic dataset...")
        generate_synthetic_dataset(data_path)
        
    df = pd.read_csv(data_path)
    X, y, audit, cleaned_df = prepare_features_and_labels(df)
    
    # 2. Train/Test Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # 3. Preprocessing (Standard Scaling)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # 4. Model Candidates
    candidates = {
        'Random Forest': RandomForestClassifier(n_estimators=100, max_depth=6, random_state=42),
        'Gradient Boosting': GradientBoostingClassifier(n_estimators=100, learning_rate=0.08, max_depth=4, random_state=42),
        'Logistic Regression': LogisticRegression(max_iter=500, C=1.0, random_state=42)
    }
    
    evaluated_models = {}
    best_model_name = None
    best_f1 = -1.0
    best_trained_model = None
    
    for name, clf in candidates.items():
        clf.fit(X_train_scaled, y_train)
        y_pred = clf.predict(X_test_scaled)
        y_prob = clf.predict_proba(X_test_scaled)
        
        acc = accuracy_score(y_test, y_pred)
        prec = precision_score(y_test, y_pred, average='weighted')
        rec = recall_score(y_test, y_pred, average='weighted')
        f1 = f1_score(y_test, y_pred, average='weighted')
        cm = confusion_matrix(y_test, y_pred).tolist()
        
        try:
            roc_auc = roc_auc_score(y_test, y_prob, multi_class='ovr', average='weighted')
        except Exception:
            roc_auc = 0.0
            
        # Feature importances if available
        if hasattr(clf, 'feature_importances_'):
            importances = clf.feature_importances_.tolist()
        elif hasattr(clf, 'coef_'):
            importances = np.mean(np.abs(clf.coef_), axis=0).tolist()
        else:
            importances = [1.0 / len(FEATURE_COLUMNS)] * len(FEATURE_COLUMNS)
            
        feature_importance_dict = dict(zip(FEATURE_COLUMNS, [float(np.round(v, 4)) for v in importances]))
        
        evaluated_models[name] = {
            'accuracy': float(np.round(acc, 4)),
            'precision': float(np.round(prec, 4)),
            'recall': float(np.round(rec, 4)),
            'f1_score': float(np.round(f1, 4)),
            'roc_auc': float(np.round(roc_auc, 4)),
            'confusion_matrix': cm,
            'feature_importance': feature_importance_dict
        }
        
        if f1 > best_f1:
            best_f1 = f1
            best_model_name = name
            best_trained_model = clf

    print(f"Model Selection Complete. Best Performing Model: {best_model_name} (F1 Score: {best_f1:.4f})")
    
    # 5. Model Serialization
    model_payload = {
        'model': best_trained_model,
        'model_name': best_model_name,
        'scaler': scaler,
        'feature_names': FEATURE_COLUMNS,
        'label_mapping': LABEL_MAPPING,
        'label_inv_mapping': LABEL_INV_MAPPING,
        'trained_at': datetime.utcnow().isoformat()
    }
    
    os.makedirs(os.path.dirname(model_output_path), exist_ok=True)
    joblib.dump(model_payload, model_output_path)
    print(f"Best model serialized to {model_output_path}")
    
    # 6. Save Comprehensive Metrics JSON
    metrics_data = {
        'selected_model': best_model_name,
        'version': '1.0.0',
        'training_date': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC'),
        'dataset_info': {
            'total_samples': len(df),
            'training_samples': len(X_train),
            'testing_samples': len(X_test),
            'feature_count': len(FEATURE_COLUMNS),
            'features': FEATURE_COLUMNS,
            'data_quality_audit': audit
        },
        'comparison': evaluated_models,
        'selected_model_metrics': evaluated_models[best_model_name]
    }
    
    with open(metrics_output_path, 'w') as f:
        json.dump(metrics_data, f, indent=2)
        
    print(f"Metrics JSON saved to {metrics_output_path}")
    return metrics_data

if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data', 'synthetic_students.csv')
    model_path = os.path.join(base_dir, 'ml', 'model.pkl')
    metrics_path = os.path.join(base_dir, 'ml', 'model_metrics.json')
    
    train_and_evaluate_models(data_path, model_path, metrics_path)
