from __future__ import annotations

from fastapi import FastAPI

from .azure_monitor import query_aks_metrics
from .recommender import generate_from_metrics

app = FastAPI(title="AI Cost Optimization Advisor", version="0.1.0")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/analyze")
def analyze(days: int = 7):
    metrics = query_aks_metrics(days=days)
    report = generate_from_metrics(metrics.to_dict())
    return {"days": days, "resource_id": metrics.resource_id, "report": report}
