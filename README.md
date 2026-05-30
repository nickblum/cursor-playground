# Ping Service

A minimal FastAPI service with a health-check style ping endpoint.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Endpoints

| Method | Path   | Description                          |
|--------|--------|--------------------------------------|
| GET    | `/ping` | Returns `{"status": "ok"}`          |

Example:

```bash
curl http://localhost:8000/ping
```
