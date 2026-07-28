from datetime import datetime, timezone

from fastapi import FastAPI

app = FastAPI(
    title="Task Tracker API",
    description="Module 1 — local development skeleton.",
    version="0.1.0",
)


@app.get("/health", tags=["meta"])
def health_check() -> dict:
    """Returns service status and current UTC timestamp."""
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
