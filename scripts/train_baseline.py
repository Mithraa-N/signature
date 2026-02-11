import numpy as np
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
import joblib
import os

def generate_synthetic_data(n_samples=100):
    """
    Generate synthetic signature data based on continental writing styles.
    
    Continents mapped to script characteristics:
    - Europe: Cursive Latin, moderate slant (45-60°), smooth curves
    - Asia: Angular characters, vertical emphasis (80-100°), high curvature variance
    - Americas: Mixed styles, balanced orientation, moderate curvature
    - Africa: Varied styles with strong vertical components
    - Middle East: Right-to-left influence, unique angular patterns
    """
    X = []
    y = []
    
    # Europe: Latin cursive style
    # Characteristics: Smooth orientation around 45-60°, bell-shaped curvature
    for _ in range(n_samples):
        # 18 bins for orientation (0-180)
        orient = np.random.normal(loc=5, scale=2, size=18)  # peak around 50°
        orient[4:7] += np.random.uniform(3, 5)  # emphasize 40-70° range
        orient = np.maximum(orient, 0)
        orient /= orient.sum()
        
        # 20 bins for curvature (0-pi)
        curve = np.random.normal(loc=8, scale=2.5, size=20)  # moderate curvature
        curve = np.maximum(curve, 0)
        curve /= curve.sum()
        
        X.append(np.concatenate([orient, curve]))
        y.append("Europe")

    # Asia: Angular, vertical emphasis
    # Characteristics: Strong vertical/horizontal, high curvature variance
    for _ in range(n_samples):
        orient = np.zeros(18)
        orient[0:2] = np.random.uniform(4, 6, 2)  # 0-20° (horizontal)
        orient[8:11] = np.random.uniform(5, 7, 3)  # 80-110° (vertical)
        orient += np.random.normal(0, 0.8, 18)
        orient = np.maximum(orient, 0)
        orient /= orient.sum()
        
        curve = np.zeros(20)
        curve[0:3] = np.random.uniform(2, 4, 3)  # low curvature (straight)
        curve[15:20] = np.random.uniform(3, 5, 5)  # high curvature (angular turns)
        curve += np.random.normal(0, 1, 20)
        curve = np.maximum(curve, 0)
        curve /= curve.sum()
        
        X.append(np.concatenate([orient, curve]))
        y.append("Asia")

    # Americas: Mixed/balanced style
    # Characteristics: Distributed orientation, moderate everything
    for _ in range(n_samples):
        orient = np.random.uniform(0.5, 2, 18)  # more uniform distribution
        orient[3:8] += np.random.uniform(1, 2, 5)  # slight emphasis on 30-80°
        orient /= orient.sum()
        
        curve = np.random.uniform(0.5, 2, 20)
        curve[5:15] += np.random.uniform(0.5, 1.5, 10)  # mid-range curvature
        curve /= curve.sum()
        
        X.append(np.concatenate([orient, curve]))
        y.append("Americas")

    # Africa: Strong vertical components with variation
    # Characteristics: Vertical emphasis, varied curvature
    for _ in range(n_samples):
        orient = np.random.normal(loc=9, scale=3, size=18)  # peak around 90°
        orient[7:11] += np.random.uniform(2, 4, 4)  # emphasize 70-110°
        orient = np.maximum(orient, 0)
        orient /= orient.sum()
        
        curve = np.random.uniform(1, 3, 20)
        curve += np.random.normal(0, 1.5, 20)
        curve = np.maximum(curve, 0)
        curve /= curve.sum()
        
        X.append(np.concatenate([orient, curve]))
        y.append("Africa")

    # Middle East: Right-to-left influence, unique patterns
    # Characteristics: Specific angular patterns, distinctive curvature
    for _ in range(n_samples):
        orient = np.zeros(18)
        orient[1:4] = np.random.uniform(3, 5, 3)  # 10-40°
        orient[10:14] = np.random.uniform(4, 6, 4)  # 100-140°
        orient += np.random.normal(0, 1, 18)
        orient = np.maximum(orient, 0)
        orient /= orient.sum()
        
        curve = np.zeros(20)
        curve[2:6] = np.random.uniform(3, 5, 4)  # specific curvature patterns
        curve[12:17] = np.random.uniform(2, 4, 5)
        curve += np.random.normal(0, 1.2, 20)
        curve = np.maximum(curve, 0)
        curve /= curve.sum()
        
        X.append(np.concatenate([orient, curve]))
        y.append("Middle East")

    return np.array(X), np.array(y)

def train():
    print("Generating continent-based synthetic dataset...")
    print("Classes: Europe, Asia, Americas, Africa, Middle East")
    X, y = generate_synthetic_data(n_samples=100)
    
    print(f"Dataset shape: {X.shape}")
    print(f"Class distribution: {np.unique(y, return_counts=True)}")
    
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    print("Training SVM classifier...")
    model = SVC(probability=True, kernel='rbf', C=1.0, gamma='scale')
    model.fit(X_scaled, y)
    
    print(f"Model classes: {model.classes_}")
    
    os.makedirs("models", exist_ok=True)
    joblib.dump({'model': model, 'scaler': scaler}, "models/signature_model.pkl")
    print("✓ Model saved to models/signature_model.pkl")
    print("\nModel ready for continent-based signature analysis!")

if __name__ == "__main__":
    train()
