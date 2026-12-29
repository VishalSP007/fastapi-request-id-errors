# FastAPI Request ID & Structured Error Demo

Minimal demo showing how to propagate `X-Request-ID` across middleware, logs (`ContextVar`), and consistent JSON error handlers in FastAPI.

## Setup

```bash
pip install -r requirements.txt
```

## Run

Terminal 1:

```bash
uvicorn app:app --host 127.0.0.1 --port 8000
```

Terminal 2:

```bash
python test_requests.py
```
