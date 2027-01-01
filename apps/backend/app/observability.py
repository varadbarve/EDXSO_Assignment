import time

import psycopg
from fastapi import Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
from rq import Worker

REQUESTS = Counter("http_requests_total", "Requests", ["status"])
LATENCY = Histogram("http_request_duration_seconds", "Request duration")
DENIED = Counter("edxso_authz_denied_total", "Denied requests")
QUEUE = Gauge("edxso_queue_depth", "Jobs waiting")
WORKERS = Gauge("edxso_workers_alive", "Registered workers")
JOBS = Gauge("edxso_jobs", "Jobs by status", ["status"])


def install(app, queue, database_url):
    @app.middleware("http")
    async def measure(request, call_next):
        if request.url.path in ("/metrics", "/health"):
            return await call_next(request)
        start = time.perf_counter()
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            return response
        finally:
            REQUESTS.labels(str(status)).inc()
            LATENCY.observe(time.perf_counter() - start)
            if status in (401, 403) or (status == 404 and request.url.path.startswith("/api/jobs/")):
                DENIED.inc()

    @app.get("/metrics")
    def metrics():
        QUEUE.set(len(queue))
        WORKERS.set(len(Worker.all(connection=queue.connection)))
        with psycopg.connect(database_url) as conn:
            conn.execute("SELECT set_config('app.role', 'admin', true)")
            counts = dict(conn.execute("SELECT status, count(*) FROM jobs GROUP BY status").fetchall())
        for status in ("queued", "running", "retrying", "succeeded", "failed"):
            JOBS.labels(status).set(counts.get(status, 0))
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
