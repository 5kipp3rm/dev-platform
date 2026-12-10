# Local Development Platform

**Master design and implementation contract — target v6**  
Baseline: v5 package. This document specifies the intended complete platform; it is not a claim that every feature is implemented or tested.

## 1. Purpose

Create reproducible, fully local development environments for backend, frontend, full-stack, mobile and microservice applications, without committing, pushing or deploying to remote systems for every change. Support Windows, WSL2, macOS (Intel and Apple Silicon) and Linux. A single interactive entry point selects compatible technologies, installs prerequisites, generates source and infrastructure, provisions services, verifies connectivity and enables rapid code updates. Existing repositories must also be supported through an explicit adoption mode that never overwrites source without approval.

### Principles

- Mise is the orchestration layer; every public and internal task has its own TOML file under `.mise/tasks/`.
- Implementation scripts live under `.mise/scripts/`, grouped by responsibility. No `extra.py`, `lifecycle.py` or equivalent catch-all dispatcher. Shared modules contain only reusable primitives.
- Root `setup.py` is a thin bootstrap, not the wizard or lifecycle engine. Root `mise.toml` imports tasks and declares tools.
- Generate only selected components; reject incompatible combinations before changing the machine.
- Local-first, isolated environments; no production credentials, remote Docker or Kubernetes contexts, global prune or implicit destructive operations.
- Idempotent operations, explicit failure handling, reproducible versions, observable state, and verified backups before destructive recreation.

## 2. Quick start (target behavior)

```powershell
# Windows, from PowerShell with Python installed
py -3 setup.py
```
```bash
# macOS, Linux or WSL2
python3 setup.py
```

Bootstrap detects OS and architecture, checks Python, installs mise through an approved platform-specific method if absent, verifies its version, explains trust and asks for consent before trusting the local configuration, then launches `mise run setup`. If Python is absent, the README must provide platform-specific installation instructions; a Python script cannot install its own interpreter before it runs. Installation requiring administrator access, reboot, licenses or GUI interaction must stop with actionable instructions and support resumption.

```bash
cd my-project
mise trust
mise install
mise run plan
mise run bootstrap
mise run create
mise run verify
mise run dev
```

These commands describe the target. v5 currently starts with `mise run setup` after manually installing mise; root bootstrap is missing.

## 3. Selection engine

Wizard order: detect host → choose execution environment → choose project type → choose technologies → choose compatible container runtime and infrastructure → choose integrations, testing and observability → choose ports/resources → review plan → confirm → generate → optionally provision. Runtime choices can be previewed immediately after host selection but must be revalidated after project selection (mobile-only may need no containers).

| Host | Execution | Container provider |
|---|---|---|
| Windows | Native Windows | Docker Desktop |
| Windows | WSL2 distribution | Docker Desktop WSL integration or native Docker Engine |
| macOS | Native Intel/ARM | Docker Desktop or Colima |
| Linux | Native | Docker Engine |
| Any supported host | Native application processes | None, if no container dependencies selected |

Detect actual execution context, CPU architecture, memory, disk, virtualization, installed runtimes, Docker context, WSL version/distribution and Xcode availability. Windows-to-WSL handoff requires explicit distribution selection and confirmation; preserve arguments and project path, prefer WSL filesystem for Linux builds. Do not install two competing Docker daemons or silently switch contexts. On macOS use architecture-compatible images. For mobile-only projects allow infrastructure `none`; for native application processes with containerized dependencies select Compose for dependencies only.

| Project type | Follow-up choices |
|---|---|
| Backend | Language/framework, API, DB/cache, integrations |
| Frontend | Framework, package manager, API endpoint/mock, testing |
| Full-stack | Backend and frontend choices, shared networking |
| Mobile | Framework, Android/iOS/both, existing API or mock |
| Backend + mobile | Backend and mobile choices |
| Full-stack + mobile | All three components |
| Microservices | Multiple named services, dependencies, ports and protocols |

### Technology catalog (target; adapters must be implemented and tested individually)

| Area | Options |
|---|---|
| Backend | Go (Gin/Fiber), Python (FastAPI/Flask/Django), Node (Express/NestJS), Java (Spring Boot), C# (ASP.NET), Rust (Axum), PHP (Laravel), Ruby (Rails) |
| Frontend | React/Vite, Vue/Vite, Angular, Svelte, Next.js, Nuxt, vanilla JS |
| Mobile | Expo/React Native, bare React Native, Flutter, Capacitor, Kotlin, Swift, MAUI |
| API | REST, GraphQL, gRPC |
| Database | PostgreSQL, MySQL, MariaDB, MongoDB, SQLite, MSSQL, none |
| Cache | Redis, Valkey, Memcached, none |
| Messaging | Kafka, RabbitMQ, NATS |
| Storage | Local S3-compatible service |
| Authentication | Local JWT, Keycloak, OAuth2/OIDC |
| Infrastructure | Native, Compose, k3d; optional Kind/Minikube adapters |
| Deployment | Helm (preferred Kubernetes), Kustomize or raw manifests |
| Hot updates | Tilt, Compose Watch, Skaffold, native watchers |
| Integrations | Mailpit, WireMock, MockServer, LocalStack, SMS/WhatsApp/push/banking/AI mocks |
| Observability | Prometheus, Grafana, Loki, Jaeger, OpenTelemetry |
| Testing | pytest, Jest, Vitest, Playwright, Cypress, Appium, Maestro; framework-native tests |
| IaC/CI | Optional Terraform/OpenTofu, Git initialization, GitHub Actions/GitLab CI |

