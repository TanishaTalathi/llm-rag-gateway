# LLM RAG Gateway — Cost-Optimized Retrieval Platform with Full Observability

A production-style Retrieval-Augmented Generation (RAG) platform that answers questions over a document corpus, routes each query to the cheapest capable model tier, caches semantically similar answers, grades its own answer quality, and exposes cost and quality as first-class metrics — all deployed on Kubernetes with autoscaling, monitored with Prometheus and Grafana, and shipped through a Jenkins CI/CD pipeline.

Built end-to-end and runs entirely locally (no cloud spend) using open models via Ollama.

---

## Why this project

Most RAG demos stop at "retrieve a chunk, call a model, print an answer." Real LLM systems have to worry about two things demos ignore: **cost** (every model call is money) and **trust** (models sometimes make things up). This platform is built around both — it minimizes cost through tiered routing and caching, and it monitors answer quality through an automated groundedness check. Every tool in the stack has a real job supporting those two goals.

---

## Architecture

![Architecture diagram](screenshots/architecture.svg)

**Design decision:** the stateful backing services (Qdrant, Redis, Prometheus, Grafana) run in Docker Compose, while the stateless application runs in Kubernetes with autoscaling, health probes, and externalized config. This mirrors a common real-world pattern — manage stateful infrastructure separately, treat the app as a scalable, replaceable workload.

---

## Key features

**Tiered cost routing.** A router classifies each query by complexity and sends simple factual lookups to a small, cheap model (`llama3.2`, 3B) and complex/reasoning queries to a larger model (`llama3.1:8b`). Using the expensive model for everything is wasteful; this routes to the cheapest tier that can handle the request.

**Semantic caching.** Incoming queries are embedded and compared against previously answered questions in Redis. A near-duplicate returns the cached answer instantly for essentially zero cost — no retrieval, no model call, no tokens.

**Groundedness self-check.** A lightweight LLM-as-judge scores whether each answer is actually supported by the retrieved context (0.0–1.0). Out-of-scope questions the model correctly declines score near zero — an automated early-warning signal for hallucination and drift.

**Simulated cost accounting.** Each tier is assigned a realistic per-token price, so every request computes a real dollar cost. A baseline endpoint (`/query-baseline`) forces the expensive model with no cache, giving a concrete comparison to measure savings against.

**Full observability.** 15+ custom Prometheus metrics span cost (per-request cost, cache hit rate, tokens per tier, tier distribution) and quality (groundedness score, retrieval relevance, latency percentiles), visualized across three Grafana dashboards.

**Kubernetes deployment with autoscaling.** The app runs as a Deployment with liveness/readiness probes, resource requests/limits, a ConfigMap and Secret for configuration, a Service, an nginx Ingress, and a Horizontal Pod Autoscaler that scales pods on CPU using metrics-server.

**CI/CD pipeline.** A Jenkins declarative pipeline runs test → build image → **quality gate** → deploy. The quality gate blocks deployment if the average groundedness score falls below a threshold — CI enforcing answer quality, not just passing tests.

---

## Screenshots

### Kubernetes autoscaling under load
The Horizontal Pod Autoscaler scales the deployment from 2 → 4 → 6 pods as CPU crosses its target under load, then scales back down as load subsides.

![HPA scaling from 2 to 6 pods under load](screenshots/autoscaling.png)

### Cost dashboard (Grafana)
Total simulated spend, queries by tier, and cache hit rate — the cost-optimization story, live.

![Grafana cost dashboard](screenshots/dashboard-cost.png)

### Quality dashboard (Grafana)
Groundedness scored per answer and tracked over time, color-coded so a drop toward hallucination is visible at a glance.

![Grafana quality dashboard](screenshots/dashboard-quality.png)

### CI/CD pipeline (Jenkins)
A multi-stage pipeline — test → build → quality gate → deploy — with a gate that blocks deployment on quality regression.

