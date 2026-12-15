# Dev Platform — Autonomous Modular Development & Operations Platform

An enterprise-grade, modular local-development generator and mise-driven orchestration system for multi-service applications, containerized infrastructure (Docker Compose / k3d / Helm), declarative database schema management, and cross-platform multi-agent execution.

---

## 📋 Table of Contents
1. [Overview & Features](#overview--features)
2. [Directory Structure & Customization Options](#directory-structure--customization-options)
3. [Installation & Step-by-Step Configuration](#installation--step-by-step-configuration)
4. [Adding a New Service or Technology Adapter](#adding-a-new-service-or-technology-adapter)
5. [Declarative Database Schema Management (Database Schema as Code)](#declarative-database-schema-management-database-schema-as-code)
6. [Daily Operations & CLI Runbook](#daily-operations--cli-runbook)
7. [Testing & Quality Assurance](#testing--quality-assurance)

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

## 2. Directory Structure & Customization Options

The repository follows a clean, modular architecture where capabilities are organized by domain rather than monolithic files:

```text
dev-platform/
├── .mise/                          # Task definitions and orchestration scripts
│   ├── config/                     # Tool version pins (tools.toml)
│   ├── scripts/                    # Python operational modules
│   │   ├── adapters/               # Adapter SDK & validation
│   │   ├── database/               # Backup, restore, migrations, and schema management
│   │   │   └── schema/             # Models, parser, validator, diff, safety, planner, introspection
│   │   ├── lifecycle/              # Operation runner, daemon ownership, status, health
│   │   ├── mobile/                 # Android & iOS SDK detection
│   │   ├── project/                # Scaffolding, setup, and tool catalog
│   │   ├── quality/                # Formatting, linting, typechecking, and review
│   │   ├── security/               # Vulnerability scanning, SAST, secrets check, SBOM
│   │   ├── services/               # Registry, planning, rendering, and lifecycle control
│   │   └── system/                 # Runtime discovery, shell normalization, execution checks
│   └── tasks/                      # TOML task fragments for mise
├── adapters/                       # Technology catalog adapter definitions
│   ├── backend/                    # Go, Node.js, Python adapter TOMLs
│   ├── cache/                      # Redis adapter TOML
│   ├── database/                   # PostgreSQL adapter TOML
│   ├── messaging/                  # RabbitMQ, Kafka adapter TOMLs
│   └── observability/              # Prometheus, Grafana adapter TOMLs
├── infrastructure/                 # Compose, k3d, Helm, and Kubernetes manifests
├── schemas/                        # JSON schemas (task, handoff, result, database v1 schema)
├── tests/                          # Comprehensive pytest unit and integration test suites
├── DEV-STORIES.md                  # Milestone user stories and agent task plan
├── DEVELOPMENT-PLATFORM-GUIDE.md   # Detailed technical guide
└── README.md                       # This file
```

### Customization Options
- **Multi-Instance & Multi-Database**: You can scale or add multiple database, cache, or message broker instances by defining distinct service names in `services.json` or project configurations.
- **Directory Layout**: Generated project structures can be customized via `setup.py` templates and configuration JSON files, allowing teams to tailor source code and infrastructure directories to their repository standards.

---

## 3. Installation & Step-by-Step Configuration

### Prerequisites
- Python 3.12+
- `mise` (task runner and tool manager)
- Container runtime (Docker Desktop, Docker Engine, Colima, or Podman)

### Step-by-Step Setup
1. **Clone and Trust Repository**:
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

## 4. Adding a New Service or Technology Adapter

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

## 5. Declarative Database Schema Management (Database Schema as Code)

Milestone 9 brings robust declarative database schema management:
- **YAML Schema Definitions**: Define tables, columns, constraints, and indexes in `schemas/`.
- **Validation & Introspection**: Inspect live database cursors or validate table structures against schema specifications (`.mise/scripts/database/schema/`).
- **Diffing & Migration Generation**: Automatically generate versioned SQL DDL migration scripts and manifests (`database/migrations/`).
- **Safety Policies**: Risk classification (`SAFE` vs `DESTRUCTIVE`) blocks unsafe operations by default unless explicitly allowed.

---

## 6. Daily Operations & CLI Runbook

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

## 7. Testing & Quality Assurance

Run the complete test suite (297+ unit and contract tests) using pytest:
```sh
python -m pytest
```
Code quality and coverage standards:
- **Linting**: Checked via `ruff` (`ruff check .`)
- **Formatting**: Checked via `ruff format` (`ruff format --check .`)
- **Type Checking**: Checked via `mypy`
- **Coverage**: Maintained above the 85% requirement.
