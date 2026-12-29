# Hermes Nexus (Optional Gen-3 Local-First Control Plane)

**Hermes Nexus** is an optional, loopback-only (`127.0.0.1`) Gen-3 control plane that upgrades a Hermes Agent workstation with external Rust, Go, C++, ONNX, and OpenTelemetry infrastructure while keeping every existing skill, profile contract, and backup reversible.

> **Not required to use this repository:** the `skills/`, `startup-os/`, and `team/` layers work standalone without Nexus. Enable Nexus only if you want local hybrid vector search, neural reranking, durable DAG workflows, cross-process event streaming, full-corpus OLAP analytics, and distributed LLM tracing.

## Architecture Overview

| Pillar | External Technology | Role |
|---|---|---|
| **Runtime Isolation** | `uv` + isolated Python 3.12 venv + lockfile | Keeps ONNX/vector/OTel dependencies isolated from Hermes's runtime venv |
| **Adaptive Model Router** | OpenAI-compatible HTTP/SSE proxy (`127.0.0.1:4180/v1`) | Provider-agnostic `nexus.yaml` config, lexical + ONNX CPU intent routing (`BAAI/bge-small-en-v1.5`), concurrency admission control, single-probe circuit breakers, semantic cache, and optional cross-model verification |
| **Bi-Temporal Memory & Hybrid Search** | SQLite WAL + **Qdrant** (HNSW dense + BM25 sparse RRF) + **FastEmbed ONNX CPU** (`Xenova/ms-marco-MiniLM-L-6-v2`) | Non-destructive contradiction supersession, `as_of` / `tx_as_of` time-travel, 1-2 hop graph recall, cross-encoder reranking, and optional LightRAG federation |
| **Durable DAG Orchestrator** | SQLite checkpointed engine + **NATS JetStream** | Parallel topological waves, workspace locks, crash-resume checkpointing (0 duplicate steps), async HTTP 202 dispatch, SSE progress streaming, human approval gates, 6 executable blueprints, and Kanban bridge |
| **Observability & Analytics** | **OpenTelemetry** + **Arize Phoenix** (`127.0.0.1:6006`, 14-day native retention) + **DuckDB** OLAP | Real-duration sync/streaming LLM, retriever, and reranker waterfall traces; read-only vectorized SQL over live SQLite stores plus Parquet export |
| **Security & Guardrails** | **Gitleaks** + calibrated **Ruff** SAST + sliding-window ONNX prompt-injection firewall | 150+ secret rules, high-severity Bandit/error checks without pedantic false positives, and padded-injection blocking |
| **Document Ingestion** | **Microsoft MarkItDown** | Converts PDF, DOCX, PPTX, XLSX, HTML, CSV, JSON, and Markdown into memory facts with sensitive-path blocking and Gitleaks stripping |
| **Execution Safety** | Hardened Bubblewrap (`bwrap`) + optional **OpenSandbox** | Read-only root with empty tmpfs masking user home/credential trees, PID/IPC/UTS/net namespace isolation, plus ephemeral Docker container lifecycle |
| **Evaluations & Red-Teaming** | Deterministic CI ratchet + **Promptfoo** | Automated capability/regression checks plus declarative behavioral and prompt-injection evaluation |

## Provider-Agnostic Cloud Routing (`nexus.yaml`)

Nexus forwards cloud requests to any OpenAI-compatible provider using your own environment key:

```yaml
cloud_provider: YOUR_PROVIDER_ID
cloud_base_url: https://YOUR_PROVIDER_HOST/v1
cloud_api_key_env: YOUR_PROVIDER_KEY_ENV
cloud_send_reasoning_effort: true

primary_model: YOUR_MODEL_ID
fast_model: YOUR_MODEL_ID
fast_turbo_model: YOUR_MODEL_ID
fallback_cloud_model: YOUR_MODEL_ID
verifier_model: YOUR_VERIFIER_MODEL_ID
strong_verifier_model: YOUR_VERIFIER_MODEL_ID
secondary_verifier_model: YOUR_VERIFIER_MODEL_ID
offline_model: YOUR_LOCAL_OLLAMA_MODEL
```

- **Rotating the same provider key:** update the referenced environment variable in your profile env file (locate it with `hermes config env-path`).
- **Locking all cloud routes to one model:** point every cloud model slot at the same model ID; Nexus automatically deduplicates identical fallback targets and virtual model entries.
- **Switching OpenAI-compatible providers:** add the new API key to your env file, update `cloud_provider`, `cloud_base_url`, `cloud_api_key_env`, and model IDs in `nexus.yaml`, then restart the Nexus daemon. All local components (Qdrant, ONNX CPU models, NATS, Phoenix, DuckDB, MarkItDown, Gitleaks/Ruff, sandboxes, and Ollama) stay unchanged.

## Cross-Harness Sharing (Hermes + Companion IDE Agents)

Instead of duplicating daemons per coding agent, companion IDE harnesses connect to the **single** Nexus backend via its stdio MCP server (`hermes-nexus-mcp`, disabled by default in [`config.yaml.template`](config.yaml.template)):

- **Shared memory:** durable decisions recorded from an IDE agent become immediately searchable in Hermes (and vice versa) via Qdrant hybrid search and ONNX reranking.
- **Lightweight IDE hooks:** pair the MCP bridge with a post-edit sensor (syntax + Gitleaks + calibrated Ruff SAST) and a fail-open tool telemetry logger (`profile="ide"`) writing into the same `telemetry.db`.
- **Separate model planes:** keep IDE agents on their native frontier models while sharing local memory, workflows, sandboxes, security scans, and analytics.

## Hardware & Safety Guarantees

- **Loopback-only binding:** every service binds strictly to `127.0.0.1`.
- **Zero GPU VRAM required:** Qdrant, FastEmbed ONNX CPU (`CPUExecutionProvider`), NATS JetStream, Arize Phoenix, DuckDB, Gitleaks, Ruff, and MarkItDown run cleanly on CPU with bounded cgroup memory limits.
- **Graceful degradation:** stopping Phoenix, Qdrant, or NATS leaves Hermes and the core SQLite control plane operational with automatic fallback.
- **Reversible changes:** always capture SHA-256 pre-flight config/DB snapshots with an executable `rollback.sh` before modifying live profiles or services.