Compatibility rules: native iOS build/simulation only on macOS with Xcode; Windows can generate iOS source but must mark iOS execution unavailable or explicitly select remote Mac (not fully local). Android emulator runs on Windows/macOS/Linux host, not inside ordinary WSL containers. Swift native targets iOS; Kotlin Android target uses Android SDK; MAUI requires supported host workloads. SQLite uses file persistence rather than a DB server. Do not provision DB for frontend-only unless explicitly requested as a dependency. Validate image architecture, port conflicts, resource budgets and framework-specific tools. Unimplemented adapters must be visibly unavailable, not offered as working options.

## 4. Configuration contract

Target versioned `project.json` (illustrative, not the exact v5 schema):

```json
{
  "schema_version": 1,
  "name": "my-project",
  "environment": "dev",
  "host": "windows",
  "execution": "wsl",
  "wsl_distribution": "Ubuntu",
  "container_runtime": "docker-desktop-wsl",
  "runtime": "k3d",
  "backend": {"language": "go", "framework": "gin", "api": "rest"},
  "frontend": {"framework": "react", "bundler": "vite"},
  "mobile": {"framework": "expo", "targets": ["android", "ios"], "ios_execution": "unavailable"},
  "database": {"type": "postgres", "persistent": true},
  "cache": "redis",
  "integrations": ["mailpit", "wiremock"],
  "observability": false,
  "ports": {"api": 18080, "web": 15173, "registry": 15001, "tilt": 10350, "metro": 8081, "appium": 4723},
  "network": {"bind": "127.0.0.1", "lan_access": false},
  "resources": {"profile": "standard"}
}
```

Validate with JSON Schema and semantic compatibility rules. Support interactive, noninteractive `--config`, dry-run, import/export and explicit schema migration. Export excludes secrets and machine-specific state. Store tool pins in mise and lock files, credentials in ignored local secret files with restrictive permissions, environment ownership and resource IDs in `.local/<environment>/state.json`. Profiles: lite (Compose), standard (k3d), full (observability/integrations), mobile. For 32 GB RAM prefer standard and one emulator initially; calculate resource requirements rather than blindly starting everything.

## 5. Repository architecture

```text
 dev-platform/
 ├── setup.py                         # thin bootstrap
 ├── mise.toml                        # tools + imports only
 ├── README.md
 ├── project.json                     # generated configuration
 ├── schemas/project.schema.json
 ├── catalog/                        # versioned adapter metadata
 ├── .mise/
 │   ├── tasks/                      # one TOML per task (see inventory below)
 │   └── scripts/                    # one implementation per operation
 │       ├── common/                 # config, process, logging, locks, ownership
 │       ├── project/                # wizard, validation, scaffold, import/export
 │       ├── system/                 # platform-specific installers
 │       ├── docker/                 # runtime adapters
 │       ├── cluster/                # k3d/Compose lifecycle
 │       ├── backend/
 │       ├── frontend/
 │       ├── database/
 │       ├── mobile/android/
 │       ├── mobile/ios/
 │       ├── networking/
 │       ├── integrations/
 │       ├── security/
 │       └── lifecycle/              # operation-specific helpers only
 ├── templates/{backend,frontend,mobile,ci}/
 ├── infrastructure/
 │   ├── k3d/cluster.yaml
 │   ├── compose/compose.yaml
 │   ├── helm/
 │   │   ├── values.generated.yaml
 │   │   └── local/
 │   │       ├── Chart.yaml
 │   │       ├── values.yaml
 │   │       ├── values.schema.json
 │   │       └── templates/
 │   │           ├── _helpers.tpl
 │   │           ├── backend/{deployment,service,configmap}.yaml
 │   │           ├── frontend/{deployment,service}.yaml
 │   │           ├── database/{statefulset,service,pvc}.yaml
 │   │           ├── cache/{deployment,service}.yaml
 │   │           ├── integrations/{deployment,service}.yaml
 │   │           ├── ingress.yaml
 │   │           ├── secret.yaml
 │   │           └── migration-job.yaml
 │   └── k8s/templates/              # optional raw manifest adapter
 ├── backend/                        # generated or adopted source
 ├── frontend/
 ├── mobile/
 ├── Tiltfile
 ├── tests/{unit,integration,e2e,windows,macos,wsl,linux}/
 ├── docs/{architecture,installation,troubleshooting,security}.md
 └── .local/                         # ignored state, reports, kubeconfig, secrets
```

Generated projects inherit the task definitions and scripts. Root mise configuration:

```toml
[tools]
python = "3.12"
# Additional pinned tools generated from selected adapters.
[task_config]
includes = [".mise/tasks/**/*.toml"]
```

Use a supported mise version and test recursive TOML discovery on all platforms. Imported task fragments use direct task names. Example `.mise/tasks/backend/deploy.toml`:

```toml
["backend:deploy"]
description = "Deploy selected backend"
run = "python .mise/scripts/backend/deploy.py"
```

Use project-root-relative paths with an explicit working directory if required by mise version. Python scripts use argument arrays rather than shell interpolation; resolve Windows `.cmd` executables correctly. Native mise dependencies are appropriate for independent checks; ordered `run` arrays for dependent operations. Do not use parallel dependencies for backup/destroy/restore or migrations/deploy. Validate all task references, detect cycles, and ensure every script exists. No placeholder task may report success.

## 6. Public task contract

