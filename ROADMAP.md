# Dev Platform — Project Roadmap (v1.0.0 Completed)

## Milestone 1 — Complete Service Runtime Management ✅ COMPLETED
- Dependency-aware service startup and shutdown.
- Runtime reconciliation, readiness checks, and operation locking.
- Service lifecycle CLI commands (`service:list`, `service:start`, `service:stop`, `service:status`, `service:logs`).

## Milestone 2 — Dynamic Compose Integration ✅ COMPLETED
- Multi-instance support for databases, backend/frontend apps, caches, and messaging.
- Dynamic Compose rendering and unique port/volume allocation.

## Milestone 3 — Helm and Kubernetes ✅ COMPLETED
- k3d cluster lifecycle management and explicit kubeconfig validation.
- Helm release ownership and resource manifests (Deployments, StatefulSets, PVCs).

## Milestone 4 — Adapter SDK ✅ COMPLETED
- Versioned and extensible adapter architecture (`adapters/`).
- Schema validation, runtime compatibility, and contract tests.

## Milestone 5 — Technology Catalog ✅ COMPLETED
- Incremental implementation of backend, frontend, database, caching, messaging, and observability adapters (Go, Node, Python, Postgres, Redis, RabbitMQ, Kafka, Prometheus, Grafana).

## Milestone 6 — Cross-Platform Support ✅ COMPLETED
- Native Windows, WSL2, macOS, and Linux compatibility.
- Container runtime auto-discovery (Docker Desktop, Docker Engine, Colima, Podman) and shell/path normalization.

## Milestone 7 — Mobile Development ✅ COMPLETED
- Android native, Expo, React Native, and iOS simulator toolchain detection (`mobile/sdk_detection.py`).

## Milestone 8 — Backup, Recovery, and Lifecycle Safety ✅ COMPLETED
- Atomic state writes, operation locking, SHA-256 backup integrity verification, and stale operation lock recovery.

## Milestone 9 — Declarative Database Schema Management (Database Schema as Code) ✅ COMPLETED
- Declarative YAML database schemas (`schemas/`, `migrations/`, `seeds/`).
- Schema validation, database introspection, diffing, and drift detection.
- Versioned migration generation, safety policy risk classification, and transactional migration execution (`database:migrate`).

## Milestone 10 — Project Structure Selection & Advanced Scaffolding ✅ COMPLETED
- Multiple directory layout options (`standard`, `monorepo`, `domain-driven`) fully integrated into setup generation and mise tasks.
