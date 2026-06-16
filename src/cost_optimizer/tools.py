from __future__ import annotations

from typing import Any

from .azure_monitor import query_aks_metrics
from .recommender import generate_from_metrics


def get_aks_metrics(days: int = 7) -> dict[str, Any]:
    """Tool function for agent mode: returns metrics summary as JSON."""
    return query_aks_metrics(days=days).to_dict()


def generate_recommendations(metrics_summary: dict[str, Any]) -> str:
    """Tool function for agent mode: returns a Markdown report."""
    return generate_from_metrics(metrics_summary)
