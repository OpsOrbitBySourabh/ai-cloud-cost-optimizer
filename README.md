# AI Cost Optimization Advisor (AKS)

An AI-powered advisor that analyzes **Azure Monitor** metrics for your **AKS** cluster and suggests cost optimizations:

- Checks **CPU usage**, **memory usage**, **node utilization**
- Recommends **right-sizing** and **scaling** actions

This repo supports **two modes**:

1) **Foundry Agent mode (azd-ready)** — use `agent.yaml` to run a tool-using agent.
2) **Direct OpenAI mode** — run the API/CLI and generate recommendations with model `gpt-4.1-mini`.

---

## What you get

- FastAPI service (`/analyze`) to generate recommendations from Azure metrics
- CLI command (`aco analyze`) for quick runs
- Dockerfile + Kubernetes manifests (AKS-ready)
- Step-by-step instructions for:
  - Auth via **Azure CLI** (`az login`)
  - Auth via **Managed Identity** (best for AKS)

---

## Architecture (simple)

1. Collect metrics from Azure Monitor (last 7 days, Average + P95)
2. Normalize metrics into a compact JSON summary
3. Ask AI to produce:
   - Findings
   - Potential waste
   - Recommended right-sizing/scaling
   - Safety checks

---

## Prerequisites

### Local
- Python **3.11+**
- An OpenAI API key (or Azure OpenAI/Foundry connection later)

### For Azure Monitor metrics
Choose one auth method:

**Option A — Azure CLI (easy for local dev):**
- Install Azure CLI
- Run: `az login`

**Option B — Managed Identity (best for AKS runtime):**
- Enable managed identity on the workload (AKS Workload Identity or node managed identity)
- Grant permissions to read metrics

---

## Step-by-step: Run locally (Direct OpenAI mode)

### 1) Clone
```bash
git clone https://github.com/OpsOrbitBySourabh/ai-cloud-cost-optimizer.git
cd ai-cloud-cost-optimizer
```

### 2) Create `.env`
Copy:
- `.env.example` → `.env`

Fill values:
- `OPENAI_API_KEY` (required)
- `OPENAI_MODEL` (default: `gpt-4.1-mini`)
- `AZURE_SUBSCRIPTION_ID` (you can fill later)
- `AKS_RESOURCE_ID` (recommended)

### 3) Install
```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -e .
```

### 4) Login to Azure (Option A)
```bash
az login
```

### 5) Run analysis (CLI)
```bash
aco analyze --days 7
```

### 6) Run API
```bash
uvicorn cost_optimizer.api:app --host 0.0.0.0 --port 8000
```

Open:
- http://localhost:8000/docs

---

## Step-by-step: Run in AKS (Managed Identity)

### 1) Build & push image
```bash
docker build -t ai-cloud-cost-optimizer:1.0.0 .
```
Push to your registry (ACR recommended).

### 2) Configure identity
Use one:

- **AKS Workload Identity** (recommended)
- **Node managed identity**

Grant at minimum:
- Metrics read access on the AKS resource (see notes below)

### 3) Deploy
Update image in `k8s/deployment.yaml`, then:
```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
```

---

## Required environment variables

- `OPENAI_API_KEY`
- `OPENAI_MODEL` (default: `gpt-4.1-mini`)

For Azure Monitor:
- `AKS_RESOURCE_ID` (preferred) — the full Azure resource ID of your AKS cluster
- OR (`AZURE_SUBSCRIPTION_ID`, `AZURE_RESOURCE_GROUP`, `AKS_CLUSTER_NAME`)

---

## Notes about Azure permissions

To read metrics you typically need:
- `Monitoring Reader` role on the target resource or resource group

---

## Foundry Agent mode (azd-ready)

- `agent.yaml` defines the agent instructions and tools.
- The tool entrypoints call the same metrics collector + recommendation generator.

(You can connect to Foundry later by filling in the Foundry project/connection values.)
