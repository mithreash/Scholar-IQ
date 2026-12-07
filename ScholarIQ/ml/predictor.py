import os
import joblib
import numpy as np

from ml.data_preprocessing import FEATURE_COLUMNS, LABEL_INV_MAPPING

_model_cache = None

def load_model(model_path=None):
    global _model_cache
    if _model_cache is not None:
        return _model_cache
        
    if model_path is None:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_path = os.path.join(base_dir, 'ml', 'model.pkl')
        
    if not os.path.exists(model_path):
        raise FileNotFoundError(f"Model file not found at {model_path}. Please train the model first.")
        
    _model_cache = joblib.load(model_path)
    return _model_cache

def predict_support_signal(feature_dict, model_path=None):
    """
    Predicts early-warning support risk signal based on student feature dictionary.
    
    Returns:
    {
        'risk_level': 'LOW' | 'MODERATE' | 'HIGH',
        'confidence': float,
        'probabilities': {'LOW': p0, 'MODERATE': p1, 'HIGH': p2},
        'risk_score': float (0-100 scale),
        'top_features': list of dicts with feature breakdown
    }
    """
    payload = load_model(model_path)
    model = payload['model']
    scaler = payload['scaler']
    feature_names = payload['feature_names']
    
    # Construct ordered array
    input_vector = []
    for col in feature_names:
        input_vector.append(float(feature_dict.get(col, 0.0)))
        
    input_arr = np.array(input_vector).reshape(1, -1)
    input_scaled = scaler.transform(input_arr)
    
    probs = model.predict_proba(input_scaled)[0]
    pred_idx = np.argmax(probs)
    risk_level = LABEL_INV_MAPPING[pred_idx]
    confidence = float(probs[pred_idx])
    
    # Calculate composite academic health score (0 - 100)
    # Higher health score = better standing (lower risk)
    risk_score = float(np.round((probs[0] * 100) + (probs[1] * 50) + (probs[2] * 10), 1))
    
    probabilities_dict = {
        'LOW': float(np.round(probs[0], 4)),
        'MODERATE': float(np.round(probs[1], 4)),
        'HIGH': float(np.round(probs[2], 4))
    }

    return {
        'risk_level': risk_level,
        'confidence': float(np.round(confidence, 4)),
        'probabilities': probabilities_dict,
        'risk_score': risk_score,
        'health_score': risk_score
    }