| Task | Required behavior |
|---|---|
| `setup` | Interactive wizard, validate, generate, optionally provision |
| `bootstrap` | Install selected prerequisites and verify runtime |
| `plan` | Read-only desired/current diff, ports, resources and destructive impact |
| `create` | Provision selected resources in order; verify readiness |
| `recreate` | Lock, backup, validate backup, rebuild, restore, verify; retain recovery data |
| `destroy` | Remove only owned runtime resources; retain data/backups by default |
| `purge` | Explicit confirmation and environment identity; remove owned data |
| `start` | Resume existing resources and verify |
| `stop` | Stop owned resources without deleting data |
| `restart` | Ordered stop/start/verify |
| `status` | Show state, resources, versions, endpoints and failures |
| `doctor` | Read-only diagnostics with actionable remediation |
| `repair` | Plan and reconcile supported failures without deleting data |
| `verify` | Host, cluster, service, integration and mobile checks |
| `dev` | Start selected watchers and coordinate shutdown |
| `debug` | Attach supported debugger with local-only ports |
| `logs` | Filter service logs and follow; redact secrets |
| `test` | Run selected unit, integration and E2E suites |
| `backup` | Consistent database/file backups, checksums and manifest |
| `restore` | Validate backup, confirm target, restore and verify |
| `snapshot` | Capture config, versions, deployment and data backup references |
| `upgrade` | Plan explicit dependency updates; validate and record previous versions |
| `rollback` | Restore supported previous deployment/config; data restore separately confirmed |
| `android` | Provision/start selected AVD and run mobile app |
| `ios` | Provision/start selected simulator on macOS and run app |
| `export` | Export portable config without secrets |
| `import` | Validate config and generate/reconcile explicitly selected environment |

Each public task is `.mise/tasks/lifecycle/<task>.toml`. Pure orchestration needs no Python counterpart.

## 7. Internal task inventory

Every operation below has `.mise/tasks/<group>/<operation>.toml` and, when implementation is needed, `.mise/scripts/<group>/<operation>.py`. Slash-separated groups map to colon-separated task names.

| Group | Operations |
|---|---|
| `system` | detect, install, validate, permissions |
| `docker` | install, start, verify, context |
| `cluster` | create, destroy, start, stop, verify |
| `backend` | generate, build, deploy, verify, dev |
| `frontend` | generate, build, deploy, verify, dev |
| `database` | create, migrate, seed, backup, restore, verify |
| `mobile/android` | install, create, start, stop, verify |
| `mobile/ios` | install, create, start, stop, verify |
| `networking` | configure, ports, dns, verify |
| `security` | secrets, certificates, verify |
| `integrations` | create, verify |
| `project` | validate, scaffold |
| `state` | lock, inspect, reconcile |
| `observability` | create, verify |
| `testing` | unit, integration, e2e |

### Create orchestration

`.mise/tasks/lifecycle/create.toml` target example (all referenced tasks must exist):

```toml
["create"]
description = "Create complete development environment"
run = [
  "mise run system:detect",
  "mise run plan",
  "mise run doctor",
  "mise run docker:start",
  "mise run docker:verify",
  "mise run networking:ports",
  "mise run security:secrets",
  "mise run cluster:create",
  "mise run networking:configure",
  "mise run security:certificates",
  "mise run database:create",
  "mise run database:migrate",
  "mise run database:seed",
  "mise run integrations:create",
  "mise run backend:build",
  "mise run backend:deploy",
  "mise run frontend:build",
  "mise run frontend:deploy",
  "mise run observability:create",
  "mise run mobile:android:create",
  "mise run mobile:ios:create",
  "mise run verify"
]
```

This illustrates sequencing, not a complete lock implementation. Each task reads config and returns an explicit `SKIPPED` only when its component is not selected. `doctor` before startup checks static prerequisites; daemon checks follow startup. A per-environment lock must span the whole mutating sequence, including nested mise processes, using a scoped operation token and reliable cleanup on failure. Implement a small operation-specific guard if native mise cannot hold the lock across task calls; do not create a universal lifecycle dispatcher. Bootstrap installs mobile SDKs before emulator creation. Create must not reseed or overwrite existing data on rerun. Verify runs after restoration during recreate; initial readiness checks before restore are separate from final acceptance.

## 8. Infrastructure implementation

### Workstation preparation

Use Winget on Windows, Homebrew on macOS, distro-aware apt/dnf or documented official installation methods on Linux/WSL. Use mise for pinned language runtimes, k3d, kubectl, Helm, Tilt and other supported tools. Detect existing installations; do not replace them without approval. Docker Desktop host installation, WSL integration, systemd availability, virtualization, Xcode licenses and simulator downloads may require manual actions. Resume after these steps. Check Linux containers and local daemon identity; reject SSH/TCP remote endpoints and unexpected contexts. Colima must use a project-approved local profile/context, never switch globally without consent.

### k3d and Helm

Generate cluster name from project/environment, explicit kubeconfig outside default context, loopback ingress mappings, resource limits, local registry with collision checks, and labeled resources. Import or push locally built images to the selected cluster. Use Helm releases with stable names, component-specific values, readiness/liveness probes, service DNS, PVCs, migration Jobs, and explicit namespaces. Helm lint/template validation precedes install; use `--wait` and bounded timeouts. Separate application and dependency releases to avoid ownership conflicts. No real secrets in tracked values. Preserve data outside cluster lifecycle or require verified backup before deletion. Tilt must update the same deployment ownership model, not independently claim Helm-managed objects; use Helm-aware deployment or a single owner and test reconciliation.

