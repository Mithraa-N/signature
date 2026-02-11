# Forensic Signature Analysis System

A production-ready system for analyzing handwritten signatures using cloud-of-line stroke distributions.

A professional forensic analysis tool that examines handwritten signatures using **stroke-line distribution analysis**. This system extracts geometric primitives from signature images and classifies writing styles based on scientifically-grounded motor habit patterns.

![System Status](https://img.shields.io/badge/status-operational-success)
![Python](https://img.shields.io/badge/python-3.9+-blue)
![React](https://img.shields.io/badge/react-18.3-blue)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 🎯 Features

### Core Capabilities
- **Stroke Extraction**: Advanced skeletonization with junction detection and pruning
- **Geometric Analysis**: Extracts orientation, length, curvature, and directional transitions
- **Distribution Modeling**: Histogram-based feature representation with entropy calculation
- **Style Classification**: SVM-based classifier for script style identification
- **Interactive Visualization**: Curvature-colored stroke rendering with real-time analysis

### Scientific Rigor
- **Interpretable Features**: All metrics map to forensic writing habits
- **Rejection Logic**: Automatically rejects low-quality or insufficient data
- **Entropy Metrics**: Quantifies signature complexity and predictability
- **Baseline Comparison**: HOG + SVM baseline for validation

### Limitations (By Design)
- ❌ No demographic inference (age/gender/ethnicity)
- ❌ No geographic location prediction
- ✅ Style-based classification only (e.g., "Latin-Style" vs "Angular-Style")
- ✅ Requires >150dpi for reliable curvature extraction

---

## 🏗️ Architecture

```
signature/
├── backend/                 # FastAPI server
│   ├── app/
│   │   ├── core/
│   │   │   ├── forensic_engine.py    # Stroke extraction & feature computation
│   │   │   └── classifier.py         # SVM classifier
│   │   ├── schemas/
│   │   │   └── response.py           # Pydantic models
│   │   └── main.py                   # API endpoints
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                # React + Vite
│   ├── src/
│   │   ├── App.jsx                   # Main UI
│   │   └── index.css                 # Dark theme styling
│   ├── Dockerfile.frontend
│   └── package.json
├── models/
│   └── signature_model.pkl           # Trained SVM model
├── scripts/
│   └── train_baseline.py             # Model training script
├── docker-compose.yml
├── render.yaml                       # Render deployment config
├── Signature_Analysis_Pipeline_Design.md  # Technical design doc
└── DEPLOYMENT.md                     # Deployment guide
```

---

## 🚀 Quick Start

### Local Development

#### 1. Clone and Setup
```bash
git clone <your-repo-url>
cd signature
```

#### 2. Train the Model
```bash
pip install scikit-learn numpy joblib
python scripts/train_baseline.py
```

#### 3. Start Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 4. Start Frontend
```bash
cd frontend
npm install
npm run dev
```

#### 5. Open Browser
Navigate to `http://localhost:5173`

### Docker Deployment
```bash
docker-compose up --build
```

---

## 📊 API Usage

### Analyze Signature
```bash
curl -X POST http://localhost:8000/analyze \
  -F "file=@signature.png" \
  | jq
```

### Response Structure
```json
{
  "status": "Success",
  "is_valid": true,
  "num_strokes": 42,
  "prediction": {
    "label": "Latin-Style",
    "confidence": 0.87,
    "reliable": true
  },
  "distributions": {
    "orientations": {
      "hist": [0.02, 0.15, 0.28, ...],
      "bins": [0, 10, 20, ...],
      "entropy": 3.24
    },
    "curvatures": { ... },
    "transitions": { ... }
  },
  "viz_strokes": [
    {
      "coords": [[10, 20], [11, 21], ...],
      "curvature": 0.05
    }
  ]
}
```

---

## 🎨 Frontend Features

### Curvature Visualization
- **Blue**: Low curvature (straight strokes)
- **Green**: Moderate curvature
- **Yellow**: High curvature
- **Red**: Very high curvature (sharp turns)

### Analysis Panel
- Classification result with confidence score
- Distribution histograms for all features
- Forensic audit metrics (stroke count, entropy)
- System limitations disclaimer

---

## 🔬 Technical Details

### Stroke Extraction Pipeline
1. **Preprocessing**: Adaptive thresholding + median blur
2. **Skeletonization**: Zhang-Suen thinning algorithm
3. **Segmentation**: Junction detection via neighbor counting
4. **Pruning**: Remove spurious branches < median stroke width
5. **Subdivision**: Recursive Douglas-Peucker for linear primitives

### Feature Computation
- **Orientation (θ)**: `atan2(dy, dx) % 180°` (18 bins)
- **Length (l)**: Euclidean chord length
- **Curvature (κ)**: `(arc_length / chord_length) - 1`
- **Transitions (Δφ)**: Angular change between consecutive segments

### Classification
- **Model**: RBF-kernel SVM with probability estimates
- **Features**: Concatenated orientation + curvature histograms (38D)
- **Rejection**: Confidence < 0.65 flagged as "Low Confidence"

---

## 🌐 Cloud Deployment

### Render (Recommended)
1. Push code to GitHub
2. Connect repository to Render
3. Use the included `render.yaml` blueprint
4. Deploy automatically

See [DEPLOYMENT.md](./DEPLOYMENT.md) for detailed instructions.

### Alternative Platforms
- **Heroku**: See deployment guide
- **AWS**: Use ECS + S3 for static frontend
- **Google Cloud**: Cloud Run + Cloud Storage

---

## 📖 Documentation

- **[Technical Design](./Signature_Analysis_Pipeline_Design.md)**: Mathematical formulation and forensic validity
- **[Deployment Guide](./DEPLOYMENT.md)**: Step-by-step deployment instructions
- **API Docs**: Visit `/docs` when backend is running (FastAPI auto-generated)

---

## 🧪 Testing

### Backend
```bash
cd backend
pytest tests/
```

### Frontend
```bash
cd frontend
npm test
```

### Integration Test
```bash
# Upload a test signature
curl -X POST http://localhost:8000/analyze \
  -F "file=@test_signature.png"
```

---

## 🛠️ Development

### Adding New Features
1. Update `forensic_engine.py` for new feature extraction
2. Retrain model with `train_baseline.py`
3. Update `response.py` schema
4. Add visualization in `App.jsx`

### Code Style
- **Backend**: Black formatter, type hints
- **Frontend**: ESLint + Prettier

---

## 📝 License

MIT License - See LICENSE file for details

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit changes with clear messages
4. Submit a pull request

---

## 📧 Contact

For technical questions, refer to the design document or open an issue.

---

## 🎓 Citation

If you use this system in research, please cite:
```
Forensic Signature Analysis via Stroke-Line Distributions
Technical Design Document, 2026
```

---

## ⚠️ Disclaimer

This system is designed for **educational and research purposes**. It should not be used as the sole basis for forensic conclusions in legal proceedings. Always consult certified forensic document examiners for official analysis.
