from __future__ import annotations

import json

from openai import OpenAI

from . import settings


SYSTEM_PROMPT = """You are an Azure FinOps and SRE advisor for AKS.
Given a JSON metrics summary from Azure Monitor, identify over-provisioning and cost waste.

Focus on:
- CPU usage and memory usage (Average and P95)
- Node utilization and potential idle capacity
- Right-sizing (requests/limits), HPA/VPA guidance, nodepool scaling

Return Markdown with headings EXACTLY:

## Summary
## Observations
## Recommendations
## Safety Checks
## Next Data To Collect

Rules:
- Be specific and actionable.
- If data is missing or metric names look wrong, say what to fix.
- Do not invent numbers not present in input.
"""


def generate_from_metrics(metrics_summary: dict) -> str:
    if not settings.OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is not set")

    client = OpenAI(api_key=settings.OPENAI_API_KEY)

    resp = client.responses.create(
        model=settings.OPENAI_MODEL,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": "Here is the metrics summary JSON:\n" + json.dumps(metrics_summary) + "\n",
            },
        ],
    )

    out = getattr(resp, "output_text", None)
    return out or str(resp)
