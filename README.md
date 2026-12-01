# GlycoSense2

A bilingual Arabic/English educational health-indicator demo with a React/Vite frontend and a FastAPI backend.

## Repository layout

```text
frontend/
  src/App.jsx
  src/main.jsx
  src/styles.css
  index.html
  package.json
  vite.config.js
  .env.example
backend/
  app/__init__.py
  app/main.py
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

Do not use the example/placeholder URLs as real deployment URLs.

## Tests

```bash
cd backend
pip install -r requirements.txt
pytest -q
```

## Medical and privacy notice

The scoring logic is a simple illustrative ruleset. It is not clinically validated and must not be used for diagnosis or medical decisions. The demo API is stateless and does not persist submitted patient data. Before any real-patient use, obtain clinical validation and complete privacy, security, monitoring, rate-limit, and load-testing reviews. No production performance or concurrency guarantee is implied.
