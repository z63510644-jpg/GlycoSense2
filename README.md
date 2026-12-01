# GlycoSense Web — clean architecture starter

A clean rebuild using a React/Vite responsive frontend and a Python/FastAPI backend.

## What is included
- Responsive web UI for phones, tablets, iPads, and laptops.
- English/Arabic language switch with RTL layout.
- Dark/light theme.
- Blank patient form on first load.
- Demo values are inserted only after the user presses **Load demo data**.
- Animated Yes/No choice controls and restrained motion.
- Stateless API endpoint; no patient record is saved by this starter.
- Basic API tests and Docker development setup.

## Important medical limitation
The included scoring logic is a simple illustrative ruleset carried forward only as a software demonstration. It is not clinically validated, is not a probability, cannot diagnose disease, and must not be used for medical decisions. A qualified clinical team must review and validate any future clinical logic.

## Run locally without Docker

### Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend (new terminal)
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173

## Run with Docker Compose
```bash
docker compose up --build
```
Open http://localhost:5173

## Tests
```bash
cd backend
pytest -q
```

## Performance and scaling notes
This is a foundation, not a load-tested production deployment.
- API requests are stateless and do not keep patient data in server memory.
- For production, serve the built frontend through a CDN/static host.
- Run multiple API replicas behind a load balancer; size worker count based on CPU and measured workload.
- Restrict CORS to the deployed frontend origin.
- Add request-size limits, rate limiting, structured logs, monitoring, TLS, and health checks at the edge.
- Avoid storing identifiable health information unless there is a documented need, appropriate security controls, and applicable legal/privacy review.
- Run load tests (for example with k6 or Locust) against the actual hosting plan before claiming a concurrent-user capacity.
- Do not cache patient-specific requests or responses in shared caches.

## Project structure
```text
GlycoSense_Web/
├── backend/
│   ├── app/main.py
│   ├── tests/test_api.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/App.jsx
│   ├── src/styles.css
│   ├── index.html
│   └── package.json
├── docker-compose.yml
└── README.md
```
