# Render Deployment Checklist

## Pre-Deployment

- [ ] Code pushed to GitHub repository
- [ ] Model trained (`python scripts/train_baseline.py`)
- [ ] All dependencies in `requirements.txt` and `package.json`
- [ ] Environment variables documented

## Render Setup

### 1. Create Render Account
- [ ] Sign up at https://render.com
- [ ] Connect GitHub account

### 2. Deploy via Blueprint (Recommended)

- [ ] Go to Render Dashboard
- [ ] Click "New" → "Blueprint"
- [ ] Select your GitHub repository
- [ ] Render will detect `render.yaml` automatically
- [ ] Review the configuration:
  - Backend: `signature-forensic-api` (Web Service)
  - Frontend: `signature-forensic-frontend` (Static Site)
- [ ] Click "Apply" to deploy both services

### 3. Manual Deployment (Alternative)

#### Backend
- [ ] New → Web Service
- [ ] Connect repository
- [ ] Settings:
  - **Name**: `signature-forensic-api`
  - **Environment**: Python 3
  - **Build Command**: `cd backend && pip install -r requirements.txt && cd ../scripts && python train_baseline.py`
  - **Start Command**: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
  - **Health Check Path**: `/health`

#### Frontend
- [ ] New → Static Site
- [ ] Connect repository
- [ ] Settings:
  - **Name**: `signature-forensic-frontend`
  - **Build Command**: `cd frontend && npm install && npm run build`
  - **Publish Directory**: `frontend/dist`
  - **Rewrite Rule**: `/*` → `/index.html`
- [ ] Environment Variables:
  - `VITE_API_URL`: `https://signature-forensic-api.onrender.com`

## Post-Deployment

- [ ] Backend health check: `https://signature-forensic-api.onrender.com/health`
- [ ] Frontend loads: `https://signature-forensic-frontend.onrender.com`
- [ ] Test upload functionality
- [ ] Verify CORS is working
- [ ] Check API docs: `https://signature-forensic-api.onrender.com/docs`

## Troubleshooting

### Build Fails
- Check build logs in Render dashboard
- Verify Python version (3.9+)
- Ensure all dependencies are in `requirements.txt`

### Frontend Can't Connect to Backend
- Verify `VITE_API_URL` environment variable
- Check CORS settings in `backend/app/main.py`
- Ensure backend is deployed and healthy

### Model Not Found
- Verify model training runs in build command
- Check `models/` directory is included in deployment
- Review build logs for training script output

## Free Tier Limitations

- Backend will spin down after 15 minutes of inactivity
- First request after spin-down will be slow (~30 seconds)
- 750 hours/month free (sufficient for demos)

## Upgrade Options

For production use:
- [ ] Upgrade to paid plan ($7/month) for always-on backend
- [ ] Add custom domain
- [ ] Enable automatic deployments on git push
- [ ] Set up monitoring and alerts

## Alternative: Heroku

If using Heroku instead:

### Backend
```bash
heroku create signature-forensic-api
heroku buildpacks:set heroku/python
git subtree push --prefix backend heroku main
```

### Frontend
Deploy to Netlify or Vercel:
```bash
cd frontend
npm run build
netlify deploy --prod --dir=dist
```

## Success Criteria

✅ Backend returns 200 on `/health`  
✅ Frontend loads without errors  
✅ Can upload and analyze a signature  
✅ Curvature visualization renders  
✅ Distribution charts display  
✅ Confidence scores shown  

---

**Estimated Deployment Time**: 10-15 minutes  
**Cost**: Free (with limitations) or $7/month (always-on)
