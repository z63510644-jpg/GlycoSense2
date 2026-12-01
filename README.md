# GlycoSense2

A bilingual Arabic/English educational health-indicator experience with a React/Vite frontend and FastAPI backend.

## What is included
- Existing bilingual React interface with light/dark appearance and separate input/results views.
- Existing transparent illustrative rules-based indicator score.
- A scikit-learn classification workflow trained on the Pima Indians Diabetes dataset.
- Comparison of Logistic Regression, Random Forest, Decision Tree, and K-Nearest Neighbors.
- Five-fold cross-validation on the training split for model selection, followed by holdout evaluation.
- Stateless API endpoints for model metrics and educational model output.

## Machine-learning scope
The current interface supplies three features to the ML model: glucose, BMI, and age. The dataset's glucose variable is measured during a 2-hour oral glucose tolerance test, not a fasting test. Zero values in glucose and BMI are treated as missing and imputed within the training pipeline.

The dataset contains 768 records from women aged 21 or older in the Pima Indian community. It is a limited historical dataset and is not representative of every person or population. The model output score is a classifier output, **not** an individual's clinical probability or diagnosis. This app is for coursework and educational demonstration only.

Dataset mirror: [Kabin24/Pima-Indians-Diabetes-Dataset](https://github.com/Kabin24/Pima-Indians-Diabetes-Dataset/blob/main/diabetes.csv).

## Repository layout
```text
frontend/
  src/App.jsx
  src/main.jsx
  src/styles.css
  index.html
  package.json
  vite.config.js
backend/
  app/main.py
  app/ml_model.py
  data/diabetes.csv
  tests/test_api.py
  requirements.txt
  Dockerfile
  .env.example
docker-compose.yml
.gitignore
README.md
```

## Run locally

### 1. Start the API
```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2. Start the frontend in a second terminal
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173. Vite proxies /api requests to http://127.0.0.1:8000.

## API endpoints
- `GET /api/health` — service health.
- `POST /api/assess` — existing illustrative rules-based score.
- `GET /api/ml/metrics` — selected model, holdout metrics, and cross-validation comparison.
- `POST /api/ml/predict` — educational class output for age, 2-hour glucose, and BMI.

## Deployment
### Frontend (Vercel)
- Import this repository and set Root Directory to `frontend`.
- Framework preset: Vite.
- Build command: `npm run build`.
- Output directory: `dist`.
- Set `VITE_API_BASE_URL` to the deployed backend origin (no trailing slash).

### Backend (Render or another Docker host)
- Create a Docker web service from this repository.
- Set Dockerfile path to `backend/Dockerfile` and build context/root directory to `backend`.
- Set `FRONTEND_ORIGINS` to the exact deployed frontend origin.
- After deployment, check `/api/health`.

## Tests
```bash
cd backend
pip install -r requirements.txt
pytest -q
```

## Medical and privacy notice
Both the rules-based score and ML output are educational demonstrations only. Neither is clinically validated, a diagnosis, a clinical risk probability, or a substitute for professional medical advice. The API is stateless and does not persist submitted patient data. No production performance or concurrency guarantee is implied.