### Compose

Generate only selected services, unique project name, named volumes, health checks, dependency readiness, internal service network, loopback published ports, and `develop.watch` rules. Use `docker compose -p <owned-project> -f <generated-file>` explicitly. `down` must not use `-v` except confirmed purge. Verify Compose Watch version support; use rebuild fallback where required.

### Native mode

Run selected language watchers and local processes with tracked process IDs, logs and ports. Container dependencies may use Compose separately. Never kill unrelated processes by name. Stop only owned processes.

## 9. Networking and mobile

| Path | Default approach |
|---|---|
| Host → API | `http://127.0.0.1:18080` (configurable) |
| Frontend → API | Vite proxy or explicit API URL and CORS policy |
| Pod/container → DB/cache | Service DNS and internal port |
| Android emulator → host | `10.0.2.2` or `adb reverse tcp:18080 tcp:18080` |
| iOS simulator → macOS host | Host loopback where supported |
| WSL → Windows emulator | Explicit Windows host bridge/ADB interoperability; verify from device |
| Physical device → host | Opt-in LAN binding, firewall approval and authenticated API |

Reserve ports before provisioning; distinguish host and container ports. Avoid exposing DB, cache, debug and admin interfaces publicly. Generate local TLS with approved local CA (e.g. mkcert), user consent for trust installation, and device-specific trust configuration; never disable TLS validation globally. DNS changes require explicit consent and reversal instructions.

Android: install JDK, SDK command-line tools, platform-tools, emulator and compatible system image; accept licenses interactively; check acceleration (WHPX/Hypervisor Framework/KVM as applicable); create named AVD with avdmanager; start host emulator, wait for `adb` and `sys.boot_completed`, select exact serial, configure API URL and run app. WSL uses Windows host emulator and validated ADB bridge. iOS: require Xcode on macOS, verify developer directory and license, install selected simulator runtime, create named device with `xcrun simctl`, boot and wait, build/install app. On Windows report native iOS unsupported; optional remote Mac is a separate explicitly nonlocal workflow. Never delete user-owned AVDs or simulators.

Mobile verification must execute a request from inside the running app/device and assert expected response, not merely check ADB or host HTTP. Include automated smoke test for backend reachability, authentication if configured and frontend/mobile hot update. Expo Go limitations for native modules require development builds; native dependency changes require rebuild.

## 10. Hot updates and debugging

| Stack | Development mechanism |
|---|---|
| Go | Air or equivalent watcher; Tilt live sync/rebuild |
| Python | Framework reload (e.g. Uvicorn) |
| Node | Framework watcher / nodemon |
| JVM/.NET/Rust/PHP/Ruby | Framework-specific tested adapter |
| Web | Vite HMR or selected framework dev server |
| Expo/React Native | Metro/Fast Refresh |
| Flutter | Flutter hot reload |
| Native mobile | IDE/build-system incremental deployment |

Use Tilt for k3d and Compose Watch for Compose. Synchronize only required files; dependency/manifest changes trigger rebuild, not unsafe live replacement. Keep database volumes intact. Provide debugger adapters (Delve, debugpy, Node inspector, platform IDEs) with loopback-only ports and documented attach instructions. Track watcher processes; stop them before destructive lifecycle operations. Verify a source change becomes observable without Git push.

## 11. Data safety and lifecycle

State machine: absent → planned → provisioning → ready → stopped; failures become degraded/failed with recorded completed steps. Reconcile actual resources against state. Use atomic state writes, operation IDs, per-environment locks, ownership labels and scoped kubeconfig. Refuse ambiguous ownership or remote targets. Repeated create/start/stop should be idempotent. A failed step stops dependent steps and records recovery instructions; do not silently delete partial resources.

Backup adapters: PostgreSQL `pg_dump`/`pg_restore`, MySQL/MariaDB native dump/restore, MongoDB native tools, SQLite consistent backup API, MSSQL supported backup mechanism; include object storage or other selected persistent stores when supported. Store outside cluster, version by timestamp/operation ID, checksum, manifest of engine/version/schema, restrict permissions, and test restoration in disposable target. No overwrite of latest-only backup. Recreate: lock → stop writers/watchers → consistent backup → validate and test restore as appropriate → confirm destructive impact → destroy owned runtime → provision dependencies → restore → migrations if needed → deploy apps → verify → unlock. If backup fails, do not destroy. If restore fails, preserve backup and mark failed. `destroy` retains persistent data by default; if provider cannot retain data, refuse until a safe strategy is selected. `purge` requires explicit environment confirmation. Rollback deployment and rollback data are separate actions; never imply DB restore rolls back code.

## 12. Verification and testing

Every check has PASS/FAIL/SKIPPED, reason, duration, component, endpoint (redacted), and remediation. Write `.local/<env>/verification.json`; exit nonzero for any required failure. Bound retries/timeouts. Verify host tools/runtime, ownership, cluster nodes, pods, PVCs, service DNS, DB query, migrations, cache round-trip, API readiness and functional request, frontend route/API, workers, selected mocks, TLS, mobile in-device request, hot reload and test runner results. Use disposable databases for tests, never production or developer data without explicit consent.

Acceptance matrix (all applicable combinations must run on actual target hosts):

