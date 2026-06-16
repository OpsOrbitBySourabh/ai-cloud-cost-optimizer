from __future__ import annotations

import argparse
import json

from .azure_monitor import query_aks_metrics
from .recommender import generate_from_metrics


def main():
    p = argparse.ArgumentParser(prog="aco", description="AI Cost Optimization Advisor")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("analyze", help="Analyze AKS metrics and output recommendations")
    a.add_argument("--days", type=int, default=7, help="Window in days (default: 7)")
    a.add_argument("--json", action="store_true", help="Output raw metrics JSON too")

    args = p.parse_args()

    if args.cmd == "analyze":
        metrics = query_aks_metrics(days=args.days)
        metrics_dict = metrics.to_dict()
        report = generate_from_metrics(metrics_dict)

        if args.json:
            print(json.dumps(metrics_dict, indent=2))
            print("\n---\n")

        print(report)
