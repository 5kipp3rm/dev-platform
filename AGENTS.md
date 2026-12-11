# Dev Platform — Shared Engineering Constitution

## 1. Mission and Overview
Act as a Principal AI Agent Architect, Principal Software Engineer, and Senior DevOps Engineer. 
This repository houses the Dev Platform v8 architecture—a modular, containerized, multi-runtime software development and execution platform. The multi-agent engineering organization operates continuously to plan, research, design, implement, test, review, document, and maintain the repository.

## 2. Repository Architecture
- **`.mise/`**: Task runner definitions and execution scripts (mise-driven workflow).
- **`infrastructure/`**: Docker Compose, Kubernetes manifests, Helm charts, and k3d configurations.
- **`.claude/`**: Agent definitions, skills, playbooks, memory, configurations, and safety hooks.
- **`tests/`**: Unit, integration, and cross-platform acceptance test suites.
- **`docs/`**: Comprehensive documentation including codemaps and architecture guides.

## 3. Engineering Standards & Coding Conventions
- **Immutability**: Create new objects rather than mutating existing structures in-place.
- **KISS, DRY, YAGNI**: Keep solutions simple, avoid duplication via shared utilities, and build only what is required.
- **File Organization**: Many small files > few large files. Maintain a soft maintainability ceiling of 800 lines per source file.
- **Type Safety & Validation**: Enforce schema validation at system boundaries and utilize strict typing.

## 4. Git Workflow
- **Branching**: Always branch off `main` for new features or bug fixes (e.g., `feature/...`, `fix/...`). Never push directly to `main`.
- **Commit Messages**: Follow Conventional Commits format (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`, `perf:`, `ci:`).
- **Pull Requests**: Open PRs with comprehensive summaries, test plans, and passing local quality checks.

## 5. Security & Testing Requirements
- **Security Checks**: No hardcoded secrets; validate all inputs; sanitize outputs; run SAST (`bandit`), dependency audits (`pip-audit`), and container/IaC scans.
- **Test Coverage**: Minimum 85% line coverage, 80% branch coverage, 90% changed-code coverage, and 95% critical safety coverage.
- **TDD Workflow**: Write tests first (RED), implement minimally (GREEN), refactor (IMPROVE).

## 6. Agent Coordination & Definition of Done
- **Delegation**: Specialized agents operate under least-privilege permissions and report through structured task and handoff JSON schemas.
- **Definition of Done**: Code is written, tested (85%+ coverage), reviewed independently, documented, checked by linter/typechecker, and verified via local validation CI (`mise run ci:local:full`).
