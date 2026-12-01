# GlycoSense2 — corrected deployment structure

This package reorganizes the existing GlycoSense2 code into the directory layout expected by its deployment configuration and fixes the frontend-to-API URL for separate hosting.

## Project structure

```text
GlycoSense2/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   └── main.py
│   ├── tests/test_api.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── styles.css
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── .env.example
├── docker-compose.yml
├── .gitignore
└── README.md
```

## Run locally

### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend (second terminal)
```bash
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`. Vite proxies `/api` requests to the local FastAPI service on port 8000.

## Deploy separately

### Backend on Render (Docker)
- Create a new Web Service from this repository.
- Select Docker as the runtime.
- Set the Dockerfile path to `backend/Dockerfile`.
- Set the build context/root directory to `backend` if the dashboard asks for it.
- Add `FRONTEND_ORIGINS` with the exact deployed Vercel origin, e.g. `https://your-project.vercel.app`.
- After deployment, check `https://YOUR-API-HOST/api/health`.

### Frontend on Vercel
- Import this repository.
- Set the Root Directory to `frontend`.
- Framework preset: Vite.
- Build command: `npm run build`.
- Output directory: `dist`.
- Add environment variable `VITE_API_BASE_URL` with the deployed API origin, e.g. `https://your-api.onrender.com` (no trailing slash).
- Redeploy after adding or changing the variable.

The actual Vercel and Render URLs must be supplied after deployment. Do not paste placeholder URLs.

## Docker Compose development
From the repository root:
```bash
docker compose up --build
```
Open `http://localhost:5173`.

## Tests
```bash
cd backend
pip install -r requirements.txt
pytest -q
```

## Important medical limitation
The included scoring logic is a simple illustrative ruleset. It is not clinically validated, is not a medical diagnosis or probability, and must not be used for medical decisions. A qualified clinical team must review and validate any future clinical logic.

## Performance and privacy
This is not a load-tested production service. Requests are stateless and no patient record is stored by this starter. Production capacity depends on hosting resources, worker configuration, network conditions, and measured workload. Run load tests against the selected hosting plan before making concurrency or speed claims. Add monitoring, rate limiting, request limits, TLS, and a privacy/security review before collecting real patient information.
