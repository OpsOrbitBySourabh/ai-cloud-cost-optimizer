import os


def env(name: str, default: str | None = None) -> str | None:
    v = os.getenv(name)
    return v if v is not None and v != "" else default


OPENAI_API_KEY = env("OPENAI_API_KEY")
OPENAI_MODEL = env("OPENAI_MODEL", "gpt-4.1-mini")

AKS_RESOURCE_ID = env("AKS_RESOURCE_ID")
AZURE_SUBSCRIPTION_ID = env("AZURE_SUBSCRIPTION_ID")
AZURE_RESOURCE_GROUP = env("AZURE_RESOURCE_GROUP")
AKS_CLUSTER_NAME = env("AKS_CLUSTER_NAME")

METRICS_DAYS = int(env("METRICS_DAYS", "7") or "7")
USE_MANAGED_IDENTITY = (env("USE_MANAGED_IDENTITY", "0") == "1")