| ID | Test |
|---|---|
| A01–A05 | Clean bootstrap; existing tools; denied privilege; reboot/resume; unsupported OS |
| A06–A10 | Windows Desktop; WSL Desktop; WSL Engine; macOS Desktop/Colima; Linux Engine |
| A11–A15 | Backend-only; frontend-only; full-stack; mobile-only; combined/microservices |
| A16–A20 | Compose; k3d/Helm; native; invalid selection; port collision |
| A21–A25 | Create twice; stop/start; recreate with data; backup failure blocks delete; restore verification |
| A26–A30 | Destroy retains data; purge confirmation; remote context refusal; concurrent lock; failed deployment repair |
| A31–A35 | Android provisioning; iOS provisioning on Mac; iOS Windows rejection; device API test; hot reload |
| A36–A40 | TLS; integration mocks; secret redaction; config export/import; upgrade/rollback |

CI: unit tests for selection/schema, task discovery, reference resolution, platform adapters using mocks, generation and Helm lint/template; integration tests on disposable Docker/k3d; real Windows, macOS, WSL2 and Linux acceptance runners. Record tool versions, logs and evidence. A mocked test does not establish real runtime compatibility. Require per-adapter tests before enabling catalog options.

## 13. Current v5 versus target

| Area | v5 baseline / gap |
|---|---|
| Root bootstrap | Missing; wizard is `.mise/scripts/project/setup.py` |
| Modular TOML/scripts | Present; native mise execution not validated |
| Platform selection | Present; WSL handoff and native Engine installation guided/manual |
| Catalog | Go/Python/Node, React/Vue/vanilla, Expo, PostgreSQL/Redis/Mailpit only |
| Infrastructure | Compose/k3d generation and generic Helm resource renderer; granular templates target only |
| Hot reload | Tilt/Compose configuration; Helm ownership conflict risk |
| Mobile | SDK/AVD creation not automated; device listing is not provisioning; no device connectivity test |
| TLS/debug | TLS missing; debug watcher is not debugger attachment |
| Data | PostgreSQL backup/restore limited; restore replaces objects; no robust safe recreate guarantee |
| State | Basic ownership marker; no full lifecycle lock or multi-environment safety |
| Testing | Prior syntax/generation/compatibility checks reported; actual runtime acceptance not established |

Do not use v5 with valuable data. This README supersedes earlier architectural proposals as the target contract, but does not change v5 code.

## 14. Delivery gates

1. Restore root bootstrap and platform adapters; verify mise imports and all task/script references.
2. Implement schema/catalog, conditional generation and actual granular Helm/Compose templates.
3. Implement ownership, locks, idempotency, data-safe lifecycle and recovery.
4. Implement host emulator provisioning, device networking, hot reload and debugger adapters.
5. Implement integration mocks, TLS, observability and full verification.
6. Expand catalog only with working adapters; execute acceptance matrix on actual platforms.
7. Publish versioned package, changelog, exact supported combinations, evidence and known limitations.

Definition of done: clean workstation to working selected application, local connectivity and hot update proven, safe backup/recreate/destroy proven, all advertised tasks physically present and functional, unsupported selections explicitly rejected, and platform-specific test evidence recorded. No deferred feature may be described as implemented.

## Appendix A — Actual v5 archive inventory

The following is extracted from the supplied v5 ZIP, not the proposed target tree. It is included to make omissions auditable.

