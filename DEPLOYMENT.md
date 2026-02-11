# Deployment Guide: Forensic Signature Analysis System

## Overview
This system performs forensic analysis of handwritten signatures using stroke-line distribution analysis. It extracts geometric primitives (orientation, length, curvature, transitions) and classifies signatures based on writing style patterns.

## Architecture
- **Backend**: FastAPI (Python) - Forensic analysis engine
- **Frontend**: React + Vite - Interactive visualization
- **ML Model**: SVM classifier trained on stroke distributions
- **Containerization**: Docker + Docker Compose

---

## Local Development

### Prerequisites
- Python 3.9+
- Node.js 18+
- Docker (optional)

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Train the Model
```bash
cd scripts
python train_baseline.py
```

This generates `models/signature_model.pkl` with a synthetic dataset.

---

## Docker Deployment

### Build and Run
```bash
docker-compose up --build
```

This starts:
- Backend on `http://localhost:8000`
- Frontend on `http://localhost:5173`

### Production Build
```bash
# Backend
cd backend
docker build -t signature-backend .
docker run -p 8000:8000 -v $(pwd)/../models:/app/models signature-backend

# Frontend
cd frontend
npm run build
# Serve the dist/ folder with nginx or similar
```

---

## Cloud Deployment (Render)

### Backend (Web Service)

1. **Create `render.yaml` in project root:**
```yaml
services:
  - type: web
    name: signature-backend
    env: python
    buildCommand: "cd backend && pip install -r requirements.txt"
    startCommand: "cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT"
    envVars:
      - key: PYTHON_VERSION
        value: 3.9.0
```

2. **Push to GitHub**
3. **Connect to Render** → New Web Service → Select repo
4. **Environment Variables**: None required (model is bundled)

### Frontend (Static Site)

1. **Update `frontend/src/App.jsx`:**
```javascript
const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";
```

2. **Create `.env.production` in frontend:**
```
VITE_API_URL=https://signature-backend.onrender.com
```

3. **Deploy as Static Site on Render:**
   - Build Command: `cd frontend && npm install && npm run build`
   - Publish Directory: `frontend/dist`

---

## Alternative: Heroku Deployment

### Backend
```bash
# Add Procfile in backend/
web: uvicorn app.main:app --host 0.0.0.0 --port $PORT

# Deploy
heroku create signature-forensic-api
git subtree push --prefix backend heroku main
```

### Frontend
```bash
# Build static files
cd frontend
npm run build

# Deploy to Netlify/Vercel
netlify deploy --prod --dir=dist
```

---

## Environment Variables

### Backend
- `MODEL_PATH`: Path to trained model (default: `models/signature_model.pkl`)
- `PORT`: Server port (default: 8000)

### Frontend
- `VITE_API_URL`: Backend API endpoint

---

## API Endpoints

### `POST /analyze`
Upload signature image for analysis.

**Request:**
```bash
curl -X POST http://localhost:8000/analyze \
  -F "file=@signature.png"
```

**Response:**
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
    "orientations": { "hist": [...], "bins": [...], "entropy": 3.2 },
    "curvatures": { "hist": [...], "bins": [...], "entropy": 2.8 }
  },
  "viz_strokes": [
    { "coords": [[10,20], [11,21]], "curvature": 0.05 }
  ]
}
```

### `GET /health`
Health check endpoint.

### `GET /admin/metrics`
System performance metrics.

---

## Performance Optimization

### Backend
- Use `gunicorn` for production: `gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app`
- Enable caching for repeated analyses
- Optimize OpenCV operations with GPU support

### Frontend
- Enable code splitting in Vite
- Lazy load Chart.js components
- Use WebWorkers for heavy computations

---

## Security Considerations

1. **File Upload Validation**: Only accept image formats
2. **Rate Limiting**: Implement per-IP limits
3. **CORS**: Restrict to known domains in production
4. **Input Sanitization**: Validate image dimensions and file size

---

## Monitoring

### Logs
- Backend: `uvicorn` logs to stdout
- Frontend: Browser console + Sentry integration

### Metrics
- Track analysis success/rejection rates
- Monitor average processing time
- Alert on model confidence drops

---

## Troubleshooting

### "No model loaded" error
```bash
cd scripts
python train_baseline.py
```

### CORS errors
Update `backend/app/main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend.com"],
    ...
)
```

### Canvas not rendering
Check browser console for errors. Ensure `viz_strokes` has correct structure.

---

## License
MIT

## Contact
For issues, see the technical design document: `Signature_Analysis_Pipeline_Design.md`
