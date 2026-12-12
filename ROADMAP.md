# Dev Platform — Project Roadmap

## Milestone 1 — Complete Service Runtime Management
- Dependency-aware service startup and shutdown.
- Runtime reconciliation, readiness checks, and operation locking.
- Service lifecycle CLI commands (`service:list`, `service:start`, `service:stop`, `service:status`, `service:logs`).

## Milestone 2 — Dynamic Compose Integration
- Multi-instance support for databases, backend/frontend apps, caches, and messaging.
- Dynamic Compose rendering and unique port/volume allocation.

## Milestone 3 — Helm and Kubernetes
- k3d cluster lifecycle management and explicit kubeconfig validation.
- Helm release ownership and resource manifests (Deployments, StatefulSets, PVCs).

## Milestone 4 — Adapter SDK
- Versioned and extensible adapter architecture (`adapters/`).
- Schema validation, runtime compatibility, and contract tests.

## Milestone 5 — Technology Catalog
- Incremental implementation of backend, frontend, database, caching, messaging, and observability adapters.

## Milestone 6 — Cross-Platform Support
- Native Windows, WSL2, macOS, and Linux compatibility.
- Container runtime discovery (Docker Desktop, Docker Engine, Colima).

## Milestone 7 — Mobile Development
- Android native, Expo, React Native, Flutter, and iOS simulator support.

## Milestone 8 — Backup, Recovery, and Lifecycle Safety
- Atomic state writes, operation locking, verified backups, and robust database restore.