```text
dev-platform-v5/.mise/scripts/backend/build.py
dev-platform-v5/.mise/scripts/backend/deploy.py
dev-platform-v5/.mise/scripts/backend/generate.py
dev-platform-v5/.mise/scripts/backend/verify.py
dev-platform-v5/.mise/scripts/cluster/create.py
dev-platform-v5/.mise/scripts/cluster/destroy.py
dev-platform-v5/.mise/scripts/cluster/start.py
dev-platform-v5/.mise/scripts/cluster/stop.py
dev-platform-v5/.mise/scripts/cluster/verify.py
dev-platform-v5/.mise/scripts/common.py
dev-platform-v5/.mise/scripts/database/backup.py
dev-platform-v5/.mise/scripts/database/create.py
dev-platform-v5/.mise/scripts/database/migrate.py
dev-platform-v5/.mise/scripts/database/restore.py
dev-platform-v5/.mise/scripts/database/seed.py
dev-platform-v5/.mise/scripts/database/verify.py
dev-platform-v5/.mise/scripts/docker/context.py
dev-platform-v5/.mise/scripts/docker/install.py
dev-platform-v5/.mise/scripts/docker/start.py
dev-platform-v5/.mise/scripts/docker/verify.py
dev-platform-v5/.mise/scripts/frontend/build.py
dev-platform-v5/.mise/scripts/frontend/deploy.py
dev-platform-v5/.mise/scripts/frontend/generate.py
dev-platform-v5/.mise/scripts/frontend/verify.py
dev-platform-v5/.mise/scripts/integrations/create.py
dev-platform-v5/.mise/scripts/integrations/verify.py
dev-platform-v5/.mise/scripts/lifecycle/dev.py
dev-platform-v5/.mise/scripts/lifecycle/export.py
dev-platform-v5/.mise/scripts/lifecycle/logs.py
dev-platform-v5/.mise/scripts/lifecycle/plan.py
dev-platform-v5/.mise/scripts/lifecycle/purge.py
dev-platform-v5/.mise/scripts/lifecycle/snapshot.py
dev-platform-v5/.mise/scripts/lifecycle/status.py
dev-platform-v5/.mise/scripts/lifecycle/upgrade.py
dev-platform-v5/.mise/scripts/mobile/android/create.py
dev-platform-v5/.mise/scripts/mobile/android/install.py
dev-platform-v5/.mise/scripts/mobile/android/start.py
dev-platform-v5/.mise/scripts/mobile/android/stop.py
dev-platform-v5/.mise/scripts/mobile/android/verify.py
dev-platform-v5/.mise/scripts/mobile/ios/create.py
dev-platform-v5/.mise/scripts/mobile/ios/install.py
dev-platform-v5/.mise/scripts/mobile/ios/start.py
dev-platform-v5/.mise/scripts/mobile/ios/stop.py
dev-platform-v5/.mise/scripts/mobile/ios/verify.py
dev-platform-v5/.mise/scripts/networking/configure.py
dev-platform-v5/.mise/scripts/networking/dns.py
dev-platform-v5/.mise/scripts/networking/ports.py
dev-platform-v5/.mise/scripts/project/scaffold.py
dev-platform-v5/.mise/scripts/project/setup.py
dev-platform-v5/.mise/scripts/security/certificates.py
dev-platform-v5/.mise/scripts/security/secrets.py
dev-platform-v5/.mise/scripts/security/verify.py
dev-platform-v5/.mise/scripts/system/detect.py
dev-platform-v5/.mise/scripts/system/install.py
dev-platform-v5/.mise/scripts/system/permissions.py
dev-platform-v5/.mise/scripts/system/selection.py
dev-platform-v5/.mise/scripts/system/validate.py
dev-platform-v5/.mise/tasks/backend/build.toml
dev-platform-v5/.mise/tasks/backend/deploy.toml
dev-platform-v5/.mise/tasks/backend/dev.toml
dev-platform-v5/.mise/tasks/backend/generate.toml
dev-platform-v5/.mise/tasks/backend/verify.toml
dev-platform-v5/.mise/tasks/cluster/create.toml
dev-platform-v5/.mise/tasks/cluster/destroy.toml
dev-platform-v5/.mise/tasks/cluster/start.toml
dev-platform-v5/.mise/tasks/cluster/stop.toml
dev-platform-v5/.mise/tasks/cluster/verify.toml
dev-platform-v5/.mise/tasks/database/backup.toml
dev-platform-v5/.mise/tasks/database/create.toml
dev-platform-v5/.mise/tasks/database/migrate.toml
dev-platform-v5/.mise/tasks/database/restore.toml
dev-platform-v5/.mise/tasks/database/seed.toml
dev-platform-v5/.mise/tasks/database/verify.toml
dev-platform-v5/.mise/tasks/docker/context.toml
dev-platform-v5/.mise/tasks/docker/install.toml
dev-platform-v5/.mise/tasks/docker/start.toml
dev-platform-v5/.mise/tasks/docker/verify.toml
dev-platform-v5/.mise/tasks/frontend/build.toml
dev-platform-v5/.mise/tasks/frontend/deploy.toml
dev-platform-v5/.mise/tasks/frontend/dev.toml
dev-platform-v5/.mise/tasks/frontend/generate.toml
dev-platform-v5/.mise/tasks/frontend/verify.toml
dev-platform-v5/.mise/tasks/integrations/create.toml
dev-platform-v5/.mise/tasks/integrations/verify.toml
dev-platform-v5/.mise/tasks/lifecycle/android.toml
dev-platform-v5/.mise/tasks/lifecycle/backup.toml
dev-platform-v5/.mise/tasks/lifecycle/bootstrap.toml
dev-platform-v5/.mise/tasks/lifecycle/create.toml
dev-platform-v5/.mise/tasks/lifecycle/debug.toml
dev-platform-v5/.mise/tasks/lifecycle/destroy.toml
dev-platform-v5/.mise/tasks/lifecycle/dev.toml
dev-platform-v5/.mise/tasks/lifecycle/doctor.toml
dev-platform-v5/.mise/tasks/lifecycle/export.toml
dev-platform-v5/.mise/tasks/lifecycle/import.toml
dev-platform-v5/.mise/tasks/lifecycle/ios.toml
dev-platform-v5/.mise/tasks/lifecycle/logs.toml
dev-platform-v5/.mise/tasks/lifecycle/plan.toml
dev-platform-v5/.mise/tasks/lifecycle/purge.toml
dev-platform-v5/.mise/tasks/lifecycle/recreate.toml
dev-platform-v5/.mise/tasks/lifecycle/repair.toml
dev-platform-v5/.mise/tasks/lifecycle/restart.toml
dev-platform-v5/.mise/tasks/lifecycle/restore.toml
dev-platform-v5/.mise/tasks/lifecycle/rollback.toml
dev-platform-v5/.mise/tasks/lifecycle/setup.toml
dev-platform-v5/.mise/tasks/lifecycle/snapshot.toml
dev-platform-v5/.mise/tasks/lifecycle/start.toml
dev-platform-v5/.mise/tasks/lifecycle/status.toml
dev-platform-v5/.mise/tasks/lifecycle/stop.toml
dev-platform-v5/.mise/tasks/lifecycle/test.toml
dev-platform-v5/.mise/tasks/lifecycle/upgrade.toml
dev-platform-v5/.mise/tasks/lifecycle/verify.toml
dev-platform-v5/.mise/tasks/mobile/android/create.toml
dev-platform-v5/.mise/tasks/mobile/android/install.toml
dev-platform-v5/.mise/tasks/mobile/android/start.toml
dev-platform-v5/.mise/tasks/mobile/android/stop.toml
dev-platform-v5/.mise/tasks/mobile/android/verify.toml
dev-platform-v5/.mise/tasks/mobile/ios/create.toml
dev-platform-v5/.mise/tasks/mobile/ios/install.toml
dev-platform-v5/.mise/tasks/mobile/ios/start.toml
dev-platform-v5/.mise/tasks/mobile/ios/stop.toml
dev-platform-v5/.mise/tasks/mobile/ios/verify.toml
dev-platform-v5/.mise/tasks/networking/configure.toml
dev-platform-v5/.mise/tasks/networking/dns.toml
dev-platform-v5/.mise/tasks/networking/ports.toml
dev-platform-v5/.mise/tasks/networking/verify.toml
dev-platform-v5/.mise/tasks/security/certificates.toml
dev-platform-v5/.mise/tasks/security/secrets.toml
dev-platform-v5/.mise/tasks/security/verify.toml
dev-platform-v5/.mise/tasks/system/detect.toml
dev-platform-v5/.mise/tasks/system/install.toml
dev-platform-v5/.mise/tasks/system/permissions.toml
dev-platform-v5/.mise/tasks/system/validate.toml
dev-platform-v5/README.md
dev-platform-v5/infrastructure/compose/README.md
dev-platform-v5/infrastructure/helm/local/Chart.yaml
dev-platform-v5/infrastructure/helm/local/templates/resources.yaml
dev-platform-v5/infrastructure/helm/local/values.yaml
dev-platform-v5/infrastructure/k3d/README.md
dev-platform-v5/mise.toml
dev-platform-v5/tests/test_selection.py

```

