import numpy as np
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import joblib
import os
from typing import Dict, List, Optional, Tuple

class SignatureClassifier:
    def __init__(self, model_path: str = "models/signature_model.pkl"):
        self.model_path = model_path
        self.model = None
        self.scaler = None
        self._load_model()

    def _load_model(self):
        if os.path.exists(self.model_path):
            data = joblib.load(self.model_path)
            self.model = data.get('model')
            self.scaler = data.get('scaler')

    def save_model(self, model, scaler):
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        joblib.dump({'model': model, 'scaler': scaler}, self.model_path)
        self.model = model
        self.scaler = scaler

    def predict(self, feature_vector: np.ndarray) -> Dict:
        if self.model is None or self.scaler is None:
            return {
                "label": "Unknown",
                "confidence": 0.0,
                "status": "No model loaded",
                "reliable": False
            }
        
        # Scaling
        X = self.scaler.transform(feature_vector.reshape(1, -1))
        
        # Prediction
        prob = self.model.predict_proba(X)[0]
        max_prob_idx = np.argmax(prob)
        confidence = float(prob[max_prob_idx])
        label = self.model.classes_[max_prob_idx]
        
        # Rejection logic
        reliable = confidence > 0.65 # Threshold
        
        return {
            "label": str(label),
            "confidence": confidence,
            "status": "Success" if reliable else "Low Confidence",
            "reliable": reliable
        }

    def train_baseline(self, X: np.ndarray, y: np.ndarray):
        """
        Trains an SVM classifier as a baseline.
        """
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        model = SVC(probability=True, kernel='rbf')
        model.fit(X_scaled, y)
        self.save_model(model, scaler)

class DistributionDivergence:
    """
    Compares two stroke distributions using Jensen-Shannon Divergence.
    Useful for 'unsupervised' or 'template-matching' style analysis.
    """
    @staticmethod
    def jensen_shannon_divergence(p, q):
        p = np.array(p)
        q = np.array(q)
        # Normalize
        p /= (p.sum() + 1e-7)
        q /= (q.sum() + 1e-7)
        m = 0.5 * (p + q)
        return 0.5 * (DistributionDivergence.kl_divergence(p, m) + 
                     DistributionDivergence.kl_divergence(q, m))

    @staticmethod
    def kl_divergence(p, q):
        return np.sum(np.where(p != 0, p * np.log(p / (q + 1e-7) + 1e-7), 0))