![Jenkins pipeline](screenshots/jenkins-pipeline.png)

### Frontend
A single-page interface: ask a question, see the answer with its tier, simulated cost, and groundedness — here correctly refusing an out-of-scope question (groundedness 0.0) instead of hallucinating.

![Frontend showing answer, tier, cost, and groundedness](screenshots/frontend.png)

---

## Tech stack

| Layer | Technology |
|---|---|
| API | FastAPI (Python 3.11) |
| Models | Ollama — `llama3.2` (small tier), `llama3.1:8b` (large tier), `nomic-embed-text` (embeddings) |
| Vector store | Qdrant |
| Cache | Redis |
| Containerization | Docker |
| Orchestration | Kubernetes, HPA, metrics-server, nginx Ingress |
| Metrics | Prometheus (custom metrics via `prometheus-client`) |
| Dashboards | Grafana |
| CI/CD | Jenkins (declarative pipeline with quality gate) |
| Frontend | Single-file HTML/JS with embedded Grafana panels |

---

## Repository layout

```
llm-rag-gateway/
├── app/
│   ├── main.py           # FastAPI app: /query, /query-baseline, /metrics, /health
│   ├── config.py         # settings: model names, URLs, cost table
│   ├── ingest.py         # load, chunk, embed documents into Qdrant
│   ├── rag.py            # orchestration: cache → route → retrieve → generate → score
│   ├── router.py         # query complexity → tier selection
│   ├── cache.py          # semantic cache (Redis + cosine similarity)
│   ├── grounding.py      # LLM-as-judge groundedness scoring
│   ├── costs.py          # simulated per-token cost accounting
│   └── metrics.py        # Prometheus metric definitions
├── k8s/                  # Deployment, Service, HPA, ConfigMap, Secret, Ingress
├── frontend/index.html   # chat UI + embedded Grafana dashboards
├── tests/                # pytest
├── scripts/quality_gate.py  # reads Prometheus, fails build if groundedness low
├── Dockerfile
├── docker-compose.yml    # Qdrant, Redis, Prometheus, Grafana
├── prometheus.yml
├── Jenkinsfile           # test → build → quality gate → deploy
├── load_test.py          # load generator (drives HPA autoscaling)
└── requirements.txt
```

---

## Running it locally

Prerequisites: Docker Desktop (with Kubernetes enabled), Ollama, Python 3.11.

**1. Pull the models**
```bash
ollama pull llama3.2
ollama pull llama3.1:8b
ollama pull nomic-embed-text
```

**2. Start the backing services**
```bash
docker compose up -d          # Qdrant, Redis, Prometheus, Grafana
```

**3. Set up Python and ingest documents**
```bash
python -m venv venv
venv\Scripts\activate          # Windows;  source venv/bin/activate on macOS/Linux
pip install -r requirements.txt
python -m app.ingest
```

**4. Run the API**
```bash
uvicorn app.main:app --reload --port 8000
```

**5. (Optional) Deploy to Kubernetes**
```bash
docker build -t rag-gateway:latest .
kubectl apply -f k8s/
kubectl get pods               # confirm pods are Running 1/1
```

**Access points**
- API docs: http://localhost:8000/docs
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin / admin)
- Jenkins: http://localhost:8081
- Frontend: open `frontend/index.html`

---

## A note on latency

The platform runs open models on CPU-only local hardware (a 16 GB laptop, no GPU). The large tier (`llama3.1:8b`) therefore takes tens of seconds per generation — which is precisely why the gateway routes aggressively to the cheaper tier and caches repeat questions. On GPU-backed infrastructure these latencies drop to sub-second; the architecture, routing logic, and observability are production-grade regardless of the hardware.

---

## What I'd add next

- Replace the heuristic router with a small learned classifier.
- Scale-to-zero for the large-tier model when idle.
- Prometheus alerting rules (groundedness drop, cost spike, p99 latency breach).
- A learned reranker on retrieval to raise groundedness scores.

---