## Mandatory engineering quality contract (v6)

This section supersedes any earlier description of `test` as smoke testing only. Requirements below are target requirements, not claims of implementation in v5.

### Quality architecture and file inventory

```text
.mise/tasks/
  testing/{unit,integration,contract,e2e,coverage,coverage-diff,smoke,acceptance}.toml
  quality/{format,lint,typecheck,complexity,review,gate}.toml
  security/{sast,dependencies,secrets-scan,container-scan,iac-scan,sbom}.toml
.mise/scripts/
  testing/{unit,integration,contract,e2e,coverage,coverage_diff,smoke,acceptance}.py
  quality/{format,lint,typecheck,complexity,review,gate}.py
  security/{sast,dependencies,secrets_scan,container_scan,iac_scan,sbom}.py
  common/{reports,tool_runner,config}.py
tests/
  unit/{system,project,docker,cluster,database,mobile,networking,security,lifecycle}/
  integration/{compose,k3d,helm,backup_restore}/
  contract/{task_contracts,configuration,provider_adapters}/
  e2e/{windows,macos,wsl,linux}/
  fixtures/
  conftest.py
pyproject.toml
.coveragerc
.github/
  workflows/{quality,acceptance,security}.yml
  pull_request_template.md
  CODEOWNERS
  dependabot.yml
reports/                         # ignored, CI artifacts
```

Every brace-expanded filename denotes a separate file. Each TOML task invokes its corresponding script or explicitly sequences other mise tasks. Shared helpers may normalize reports and run subprocesses but must not become a centralized dispatcher. Generated applications receive equivalent tasks, tests, tool configuration and CI workflows selected by the wizard.

### Wizard additions

Ask for CI provider (GitHub Actions, GitLab CI, local only), test framework where alternatives exist, optional E2E tools, and optional AI review provider. Unit tests, coverage, lint, security scanning and local review gates are mandatory defaults; disabling them requires an explicit recorded exception. No external AI service is required for local quality checks. Never transmit source code to a review provider without opt-in; credentials are supplied through environment or CI secrets, never committed. Record quality policy in project.json and validate it against the schema.

### Test and coverage adapters

| Stack | Unit / integration | Coverage / analysis |
|---|---|---|
| Platform Python, FastAPI, Flask, Django | pytest, pytest-mock | pytest-cov, Ruff, mypy, Bandit |
| Go, Gin, Fiber | go test, httptest | go test -coverprofile, golangci-lint, govulncheck |
| Node, Express, NestJS | Vitest or Jest, Supertest | V8/Istanbul, ESLint, TypeScript |
| React, Vue, Svelte, Next.js, Nuxt | Vitest/Jest, Testing Library | V8/Istanbul, ESLint, typecheck |
| Angular | supported Angular test runner | runner coverage, ESLint |
| Java, Spring Boot | JUnit, Testcontainers | JaCoCo, Checkstyle, SpotBugs |
| C#, ASP.NET, MAUI | xUnit or NUnit | Coverlet, dotnet analyzers |
| Rust, Axum | cargo test | cargo llvm-cov, Clippy |
| PHP, Laravel | PHPUnit or Pest | PCOV/Xdebug, PHPStan |
| Ruby, Rails | RSpec or Minitest | SimpleCov, RuboCop |
| React Native, Expo | Jest, React Native Testing Library | Istanbul, ESLint |
| Flutter | flutter test | LCOV, flutter analyze |
| Android Kotlin | JUnit, instrumented tests | Kover/JaCoCo, detekt |
| iOS Swift | XCTest or Swift Testing | Xcode coverage, SwiftLint |
| Capacitor | web stack tests plus device E2E | web coverage plus native coverage where applicable |
| Helm/Kubernetes | helm lint/template, schema and policy tests | template scenario coverage, kubeconform, policy checks |

Use Playwright/Cypress for web E2E and Maestro/Appium or native instrumentation for mobile. Never combine unlike coverage metrics into a misleading aggregate. Unsupported adapters must fail configuration validation, not silently pass.

### Coverage policy (proposed defaults)

