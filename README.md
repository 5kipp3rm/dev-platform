# Dev Platform — Autonomous Modular Development & Operations Platform

An enterprise-grade, modular local-development generator and mise-driven orchestration system for multi-service applications, containerized infrastructure (Docker Compose / k3d / Helm), declarative database schema management, and cross-platform multi-agent execution.

---

## 📋 Table of Contents
1. [Overview & Features](#overview--features)
2. [Directory Structure Trees (Generator & Generated Project)](#directory-structure-trees-generator--generated-project)
3. [Structure Selection Options & Customization](#structure-selection-options--customization)
4. [Installation & Step-by-Step Configuration](#installation--step-by-step-configuration)
5. [Adding a New Service or Technology Adapter](#adding-a-new-service-or-technology-adapter)
6. [Declarative Database Schema Management (Database Schema as Code)](#declarative-database-schema-management-database-schema-as-code)
7. [Daily Operations & CLI Runbook](#daily-operations--cli-runbook)
8. [Testing & Quality Assurance](#testing--quality-assurance)

---

## 1. Overview & Features

Dev Platform integrates state-of-the-art engineering patterns into a unified CLI and task runner:
- **Service Runtime Management**: Dependency-aware service startup/shutdown, health checks, readiness probes, and transaction/operation locking.
- **Dynamic Compose & Kubernetes Integration**: Multi-instance support for databases, backend/frontend apps, caches, messaging, and Helm release ownership.
- **Adapter SDK & Technology Catalog**: Extensible, versioned adapter architecture (`adapters/`) for Go, Node.js, Python, PostgreSQL, Redis, RabbitMQ, Kafka, Prometheus, and Grafana.
- **Cross-Platform Support**: Robust container runtime auto-discovery (Docker Engine, Docker Desktop, Colima, Podman) across Windows (WSL2), macOS, and Linux, plus path & shell normalization.
- **Mobile Development**: Automated Android SDK (`ANDROID_HOME`, `adb`) and iOS toolchain (`xcrun simctl`) detection and validation.
- **Backup, Recovery & Lifecycle Safety**: SHA-256 backup integrity verification, rotation policies, and stale operation lock cleanup.
- **Declarative Database Schema Management**: YAML-based database schemas, structure validation, schema diffing/drift detection, safety policy risk classification, versioned migration file generation, and live database introspection.

---

## 2. Directory Structure Trees (Generator & Generated Project)

### **A. Dev Platform Generator Repository Tree**
```text
dev-platform/
├── .github/                        # GitHub Actions CI/CD workflows & runner setup
├── .mise/                          # Task runner configuration & Python operational scripts
│   ├── config/                     # Tool version pins (tools.toml)
│   ├── scripts/                    # Core platform Python modules
│   │   ├── adapters/               # Adapter SDK & schema/contract validation (sdk.py)
│   │   ├── cluster/                # k3d cluster lifecycle (create, start, stop, destroy)
│   │   ├── database/               # Database management (backup, restore, migrate, seed, verify)
│   │   │   └── schema/             # Declarative DB Schema-as-Code (models, parser, validator, diff, safety, planner, introspection, execution, migration)
│   │   ├── docker/                 # Container runtime context, installation & verification
│   │   ├── frontend/               # Frontend build, deploy, verify
│   │   ├── integrations/           # Third-party integration scaffolding & verification
│   │   ├── lifecycle/              # Daemon ownership, operation runner, status, logs, repair
│   │   ├── mobile/                 # Mobile toolchain detection & verification (android/, ios/)
│   │   ├── networking/             # DNS, port allocation & routing configuration
│   │   ├── project/                # Scaffolding wizard, configuration validation, tool catalog
│   │   ├── quality/                # Formatting, linting, complexity, typechecking, code review
│   │   ├── security/               # Vulnerability scanning, SAST, secrets scan, SBOM, IAC scan
│   │   ├── services/               # Service registry, dependency planning, rendering, lifecycle
│   │   ├── system/                 # Runtime auto-discovery, shell & path normalization
│   │   └── testing/                # Test orchestration, coverage policies, health/integration checks
│   └── tasks/                      # TOML task fragments for mise orchestration
├── adapters/                       # Extensible Technology Catalog (TOML descriptors)
│   ├── backend/                    # go/, node/, python/
│   ├── cache/                      # redis/
│   ├── database/                   # postgres/
│   ├── messaging/                  # kafka/, rabbitmq/
│   └── observability/              # grafana/, prometheus/
├── infrastructure/                 # Infrastructure configuration & template generator
│   ├── compose/                    # Docker Compose templates & compose.json
│   ├── helm/                       # Helm chart values & component mapping
│   ├── k3d/                        # k3d cluster specifications (cluster.json)
│   └── kubernetes/                 # Raw Kubernetes resources (Deployments, StatefulSets, PVCs)
├── schemas/                        # JSON Schemas (tasks, handoffs, agent results, database specs)
├── tests/                          # Comprehensive Pytest unit & integration test suites
├── DEV-STORIES.md                  # Milestone user stories and agent task plan
├── DEVELOPMENT-PLATFORM-GUIDE.md   # Detailed developer & operator guide
└── README.md                       # This file
```

### **B. Generated Project Output Tree**
When a developer runs `python setup.py` or provisions via `config.json`, the output repository structure generated looks like this:
```text
my-generated-project/
├── .mise/                          # Copied mise orchestration tasks and scripts
├── .github/                        # Copied CI/CD workflow definitions
├── adapters/                       # Copied technology catalog adapters
├── infrastructure/                 # Rendered Docker Compose, k3d, Helm, and K8s manifests
├── tests/                          # Rendered service unit and integration tests
├── app/                            # Generated application source code
│   ├── backend/                    # Selected backend starter (Go / Node.js / Python FastAPI)
│   ├── frontend/                   # Selected frontend SPA (React / Vue / Vanilla Vite)
│   └── mobile/                     # Selected mobile app (Expo / React Native)
├── .local/                         # Runtime operational state (git-ignored: locks, ownership markers)
├── reports/                        # JUnit test results, coverage XML, and security scan reports
├── mise.toml                       # Project mise root configuration
├── project.json                    # Serialized project configuration and feature selections
├── services.json                   # Declarative service registry and dependency graph
├── testing.json                    # Test coverage and quality gate policies
├── pyproject.toml                  # Python linter, typechecker, and pytest configuration
└── README.md                       # Project-specific usage guide
```

---

## 3. Structure Selection Options & Customization

When generating a new project via `python setup.py` or JSON configuration, developers can choose from multiple architectural structure options:

- **Directory Structure Layout (`directory_structure`)**:
  - **`standard` (Default)**: Organizes services at the root level (`backend/`, `frontend/`, `mobile/`).
  - **`monorepo`**: Organizes services into workspace packages (`packages/backend/`, `packages/frontend/`, `packages/mobile/`).
  - **`domain-driven`**: Organizes services into vertical business slices (`domains/core/backend/`, `domains/core/frontend/`, `domains/core/mobile/`).
- **Backend Stack**: `none`, `python` (FastAPI), `node` (Express/TS), or `go` (Chi/Gin).
- **Frontend Stack**: `none`, `react`, `vue`, or `vanilla` (Vite SPA).
- **Mobile Stack**: `none`, `android`, `ios`, or `both` (Expo / React Native).
- **Database**: `none` or `postgres` (with full schema-as-code and migration generation).
- **Infrastructure Runtime**: `none`, `compose` (Docker Compose), or `k3d` (Kubernetes / Helm).
- **Integrations**: `redis` (caching) and `mail` (Mailpit SMTP testing).
- **Execution Environment**: Native host (`windows`, `macos`, `linux`) or `wsl` (WSL2 distributions).
- **Container Runtime Provider**: `docker-desktop`, `docker-engine`, `colima`, `docker-desktop-wsl`, or `podman`.

---

## 4. Installation & Step-by-Step Configuration

### Prerequisites
- Python 3.12+
- `mise` (task runner and tool manager)
- Container runtime (Docker Desktop, Docker Engine, Colima, or Podman)

### Step-by-Step Setup
1. **One-Line Install (Recommended)**:
   ```sh
   curl -fsSL https://raw.githubusercontent.com/5kipp3rm/dev-platform/main/install.sh | sh
   ```
2. **Manual Clone & Setup**:
   ```sh
   git clone https://github.com/5kipp3rm/dev-platform.git
   cd dev-platform
   mise trust
   mise install
   ```
2. **Interactive Setup Wizard**:
   ```sh
   python setup.py
   ```
   *Follow the wizard prompts to select your target execution environment, container runtime, stack technologies, and base port.*

3. **Non-Interactive Setup (JSON Configuration)**:
   For reproducible or automated provisioning, create a `config.json`:
   ```json
   {
     "name": "my-app",
     "execution": "wsl",
     "wsl_distribution": "Ubuntu",
     "container_runtime": "docker-desktop-wsl",
     "runtime": "compose",
     "backend": "go",
     "frontend": "react",
     "mobile": "android",
     "database": "postgres",
     "redis": true,
     "mail": true,
     "port": 18080
   }
   ```
   Then run:
   ```sh
   python setup.py --config config.json --output my-app
   cd my-app
   mise trust
   mise install
   mise run bootstrap
   mise run plan
   mise run create
   mise run verify
   ```

---

## 5. Adding a New Service or Technology Adapter

The platform uses a versioned service registry (`services.json`) and extensible TOML adapter definitions under `adapters/`.

### Adding a Service via CLI
You can dynamically add a new service instance (e.g., a secondary PostgreSQL database named `analytics`) without modifying core generators:
```sh
mise run service:add -- --type database --provider postgres --name analytics --port 15432
```
To remove a service definition:
```sh
mise run service:remove -- analytics
```

### Creating a New Technology Adapter
1. Create a new directory under the appropriate category, e.g., `adapters/database/my-db/adapter.toml`:
   ```toml
   [adapter]
   name = "my-db"
   type = "database"
   api_version = 1

   [container]
   image = "mydb:latest"
   port = 5433
   ```
2. Run validation and contract tests:
   ```sh
   python -m pytest tests/unit/adapters/
   ```

---

## 6. Declarative Database Schema Management (Database Schema as Code)

Milestone 9 brings robust declarative database schema management:
- **YAML Schema Definitions**: Define tables, columns, constraints, and indexes in `schemas/`.
- **Validation & Introspection**: Inspect live database cursors or validate table structures against schema specifications (`.mise/scripts/database/schema/`).
- **Diffing & Migration Generation**: Automatically generate versioned SQL DDL migration scripts and manifests (`database/migrations/`).
- **Safety Policies**: Risk classification (`SAFE` vs `DESTRUCTIVE`) blocks unsafe operations by default unless explicitly allowed.

---

## 7. Daily Operations & CLI Runbook

Manage your local platform stack using `mise run`:
- **Status & Health**:
  ```sh
  mise run service:status
  mise run doctor
  ```
- **Lifecycle Control**:
  ```sh
  mise run service:start
  mise run service:stop
  mise run service:verify
  mise run service:reconcile
  ```
- **Database Operations**:
  ```sh
  mise run database:backup
  mise run database:restore
  mise run database:migrate
  ```
- **Testing & Quality Gates**:
  ```sh
  mise run test:unit
  mise run quality:format
  mise run quality:lint
  mise run quality:typecheck
  ```

---

## 8. Testing & Quality Assurance

Run the complete test suite (297+ unit and contract tests) using pytest:
```sh
python -m pytest
```
Code quality and coverage standards:
- **Linting**: Checked via `ruff` (`ruff check .`)
- **Formatting**: Checked via `ruff format` (`ruff format --check .`)
- **Type Checking**: Checked via `mypy`
- **Coverage**: Maintained above the 85% requirement.
