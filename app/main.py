
import time

from fastapi import FastAPI, Request, Response
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    Counter,
    Gauge,
    Histogram,
    generate_latest,
)

app = FastAPI(title="AETHER Demo Service", version="0.1.0")

# Total HTTP requests handled by the application.
HTTP_REQUESTS_TOTAL = Counter(
    "aether_http_requests_total",
    "Total number of HTTP requests handled by AETHER.",
    ["method", "route", "status_code"],
)

# Distribution of HTTP request durations, measured in seconds.
HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "aether_http_request_duration_seconds",
    "HTTP request duration in seconds.",
    ["method", "route"],
)

# Number of requests currently being processed.
HTTP_REQUESTS_IN_PROGRESS = Gauge(
    "aether_http_requests_in_progress",
    "Number of HTTP requests currently being processed.",
)


@app.middleware("http")
async def observe_http_requests(request: Request, call_next):
    # Do not count Prometheus scraping as application traffic.
    if request.url.path == "/metrics":
        return await call_next(request)

    start_time = time.perf_counter()
    status_code = 500

    HTTP_REQUESTS_IN_PROGRESS.inc()

    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        duration = time.perf_counter() - start_time

        route = request.scope.get("route")
        route_path = getattr(route, "path", "unmatched")

        HTTP_REQUESTS_TOTAL.labels(
            method=request.method,
            route=route_path,
            status_code=str(status_code),
        ).inc()

        HTTP_REQUEST_DURATION_SECONDS.labels(
            method=request.method,
            route=route_path,
        ).observe(duration)

        HTTP_REQUESTS_IN_PROGRESS.dec()


@app.get("/", tags=["service"])
def root() -> dict[str, str]:
    return {"service": "aether-demo", "status": "running"}


@app.get("/healthz", tags=["health"])
def healthz() -> dict[str, str]:
    return {"status": "ok"}

@app.get("/metrics", tags=["monitoring"])
def metrics() -> Response:
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )
