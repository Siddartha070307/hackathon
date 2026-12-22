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
