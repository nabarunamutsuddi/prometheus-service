from fastapi import FastAPI, Request, Query
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
import time
import uuid
from datetime import datetime, timezone

app = FastAPI()

# -----------------------------
# Startup time
# -----------------------------
START_TIME = time.time()

# -----------------------------
# Prometheus Counter
# -----------------------------
http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests"
)

# -----------------------------
# In-memory logs
# -----------------------------
logs = []
MAX_LOGS = 1000

EMAIL = "23f2002065@ds.study.iitm.ac.in"


@app.middleware("http")
async def log_requests(request: Request, call_next):
    # Increment counter for EVERY request
    http_requests_total.inc()

    request_id = str(uuid.uuid4())

    log_entry = {
        "level": "INFO",
        "ts": datetime.now(timezone.utc).isoformat(),
        "path": request.url.path,
        "request_id": request_id
    }

    logs.append(log_entry)

    if len(logs) > MAX_LOGS:
        logs.pop(0)

    response = await call_next(request)

    response.headers["X-Request-ID"] = request_id

    return response


@app.get("/work")
async def work(n: int = Query(..., ge=0)):
    # Simulate K units of work
    total = 0
    for _ in range(n):
        total += 1

    return {
        "email": EMAIL,
        "done": n
    }


@app.get("/metrics")
async def metrics():
    return PlainTextResponse(
        generate_latest().decode("utf-8"),
        media_type=CONTENT_TYPE_LATEST
    )


@app.get("/healthz")
async def healthz():
    return {
        "status": "ok",
        "uptime_s": time.time() - START_TIME
    }


@app.get("/logs/tail")
async def logs_tail(limit: int = Query(10, ge=1)):
    return logs[-limit:]