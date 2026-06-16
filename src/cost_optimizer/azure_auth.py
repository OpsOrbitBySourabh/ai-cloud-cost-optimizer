from __future__ import annotations

from azure.identity import DefaultAzureCredential, ManagedIdentityCredential

from . import settings


def get_credential():
    # DefaultAzureCredential supports Azure CLI login, VS Code, Managed Identity, etc.
    # We optionally force Managed Identity for AKS runtime.
    if settings.USE_MANAGED_IDENTITY:
        return ManagedIdentityCredential()
    return DefaultAzureCredential(exclude_interactive_browser_credential=False)