- Platform Python: minimum 85% line and 80% branch coverage; generated applications: minimum 80% line and 75% branch coverage where supported.
- Changed executable lines: minimum 90% coverage; critical safety logic: minimum 95% line and 90% branch coverage, with explicit tests for every destructive-operation guard and failure path.
- Evaluate thresholds per component; a high frontend score cannot compensate for an untested backend. Where a tool cannot report branch coverage, record unsupported explicitly and require an approved alternative, not a fabricated percentage.
- No unexplained coverage regression. Exclude only documented generated/vendor code; never exclude error paths merely to meet a threshold. Empty, missing, stale or malformed reports fail the gate for required suites.
- Emit JUnit XML, native coverage formats (Cobertura/LCOV/Go profiles as applicable), human-readable HTML, and a normalized JSON summary. Diff coverage uses the merge base and the same source revision as the tests.

### Platform unit test requirements

Mock subprocess execution, OS detection, filesystem operations and network failures. Test every supported OS/runtime pair and rejection of incompatible selections; schema defaults and invalid inputs; conditional task skipping; command argument escaping; path traversal; remote Docker/Kubernetes context rejection; ownership and locking; port conflicts; idempotency; failure propagation; secret redaction; backup validation before deletion; failed restore recovery; emulator target selection; and report generation. Unit tests must run without Docker, Kubernetes, emulators, network or administrator privileges. Use temporary directories and deterministic fixtures. Contract tests check that every declared mise task resolves, every referenced script exists, every catalog adapter has tests, and generated projects contain the promised files.

Integration tests use disposable, uniquely named resources and verify real migrations, database round trips, service readiness, Helm rendering and deployment, backup/restore checksums and failure recovery. Test teardown must never touch resources outside the test ownership boundary. Acceptance tests run actual Windows, macOS, Linux and WSL2 environments; WSL2 and emulator jobs may require dedicated runners. A skipped or unavailable required environment is not a pass.

### Mise orchestration examples (target)

```toml
# .mise/tasks/testing/unit.toml
["test:unit"]
description = "Run selected component unit tests"
run = "python .mise/scripts/testing/unit.py"
```

```toml
# .mise/tasks/lifecycle/test.toml
["test"]
description = "Run unit, contract, integration and coverage checks"
run = ["mise run test:unit", "mise run test:contract", "mise run test:integration", "mise run test:coverage"]
```

```toml
# .mise/tasks/quality/gate.toml
["quality:gate"]
description = "Mandatory pre-merge quality gate"
run = ["mise run quality:format", "mise run quality:lint", "mise run quality:typecheck", "mise run test", "mise run test:coverage-diff", "mise run security:sast", "mise run security:dependencies", "mise run security:secrets-scan", "mise run security:iac-scan", "mise run quality:review"]
```

Coverage scripts consume reports from the current run; integration coverage must not conceal inadequate unit coverage. Install pinned quality tools via mise or locked project dependencies. Format checks are non-mutating in CI; provide a separate fix task if desired. Container scanning and SBOM generation run after image build. E2E and platform acceptance are additional required checks for affected components and releases.

### Automated code review and review coverage

`mise run quality:review` determines changed files against an explicit base revision, runs relevant analyzers, maps findings to file/line, and emits Markdown, JSON and SARIF where supported. Review correctness, architecture, compatibility, security, secrets, resource ownership, data loss, error handling, concurrency, performance, test adequacy, documentation and backward compatibility. Include generated manifests and scripts, not just application source. Record each changed reviewable file as reviewed, excluded with reason, or failed; require 100% reviewable-file accounting. This is review scope coverage, not proof that every defect was detected.

Optional AI review supplements deterministic checks and human review; it must not auto-approve or merge PRs. Findings include severity, evidence, impact, remediation and confidence. Deduplicate findings; block confirmed critical/high findings and unresolved required review findings. Suppressions require a reason, owner and expiry. No secrets in reports. GitHub integration may publish SARIF/check results or inline comments with least-privilege credentials; do not execute untrusted PR code with privileged tokens. Human CODEOWNERS approval is required for lifecycle, security, backup/restore and CI changes. Review status is tied to the exact head SHA and invalidated by new commits.

### CI and merge policy

PR jobs: configuration/task contract validation, unit tests and per-component coverage, diff coverage, formatting/lint/type checks, static security and dependency scanning, Helm/IaC validation, integration tests for affected providers, review report. Build jobs add container scans and SBOM. Release jobs require full platform acceptance and relevant mobile E2E. Use minimal permissions, pinned action revisions, locked dependencies, isolated test resources and uploaded reports even on failure. Configure branch protection externally to require successful checks, current-head approval and resolved conversations; workflow generation alone does not enforce protection. Do not claim a gate passed when a job was skipped, a runner unavailable or a tool missing.

### Additional definition of done

- [ ] Every public and internal task has unit or contract coverage and appropriate integration evidence.
- [ ] Every supported generated stack includes runnable starter tests and coverage configuration.
- [ ] Unit, branch and changed-line thresholds enforced independently per component.
- [ ] Negative tests prove low coverage, missing reports and critical review findings block merges.
- [ ] Automated review accounts for all changed reviewable files; human approvals enforced.
- [ ] CI reports and exact commit SHA retained; cross-platform and mobile acceptance evidence recorded.
- [ ] Security scanning, dependency checks, IaC checks and container scanning enforced where applicable.

Implementation status: this quality contract is a design addition. The v5 archive contains tests/test_selection.py, but does not implement this complete test, review, coverage and CI architecture. No new runtime or coverage results are asserted here.
