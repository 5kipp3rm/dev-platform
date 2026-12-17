# Dev Platform — Comprehensive Developer & Contributor Guide

**Version:** v1.0.0 | **Audience:** Developers, Contributors, and DevOps Engineers

---

## 📋 Table of Contents
1. [Introduction & Architecture](#introduction--architecture)
2. [Branching & Pull Request Workflow (How to Contribute)](#branching--pull-request-workflow-how-to-contribute)
3. [Project Scaffolding & Directory Structure Layouts](#project-scaffolding--directory-structure-layouts)
4. [Complete Command & Task Runbook (`mise run`)](#complete-command--task-runbook-mise-run)
5. [Declarative Database Schema Management](#declarative-database-schema-management)
6. [Testing & Quality Assurance](#testing--quality-assurance)

---

## 1. Introduction & Architecture

Dev Platform is an enterprise-grade meta-platform and project scaffolding engine powered by `mise`, Docker Compose, k3d/Helm, and Python. It provides:
- **Modular Adapter Architecture**: Versioned TOML technology adapters (`adapters/`) for backend runtimes, databases, caching, messaging, and observability.
- **Service Runtime Management**: Dependency-aware lifecycle coordination (`services.json`, `services/`).
- **Declarative Database Management**: YAML schema-as-code, automated diffing, safety policy risk classification, and transaction execution.
- **Cross-Platform & Mobile Readiness**: Automated container runtime discovery and mobile SDK detection.

---

## 2. Branching & Pull Request Workflow (How to Contribute)

To maintain stability, code quality, and compliance, **never commit or push directly to `main`**. Always follow this Git workflow:

### Step 1: Create a Feature/Fix Branch
Before starting any new feature or bug fix, create a dedicated branch from up-to-date `main`:
```sh
git checkout main
git pull origin main
git checkout -b feature/your-feature-name
# or for bug fixes:
git checkout -b fix/issue-description
```

### Step 2: Implement & Test
- Write clean, type-annotated Python code following PEP 8 and project coding standards.
- Enforce immutability and handle errors explicitly.
- Write unit tests under `tests/unit/` targeting 85%+ code coverage.

### Step 3: Run Local Quality Checks & Tests
Before committing, run local quality and test checks:
```sh
ruff format .
ruff check .
python -m pytest
```

### Step 4: Commit Using Conventional Commits
Commit changes using the Conventional Commits format (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`):
```sh
git add .
git commit -m "feat(module): describe your change concisely"
```

### Step 5: Push & Open a Pull Request
Push your branch to origin and create a Pull Request against `main`:
```sh
git push -u origin feature/your-feature-name
gh pr create --title "feat(module): description" --body "Detailed description of changes and test plan."
```
Once reviewed and approved, merge via GitHub or local PR merge.

---

## 3. Project Scaffolding & Directory Structure Layouts

When generating a new project using `python setup.py` (interactive wizard) or a JSON configuration file, developers can choose between three directory layout options via `"directory_structure"`:

1. **`standard` (Default)**:
   - Organizes services at the root level (`backend/`, `frontend/`, `mobile/`).
2. **`monorepo`**:
   - Organizes services into workspace packages (`packages/backend/`, `packages/frontend/`, `packages/mobile/`, `packages/shared/`).
3. **`domain-driven`**:
   - Organizes services into vertical business slices (`domains/core/backend/`, `domains/core/frontend/`, `domains/core/mobile/`).

---

## 4. Complete Command & Task Runbook (`mise run`)

All platform and generated project operations are driven by `mise run`:

### Service Lifecycle & Discovery
- `mise run service:list` — List all desired services in the registry.
- `mise run service:plan` — Print JSON dependency graph and execution preview.
- `mise run service:add -- --type <type> --provider <provider> --name <name> --port <port>` — Add a service instance.
- `mise run service:remove -- <name>` — Remove a service definition.
- `mise run service:start` — Start dependency-ordered services.
- `mise run service:stop` — Gracefully stop services.
- `mise run service:status` — Check live operational status.
- `mise run service:logs` — View container logs.
- `mise run service:verify` — Run health and readiness probes.
- `mise run service:reconcile` — Reconcile live state with desired config.

### Database Operations
- `mise run database:create` — Initialize database.
- `mise run database:backup` — Create SHA-256 verified database backup dump.
- `mise run database:restore` — Restore database from backup archive.
- `mise run database:migrate` — Apply versioned SQL migration files transactionally.
- `mise run database:seed` — Seed initial data.
- `mise run database:verify` — Verify database connectivity and query execution.

### Quality, Security & Testing
- `mise run quality:format` — Format code with `ruff format`.
- `mise run quality:lint` — Lint code with `ruff check`.
- `mise run quality:typecheck` — Typecheck code with `mypy`.
- `mise run security:sast` — Run static application security testing.
- `mise run security:dependencies` — Audit dependency vulnerabilities.
- `mise run security:secrets-scan` — Scan for hardcoded credentials.
- `mise run test:unit` — Run unit test suites.
- `mise run test:coverage` — Run tests with line/branch coverage enforcement.

---

## 5. Declarative Database Schema Management

Define database schemas as code under `schemas/`:
1. **Define Schema**: Write versioned YAML table specs.
2. **Validate & Plan**: Run schema validation and diffing (`database.schema.planner`).
3. **Generate Migration**: Generate versioned SQL migration files and manifests (`database/migrations/`).
4. **Execute**: Run `mise run database:migrate` to apply migrations transactionally.

---

## 6. Testing & Quality Assurance

- **Minimum Test Coverage**: 85%+ line and branch coverage required.
- **Framework**: `pytest` with `pytest-asyncio` and `pytest-mock`.
- **Command**: Run the full test suite with `python -m pytest`.
