# Hackathon Starter

Minimal starter with a Python + FastAPI backend and a React + Vite frontend.

## Structure

```text
backend/    FastAPI API with Pydantic validation and LLM wrapper
frontend/   Single-page React + Vite UI
```

## 1. Run Backend

### macOS / Linux

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --reload --port 8000
```

### Windows (PowerShell)

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn main:app --reload --port 8000
```

Verify the backend:

```bash
curl http://localhost:8000/health
# {"status":"ok"}
```

By default, `MOCK_MODE=true` in `backend/.env` returns fixed JSON with `"source": "mock"` without calling an LLM. Set `MOCK_MODE=false` and fill in `PRIMARY_*` and `FALLBACK_*` values in `backend/.env` to call live OpenAI-compatible endpoints.

## 2. Run Frontend

Open a second terminal:

### macOS / Linux

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

### Windows (PowerShell)

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open `http://localhost:5173` in your browser.

## Troubleshooting

- **Missing `.env`:** Copy `.env.example` to `.env` in both `backend/` and `frontend/`. Without `frontend/.env`, the UI reports `Missing VITE_API_URL in frontend/.env`. Without `backend/.env`, `MOCK_MODE` defaults to `false` and LLM calls fail unless provider variables are set.
- **CORS errors:** Open the frontend at `http://localhost:5173` or `http://127.0.0.1:5173`. Other origins are blocked by `CORSMiddleware` in `backend/main.py`.
- **Invalid API keys:** If `MOCK_MODE=false` and a provider returns `401`/`403`, verify `PRIMARY_API_KEY` and `FALLBACK_API_KEY` in `backend/.env` (and ensure `PRIMARY_API_URL` / `FALLBACK_API_URL` match your provider). Restart `uvicorn` after editing `.env`.
