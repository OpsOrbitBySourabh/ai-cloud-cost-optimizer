from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Any

from azure.monitor.query import MetricAggregationType, MetricsQueryClient

from .azure_auth import get_credential
from . import settings


@dataclass
class MetricPoint:
    timestamp: str
    value: float | None


@dataclass
class MetricSeries:
    name: str
    aggregation: str
    points: list[MetricPoint]


@dataclass
class MetricsSummary:
    resource_id: str
    window_days: int
    generated_at_utc: str
    metrics: list[MetricSeries]

    def to_dict(self) -> dict[str, Any]:
        return {
            "resource_id": self.resource_id,
            "window_days": self.window_days,
            "generated_at_utc": self.generated_at_utc,
            "metrics": [
                {
                    "name": m.name,
                    "aggregation": m.aggregation,
                    "points": [
                        {"timestamp": p.timestamp, "value": p.value} for p in m.points
                    ],
                }
                for m in self.metrics
            ],
        }


def resolve_aks_resource_id() -> str:
    if settings.AKS_RESOURCE_ID:
        return settings.AKS_RESOURCE_ID

    # Minimal fallback, user can fill later
    if not (settings.AZURE_SUBSCRIPTION_ID and settings.AZURE_RESOURCE_GROUP and settings.AKS_CLUSTER_NAME):
        raise RuntimeError(
            "Set AKS_RESOURCE_ID or (AZURE_SUBSCRIPTION_ID, AZURE_RESOURCE_GROUP, AKS_CLUSTER_NAME)."
        )

    return (
        f"/subscriptions/{settings.AZURE_SUBSCRIPTION_ID}"
        f"/resourceGroups/{settings.AZURE_RESOURCE_GROUP}"
        f"/providers/Microsoft.ContainerService/managedClusters/{settings.AKS_CLUSTER_NAME}"
    )


def query_aks_metrics(days: int = 7) -> MetricsSummary:
    resource_id = resolve_aks_resource_id()

    cred = get_credential()
    client = MetricsQueryClient(cred)

    end = dt.datetime.now(dt.timezone.utc)
    start = end - dt.timedelta(days=days)

    # NOTE: Metric names vary by resource/provider/namespace.
    # We intentionally query common AKS/ContainerService metrics by name.
    # If your cluster exposes different names, update these.
    metric_names = [
        "node_cpu_usage_percentage",
        "node_memory_usage_percentage",
        "node_count",
    ]

    series: list[MetricSeries] = []

    for metric_name in metric_names:
        for agg in (MetricAggregationType.AVERAGE, MetricAggregationType.P95):
            resp = client.query_resource(
                resource_id,
                metric_names=[metric_name],
                timespan=(start, end),
                aggregations=[agg],
            )

            # Best-effort parse
            for m in resp.metrics:
                if not m.timeseries:
                    series.append(MetricSeries(name=metric_name, aggregation=str(agg), points=[]))
                    continue
                # pick first timeseries
                ts = m.timeseries[0]
                points: list[MetricPoint] = []
                for d in ts.data:
                    v = getattr(d, "average", None)
                    if agg == MetricAggregationType.P95:
                        v = getattr(d, "p95", None)
                    points.append(MetricPoint(timestamp=d.timestamp.isoformat(), value=v))
                series.append(MetricSeries(name=metric_name, aggregation=str(agg), points=points))

    return MetricsSummary(
        resource_id=resource_id,
        window_days=days,
        generated_at_utc=end.isoformat(),
        metrics=series,
    )
