# app/api/v1/routes/metrics.py
from __future__ import annotations
from fastapi import APIRouter, Response

router = APIRouter()

try:
    from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
    PROM_AVAILABLE = True
except Exception:
    PROM_AVAILABLE = False
    generate_latest = None
    CONTENT_TYPE_LATEST = "text/plain"

@router.get("/metrics")
def metrics():
    if not PROM_AVAILABLE:
        return Response("prometheus-client not installed", media_type="text/plain")
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
