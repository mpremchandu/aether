from fastapi import FastAPI

app = FastAPI(title="AETHER Demo Service", version="0.1.0")


@app.get("/", tags=["service"])
def root() -> dict[str, str]:
    return {"service": "aether-demo", "status": "running"}


@app.get("/healthz", tags=["health"])
def healthz() -> dict[str, str]:
    return {"status": "ok"}
