# Development Platform — Technical and User Guide

**Version:** v8.14 candidate | **Audience:** developers, SRE, DevOps and maintainers

> Candidate only. Use disposable local environments and synthetic data. Commands below are derived from source inspection, not newly executed live. The target architecture in `DESIGN-SPECIFICATION.md` is broader than the current implementation.

## 1. Architecture and execution model

```text
setup.py → .mise/scripts/project/setup.py → validate configuration
  → generate project.json, application starters, infrastructure and selected tests
mise.toml → .mise/tasks/**/*.toml → individual Python scripts
  → shared common.py → execution / ownership checks → Docker / k3d / Helm / kubectl
GitHub Actions → mise ci:pipeline → quality / coverage / security / build / scan
              → mise ci:release → release:verify → package (currently blocked)
```

The root setup.py is a thin Python launcher, not a mise installer. Root mise.toml declares tools and task includes. Task fragments define ordered commands or a single script. The shared module resolves the project root, loads project.json, creates .local and centralizes command execution. Public mutation tasks use a serialized operation runner; individual internal tasks are not all protected by that lock.

## 2. Supported selection matrix

| Execution | Container provider |
|---|---|
| Windows native | docker-desktop |
| WSL | docker-desktop-wsl or docker-engine |
| macOS | docker-desktop or colima |
| Linux | docker-engine |
| Mobile-only | none (runtime none) |

Backend: Python, Node, Go (minimal HTTP starters, not full framework implementations). Frontend: React, Vue, vanilla JS via Vite. Mobile: Expo Android, iOS or both. Database: PostgreSQL or none. Optional Redis and Mailpit require a backend. Infrastructure: Compose or k3d for web services; mobile-only uses none. Native iOS simulator requires macOS/Xcode. The larger framework and integration catalog in the design specification is not implemented.

## 3. Installation and first run

Install Python 3.12 and mise from their official installation instructions. Install the selected local Docker provider, enable Linux containers, and verify `docker info`. For WSL Desktop, enable integration for the chosen distro; for native WSL Engine, install and start the engine inside WSL. Do not mix providers. On macOS install Desktop or Colima; on Linux install Engine with appropriate local permissions. Android Studio/JDK/SDK and an AVD are manual prerequisites; Xcode and a simulator runtime are manual macOS prerequisites.

Extract the candidate ZIP and open a terminal in its top-level directory. Review the code before trusting mise.

```sh
python setup.py
# alternatively, after installing mise:
mise trust
mise install
mise run setup
```

On Windows use `py -3 setup.py` if python is not on PATH. The wizard asks execution/provider, project name, application type, technologies, integrations, runtime and base port. It generates a new directory; it does not migrate an existing repository. Use an unused output path. For reproducibility use a JSON config:

```json
{"name":"demo","execution":"wsl","wsl_distribution":"Ubuntu","container_runtime":"docker-desktop-wsl","runtime":"compose","backend":"go","frontend":"react","mobile":"android","database":"postgres","redis":true,"mail":true,"port":18080}
```

Save as config.json and run:

```sh
python setup.py --config config.json --output demo
cd demo
mise trust
mise install
mise run bootstrap
mise run plan
mise run doctor
mise run create
mise run verify
mise run status
```

Run lifecycle commands inside the selected execution environment. For the example, enter `wsl.exe -d Ubuntu` from Windows and navigate to the generated directory before provisioning. `--create` is an optional setup flag that immediately invokes mise create; prefer the explicit reviewed sequence above. Configuration validates lowercase name (max 31 characters), enums, real JSON booleans, integer port 1024–65533, runtime compatibility and at least one app. The optional WSL distro is only valid for WSL.

## 4. Generated infrastructure and networking

| Service | Internal port | Host access (default base 18080) |
|---|---:|---|
| Backend | 8080 | http://127.0.0.1:18080/health |
| Frontend | 5173 | http://127.0.0.1:18081/ |
| Mailpit UI | 8025 | http://127.0.0.1:18082/ |
| PostgreSQL | 5432 | Internal service DNS postgres |
| Redis | 6379 | Internal service DNS redis |

Compose uses infrastructure/compose/compose.json, loopback ports, health checks, named PostgreSQL volume and build watch. k3d uses infrastructure/k3d/cluster.json with isolated .local/kubeconfig and NodePort mappings; raw Kubernetes resources are generated in infrastructure/kubernetes/resources.json; Helm values are grouped per component in infrastructure/helm/values.json. PostgreSQL uses a StatefulSet, headless Service and PVC in Kubernetes. Helm deploys each selected component with its own release. These are generic scaffolds, not complete or live-validated charts. Local database credentials are development-only (`dev` / `local-only`); do not expose them to a network or reuse them.

Android emulator host access typically uses `10.0.2.2:18080` or `adb reverse tcp:18080 tcp:18080` (then localhost on device). iOS simulator on macOS typically uses host localhost. WSL routing may need explicit host bridging; this is not automated or validated. Verify from inside the actual app, not just from the host. TLS automation and in-app connectivity remain incomplete.

## 5. Daily operations

```sh
mise run status
mise run logs
mise run dev
# stop the watcher with Ctrl+C before lifecycle changes
mise run stop
mise run start
mise run restart
mise run verify
```

Compose dev uses compose watch; k3d uses Tilt with isolated kubeconfig. Tilt and Helm may manage overlapping objects; avoid concurrent use. Debug currently aliases dev rather than configuring a real debugger. Mobile tasks check tools/devices, not complete SDK or emulator provisioning. After manually installing dependencies and starting an emulator, Expo can be launched from mobile with `npm install` and `npm start`; use the Expo terminal Android/iOS shortcuts as supported by your host. This manual workflow is not an acceptance result.

## 6. Lifecycle safety and recovery

The operation runner reads ordered step arrays from each lifecycle TOML, validates them, locks `.local/operation.lock`, writes `.local/operation.json` atomically and executes steps sequentially. Exceptions mark failed; interruptions can leave running. Failed state blocks normal mutations except repair; running state blocks even repair until manually reconciled. Never delete a held lock. Stop watchers and child processes, inspect status, resources and backups, then reconcile state only after confirming no active process and documenting what actually happened. Repair repeats provisioning and may migrate/seed; it is not rollback.

Docker checks refuse remote endpoints, DOCKER_HOST/DOCKER_CONTEXT overrides, incompatible providers and non-Linux containers. Ownership markers and daemon labels bind resources to checkout/runtime identity; moving a checkout or legacy unlabeled resources may fail closed. Kubernetes checks compare local kubeconfig with k3d output. These checks are not authenticated identity, not race-proof and do not cover every direct command. Cross-checkout locking and automatic recovery remain pending.

```sh
mise run backup
mise run snapshot
# destructive: restores latest verified backup into local database
mise run restore
# destructive: backup then destroy infrastructure
mise run destroy
# destructive: backup, destroy, create, restore, verify
mise run recreate
# irreversible: removes runtime resources/volumes and local backups
mise run purge -- --yes
```

Keep a separate verified backup outside the checkout before destructive operations. PostgreSQL backup uses pg_dump and checksum validation, publishes immutable dump history through latest.json under .local/backups; legacy latest.dump may be supported. Restore validates checksum and rejects unsafe symlinks, then pg_restore --clean --if-exists --single-transaction --exit-on-error. Snapshot stages configuration/infrastructure and backup before directory publication. Power-loss durability, full restore drills and concurrent protection are incomplete. Rollback is database restore, not application release rollback. Purge is not a routine cleanup command; it can remove backups. Do not use valuable data.

## 7. Testing and quality

```sh
mise run test:install
mise run test:unit
mise run test:integration
mise run test:coverage
mise run test:coverage-branch
mise run test:coverage-critical
mise run test:coverage-modules
mise run test:coverage-diff
```

Unit tests are offline; integration tests require selected running owned services. Generated projects filter service tasks to the selected stack. Backend health, frontend HTML/browser, PostgreSQL queries/migration/restore, Redis and Mailpit checks are present; mobile connectivity is incomplete. Inspect reports for skips, not only exit status. Native starter tests are not comprehensive application tests. Coverage thresholds: line 85%, branch 80%, changed code 90%, critical 95%. Changed-code checks require a valid Git comparison revision and fail closed on unsupported source coverage. Coverage XML is invalidated before collection and removed on failed test execution. Current gates fail; see progress report.

Offline fallback when mise is unavailable (not equivalent to native CI):

```sh
python -m pip install -r requirements-test.txt
python -m pytest tests/unit tests/test_selection.py -q
python .mise/scripts/testing/coverage.py
```

## 8. CI/CD and release

GitHub Actions quality.yml invokes mise ci:pipeline on push/PR and a Windows/macOS/Linux unit matrix. release.yml is manual dispatch and calls ci:release. Neither establishes live platform acceptance. CI_DIFF_BASE must be a valid Git revision; archive-only checkout cannot establish original changed-code coverage. Generate and review JS lockfiles in selected components (`npm install --package-lock-only`) before CI; CI preparation uses npm ci. Scans include SAST, dependencies (pip-audit, govulncheck, npm audit), secrets, IaC, SBOM and container image scans. Actual scanner databases and execution remain unverified. Reports are stored under reports/; failures are aggregated. No registry push or deployment is implemented by the release workflow. Release verification deliberately blocks until independent live evidence can be certified; do not bypass it.

```sh
mise run ci:install
mise run ci:prepare
mise run ci:checks
mise run ci:build
mise run ci:scan-images
mise run ci:pipeline
mise run ci:release
```

## 9. Complete task reference (source-derived)

The following inventory lists every task in the candidate template. Generated projects can remove unselected tasks. Commands shown are implementation definitions, not a recommendation to run internal mutation tasks directly.

### `android`

Definition: `.mise/tasks/lifecycle/android.toml`

```sh
mise run mobile:android:install
mise run mobile:android:create
mise run mobile:android:start
```

### `backend:build`

Definition: `.mise/tasks/backend/build.toml`

```sh
python .mise/scripts/backend/build.py
```

### `backend:deploy`

Definition: `.mise/tasks/backend/deploy.toml`

```sh
python .mise/scripts/backend/deploy.py
```

### `backend:dev`

Definition: `.mise/tasks/backend/dev.toml`

```sh
mise run dev
```

### `backend:generate`

Definition: `.mise/tasks/backend/generate.toml`

```sh
python .mise/scripts/backend/generate.py
```

### `backend:verify`

Definition: `.mise/tasks/backend/verify.toml`

```sh
python .mise/scripts/backend/verify.py
```

### `backup`

Definition: `.mise/tasks/lifecycle/backup.toml`

```sh
python .mise/scripts/lifecycle/operation.py backup
```

Serialized steps:

```sh
mise run database:backup
```

### `bootstrap`

Definition: `.mise/tasks/lifecycle/bootstrap.toml`

```sh
mise run system:detect
mise run system:install
mise run docker:install
mise run system:validate
mise run docker:start
```

### `ci:build`

Definition: `.mise/tasks/ci/build.toml`

```sh
python .mise/scripts/ci/build.py
```

### `ci:checks`

Definition: `.mise/tasks/ci/checks.toml`

```sh
python .mise/scripts/ci/checks.py quality:format quality:lint quality:typecheck quality:complexity test:coverage test:coverage-branch test:coverage-critical test:coverage-modules test:coverage-diff quality:review security:sast security:dependencies security:secrets-scan security:iac-scan security:sbom
```

### `ci:install`

Definition: `.mise/tasks/ci/install.toml`

```sh
python -m pip install -r requirements-test.txt -r requirements-quality.txt
```

### `ci:package`

Definition: `.mise/tasks/ci/package.toml`

```sh
python .mise/scripts/ci/package.py
```

### `ci:pipeline`

Definition: `.mise/tasks/ci/pipeline.toml`

```sh
mise run ci:install
mise run ci:prepare
python .mise/scripts/ci/checks.py ci:checks ci:build ci:scan-images
```

### `ci:prepare`

Definition: `.mise/tasks/ci/prepare.toml`

```sh
python .mise/scripts/ci/prepare.py
```

### `ci:release`

Definition: `.mise/tasks/ci/release.toml`

```sh
mise run ci:pipeline
mise run release:verify
mise run ci:package
```

### `ci:scan-images`

Definition: `.mise/tasks/ci/scan-images.toml`

```sh
python .mise/scripts/ci/scan_images.py
```

### `cluster:create`

Definition: `.mise/tasks/cluster/create.toml`

```sh
python .mise/scripts/cluster/create.py
```

### `cluster:destroy`

Definition: `.mise/tasks/cluster/destroy.toml`

```sh
python .mise/scripts/cluster/destroy.py
```

### `cluster:start`

Definition: `.mise/tasks/cluster/start.toml`

```sh
python .mise/scripts/cluster/start.py
```

### `cluster:stop`

Definition: `.mise/tasks/cluster/stop.toml`

```sh
python .mise/scripts/cluster/stop.py
```

### `cluster:verify`

Definition: `.mise/tasks/cluster/verify.toml`

```sh
python .mise/scripts/cluster/verify.py
```

### `create`

Definition: `.mise/tasks/lifecycle/create.toml`

```sh
python .mise/scripts/lifecycle/operation.py create
```

Serialized steps:

```sh
mise run system:detect
mise run docker:start
mise run doctor
mise run plan
mise run cluster:create
mise run networking:configure
mise run database:create
mise run database:migrate
mise run database:seed
mise run integrations:create
mise run backend:build
mise run backend:deploy
mise run frontend:build
mise run frontend:deploy
mise run verify
```

### `database:backup`

Definition: `.mise/tasks/database/backup.toml`

```sh
python .mise/scripts/database/backup.py
```

### `database:create`

Definition: `.mise/tasks/database/create.toml`

```sh
python .mise/scripts/database/create.py
```

### `database:migrate`

Definition: `.mise/tasks/database/migrate.toml`

```sh
python .mise/scripts/database/migrate.py
```

### `database:restore`

Definition: `.mise/tasks/database/restore.toml`

```sh
python .mise/scripts/database/restore.py
```

### `database:seed`

Definition: `.mise/tasks/database/seed.toml`

```sh
python .mise/scripts/database/seed.py
```

### `database:verify`

Definition: `.mise/tasks/database/verify.toml`

```sh
python .mise/scripts/database/verify.py
```

### `debug`

Definition: `.mise/tasks/lifecycle/debug.toml`

```sh
mise run dev
```

### `destroy`

Definition: `.mise/tasks/lifecycle/destroy.toml`

```sh
python .mise/scripts/lifecycle/operation.py destroy
```

Serialized steps:

```sh
mise run database:backup
mise run cluster:destroy
```

### `dev`

Definition: `.mise/tasks/lifecycle/dev.toml`

```sh
python .mise/scripts/lifecycle/dev.py
```

### `docker:context`

Definition: `.mise/tasks/docker/context.toml`

```sh
python .mise/scripts/docker/context.py
```

### `docker:install`

Definition: `.mise/tasks/docker/install.toml`

```sh
python .mise/scripts/docker/install.py
```

### `docker:start`

Definition: `.mise/tasks/docker/start.toml`

```sh
python .mise/scripts/docker/start.py
```

### `docker:verify`

Definition: `.mise/tasks/docker/verify.toml`

```sh
python .mise/scripts/docker/verify.py
```

### `doctor`

Definition: `.mise/tasks/lifecycle/doctor.toml`

```sh
mise run system:detect
mise run system:permissions
mise run system:validate
mise run docker:verify
```

### `export`

Definition: `.mise/tasks/lifecycle/export.toml`

```sh
python .mise/scripts/lifecycle/export.py
```

### `frontend:build`

Definition: `.mise/tasks/frontend/build.toml`

```sh
python .mise/scripts/frontend/build.py
```

### `frontend:deploy`

Definition: `.mise/tasks/frontend/deploy.toml`

```sh
python .mise/scripts/frontend/deploy.py
```

### `frontend:dev`

Definition: `.mise/tasks/frontend/dev.toml`

```sh
mise run dev
```

### `frontend:generate`

Definition: `.mise/tasks/frontend/generate.toml`

```sh
python .mise/scripts/frontend/generate.py
```

### `frontend:verify`

Definition: `.mise/tasks/frontend/verify.toml`

```sh
python .mise/scripts/frontend/verify.py
```

### `import`

Definition: `.mise/tasks/lifecycle/import.toml`

```sh
python .mise/scripts/project/setup.py --config
```

### `integrations:create`

Definition: `.mise/tasks/integrations/create.toml`

```sh
python .mise/scripts/integrations/create.py
```

### `integrations:verify`

Definition: `.mise/tasks/integrations/verify.toml`

```sh
python .mise/scripts/integrations/verify.py
```

### `ios`

Definition: `.mise/tasks/lifecycle/ios.toml`

```sh
mise run mobile:ios:install
mise run mobile:ios:create
mise run mobile:ios:start
```

### `logs`

Definition: `.mise/tasks/lifecycle/logs.toml`

```sh
python .mise/scripts/lifecycle/logs.py
```

### `mobile:android:create`

Definition: `.mise/tasks/mobile/android/create.toml`

```sh
python .mise/scripts/mobile/android/create.py
```

### `mobile:android:install`

Definition: `.mise/tasks/mobile/android/install.toml`

```sh
python .mise/scripts/mobile/android/install.py
```

### `mobile:android:start`

Definition: `.mise/tasks/mobile/android/start.toml`

```sh
python .mise/scripts/mobile/android/start.py
```

### `mobile:android:stop`

Definition: `.mise/tasks/mobile/android/stop.toml`

```sh
python .mise/scripts/mobile/android/stop.py
```

### `mobile:android:verify`

Definition: `.mise/tasks/mobile/android/verify.toml`

```sh
python .mise/scripts/mobile/android/verify.py
```

### `mobile:ios:create`

Definition: `.mise/tasks/mobile/ios/create.toml`

```sh
python .mise/scripts/mobile/ios/create.py
```

### `mobile:ios:install`

Definition: `.mise/tasks/mobile/ios/install.toml`

```sh
python .mise/scripts/mobile/ios/install.py
```

### `mobile:ios:start`

Definition: `.mise/tasks/mobile/ios/start.toml`

```sh
python .mise/scripts/mobile/ios/start.py
```

### `mobile:ios:stop`

Definition: `.mise/tasks/mobile/ios/stop.toml`

```sh
python .mise/scripts/mobile/ios/stop.py
```

### `mobile:ios:verify`

Definition: `.mise/tasks/mobile/ios/verify.toml`

```sh
python .mise/scripts/mobile/ios/verify.py
```

### `networking:configure`

Definition: `.mise/tasks/networking/configure.toml`

```sh
python .mise/scripts/networking/configure.py
```

### `networking:dns`

Definition: `.mise/tasks/networking/dns.toml`

```sh
python .mise/scripts/networking/dns.py
```

### `networking:ports`

Definition: `.mise/tasks/networking/ports.toml`

```sh
python .mise/scripts/networking/ports.py
```

### `networking:verify`

Definition: `.mise/tasks/networking/verify.toml`

```sh
mise run backend:verify
mise run frontend:verify
mise run integrations:verify
```

### `plan`

Definition: `.mise/tasks/lifecycle/plan.toml`

```sh
python .mise/scripts/lifecycle/plan.py
```

### `purge`

Definition: `.mise/tasks/lifecycle/purge.toml`

```sh
python .mise/scripts/lifecycle/operation.py purge
```

Serialized steps:

```sh
python .mise/scripts/lifecycle/purge.py
```

### `quality:complexity`

Definition: `.mise/tasks/quality/complexity.toml`

```sh
python .mise/scripts/quality/complexity.py
```

### `quality:format`

Definition: `.mise/tasks/quality/format.toml`

```sh
python .mise/scripts/quality/format.py
```

### `quality:gate`

Definition: `.mise/tasks/quality/gate.toml`

```sh
mise run quality:format
mise run quality:lint
mise run quality:typecheck
mise run test:coverage
mise run test:coverage-branch
mise run test:coverage-critical
mise run test:coverage-modules
mise run test:coverage-diff
mise run quality:review
mise run security:sast
mise run security:dependencies
mise run security:secrets-scan
mise run security:iac-scan
mise run security:sbom
mise run test
```

### `quality:lint`

Definition: `.mise/tasks/quality/lint.toml`

```sh
python .mise/scripts/quality/lint.py
```

### `quality:review`

Definition: `.mise/tasks/quality/review.toml`

```sh
python .mise/scripts/quality/review.py
```

### `quality:typecheck`

Definition: `.mise/tasks/quality/typecheck.toml`

```sh
python .mise/scripts/quality/typecheck.py
```

### `recreate`

Definition: `.mise/tasks/lifecycle/recreate.toml`

```sh
python .mise/scripts/lifecycle/operation.py recreate
```

Serialized steps:

```sh
mise run database:backup
mise run cluster:destroy
mise run system:detect
mise run docker:start
mise run doctor
mise run plan
mise run cluster:create
mise run networking:configure
mise run database:create
mise run database:migrate
mise run database:seed
mise run integrations:create
mise run backend:build
mise run backend:deploy
mise run frontend:build
mise run frontend:deploy
mise run verify
mise run database:restore
mise run verify
```

### `release:verify`

Definition: `.mise/tasks/quality/release-verify.toml`

```sh
python .mise/scripts/quality/release_verify.py
```

### `repair`

Definition: `.mise/tasks/lifecycle/repair.toml`

```sh
python .mise/scripts/lifecycle/operation.py repair
```

Serialized steps:

```sh
mise run system:detect
mise run docker:start
mise run doctor
mise run plan
mise run cluster:create
mise run networking:configure
mise run database:create
mise run database:migrate
mise run database:seed
mise run integrations:create
mise run backend:build
mise run backend:deploy
mise run frontend:build
mise run frontend:deploy
mise run verify
```

### `restart`

Definition: `.mise/tasks/lifecycle/restart.toml`

```sh
python .mise/scripts/lifecycle/operation.py restart
```

Serialized steps:

```sh
mise run cluster:stop
mise run cluster:start
mise run verify
```

### `restore`

Definition: `.mise/tasks/lifecycle/restore.toml`

```sh
python .mise/scripts/lifecycle/operation.py restore
```

Serialized steps:

```sh
mise run database:restore
mise run verify
```

### `rollback`

Definition: `.mise/tasks/lifecycle/rollback.toml`

```sh
python .mise/scripts/lifecycle/operation.py rollback
```

Serialized steps:

```sh
mise run database:restore
mise run verify
```

### `security:certificates`

Definition: `.mise/tasks/security/certificates.toml`

```sh
python .mise/scripts/security/certificates.py
```

### `security:container-scan`

Definition: `.mise/tasks/security/container-scan.toml`

```sh
python .mise/scripts/security/container_scan.py
```

### `security:dependencies`

Definition: `.mise/tasks/security/dependencies.toml`

```sh
python .mise/scripts/security/dependencies.py
```

### `security:iac-scan`

Definition: `.mise/tasks/security/iac-scan.toml`

```sh
python .mise/scripts/security/iac_scan.py
```

### `security:sast`

Definition: `.mise/tasks/security/sast.toml`

```sh
python .mise/scripts/security/sast.py
```

### `security:sbom`

Definition: `.mise/tasks/security/sbom.toml`

```sh
python .mise/scripts/security/sbom.py
```

### `security:secrets`

Definition: `.mise/tasks/security/secrets.toml`

```sh
python .mise/scripts/security/secrets.py
```

### `security:secrets-scan`

Definition: `.mise/tasks/security/secrets-scan.toml`

```sh
python .mise/scripts/security/secrets_scan.py
```

### `security:verify`

Definition: `.mise/tasks/security/verify.toml`

```sh
python .mise/scripts/security/verify.py
```

### `setup`

Definition: `.mise/tasks/lifecycle/setup.toml`

```sh
python .mise/scripts/project/setup.py
```

### `snapshot`

Definition: `.mise/tasks/lifecycle/snapshot.toml`

```sh
python .mise/scripts/lifecycle/operation.py snapshot
```

Serialized steps:

```sh
python .mise/scripts/lifecycle/snapshot.py
```

### `start`

Definition: `.mise/tasks/lifecycle/start.toml`

```sh
python .mise/scripts/lifecycle/operation.py start
```

Serialized steps:

```sh
mise run cluster:start
mise run verify
```

### `status`

Definition: `.mise/tasks/lifecycle/status.toml`

```sh
python .mise/scripts/lifecycle/status.py
```

### `stop`

Definition: `.mise/tasks/lifecycle/stop.toml`

```sh
python .mise/scripts/lifecycle/operation.py stop
```

Serialized steps:

```sh
mise run cluster:stop
```

### `system:detect`

Definition: `.mise/tasks/system/detect.toml`

```sh
python .mise/scripts/system/detect.py
```

### `system:install`

Definition: `.mise/tasks/system/install.toml`

```sh
python .mise/scripts/system/install.py
```

### `system:permissions`

Definition: `.mise/tasks/system/permissions.toml`

```sh
python .mise/scripts/system/permissions.py
```

### `system:validate`

Definition: `.mise/tasks/system/validate.toml`

```sh
python .mise/scripts/system/validate.py
```

### `test`

Definition: `.mise/tasks/lifecycle/test.toml`

```sh
mise run test:unit
mise run test:coverage
mise run test:integration
```

### `test:backend`

Definition: `.mise/tasks/testing/backend/test.toml`

```sh
mise run test:backend:unit
mise run test:backend:integration
mise run test:backend:coverage
mise run test:backend:api
mise run test:backend:health
```

### `test:backend:api`

Definition: `.mise/tasks/testing/backend/api.toml`

```sh
python .mise/scripts/testing/backend/api.py
```

### `test:backend:coverage`

Definition: `.mise/tasks/testing/backend/coverage.toml`

```sh
python .mise/scripts/testing/backend/coverage.py
```

### `test:backend:health`

Definition: `.mise/tasks/testing/backend/health.toml`

```sh
python .mise/scripts/testing/backend/health.py
```

### `test:backend:integration`

Definition: `.mise/tasks/testing/backend/integration.toml`

```sh
python .mise/scripts/testing/backend/integration.py
```

### `test:backend:unit`

Definition: `.mise/tasks/testing/backend/unit.toml`

```sh
python .mise/scripts/testing/backend/unit.py
```

### `test:compose`

Definition: `.mise/tasks/testing/compose.toml`

```sh
python .mise/scripts/testing/compose/check.py
```

### `test:coverage`

Definition: `.mise/tasks/testing/coverage.toml`

```sh
python .mise/scripts/testing/coverage.py
```

### `test:coverage-branch`

Definition: `.mise/tasks/testing/coverage-branch.toml`

```sh
python .mise/scripts/testing/coverage_branch.py
```

### `test:coverage-critical`

Definition: `.mise/tasks/testing/coverage-critical.toml`

```sh
python .mise/scripts/testing/coverage_critical.py
```

### `test:coverage-diff`

Definition: `.mise/tasks/testing/coverage-diff.toml`

```sh
python .mise/scripts/testing/coverage_diff.py
```

### `test:coverage-modules`

Definition: `.mise/tasks/testing/coverage-modules.toml`

```sh
python .mise/scripts/testing/coverage_modules.py
```

### `test:database`

Definition: `.mise/tasks/testing/database/test.toml`

```sh
mise run test:database:connection
mise run test:database:migrations
mise run test:database:crud
mise run test:database:backup
```

### `test:database:backup`

Definition: `.mise/tasks/testing/database/backup.toml`

```sh
python .mise/scripts/testing/database/backup.py
```

### `test:database:connection`

Definition: `.mise/tasks/testing/database/connection.toml`

```sh
python .mise/scripts/testing/database/connection.py
```

### `test:database:crud`

Definition: `.mise/tasks/testing/database/crud.toml`

```sh
python .mise/scripts/testing/database/crud.py
```

### `test:database:migrations`

Definition: `.mise/tasks/testing/database/migrations.toml`

```sh
python .mise/scripts/testing/database/migrations.py
```

### `test:docker`

Definition: `.mise/tasks/testing/docker.toml`

```sh
python .mise/scripts/testing/docker/check.py
```

### `test:frontend`

Definition: `.mise/tasks/testing/frontend/test.toml`

```sh
mise run test:frontend:unit
mise run test:frontend:integration
mise run test:frontend:coverage
mise run test:frontend:e2e
```

### `test:frontend:coverage`

Definition: `.mise/tasks/testing/frontend/coverage.toml`

```sh
python .mise/scripts/testing/frontend/coverage.py
```

### `test:frontend:e2e`

Definition: `.mise/tasks/testing/frontend/e2e.toml`

```sh
python .mise/scripts/testing/frontend/e2e.py
```

### `test:frontend:integration`

Definition: `.mise/tasks/testing/frontend/integration.toml`

```sh
python .mise/scripts/testing/frontend/integration.py
```

### `test:frontend:unit`

Definition: `.mise/tasks/testing/frontend/unit.toml`

```sh
python .mise/scripts/testing/frontend/unit.py
```

### `test:helm`

Definition: `.mise/tasks/testing/helm.toml`

```sh
python .mise/scripts/testing/helm.py
```

### `test:install`

Definition: `.mise/tasks/testing/install.toml`

```sh
python -m pip install -r requirements-test.txt
```

### `test:integration`

Definition: `.mise/tasks/testing/integration.toml`

```sh
python .mise/scripts/testing/integration.py
```

### `test:kubernetes`

Definition: `.mise/tasks/testing/kubernetes.toml`

```sh
python .mise/scripts/testing/kubernetes.py
```

### `test:mailpit`

Definition: `.mise/tasks/testing/mailpit/test.toml`

```sh
mise run test:mailpit:smtp
mise run test:mailpit:api
```

### `test:mailpit:api`

Definition: `.mise/tasks/testing/mailpit/api.toml`

```sh
python .mise/scripts/testing/mailpit/api.py
```

### `test:mailpit:smtp`

Definition: `.mise/tasks/testing/mailpit/smtp.toml`

```sh
python .mise/scripts/testing/mailpit/smtp.py
```

### `test:mobile`

Definition: `.mise/tasks/testing/mobile/test.toml`

```sh
mise run test:mobile:android
mise run test:mobile:ios
mise run test:mobile:unit
mise run test:mobile:coverage
mise run test:mobile:connectivity
```

### `test:mobile:android`

Definition: `.mise/tasks/testing/mobile/android.toml`

```sh
python .mise/scripts/testing/mobile/android.py
```

### `test:mobile:connectivity`

Definition: `.mise/tasks/testing/mobile/connectivity.toml`

```sh
python .mise/scripts/testing/mobile/connectivity.py
```

### `test:mobile:coverage`

Definition: `.mise/tasks/testing/mobile/coverage.toml`

```sh
python .mise/scripts/testing/mobile/coverage.py
```

### `test:mobile:ios`

Definition: `.mise/tasks/testing/mobile/ios.toml`

```sh
python .mise/scripts/testing/mobile/ios.py
```

### `test:mobile:unit`

Definition: `.mise/tasks/testing/mobile/unit.toml`

```sh
python .mise/scripts/testing/mobile/unit.py
```

### `test:networking`

Definition: `.mise/tasks/testing/networking.toml`

```sh
python .mise/scripts/testing/networking/check.py
```

### `test:platform`

Definition: `.mise/tasks/testing/platform.toml`

```sh
python .mise/scripts/testing/platform/check.py
```

### `test:platform:linux`

Definition: `.mise/tasks/testing/acceptance-linux.toml`

```sh
python .mise/scripts/testing/acceptance_linux.py
```

### `test:platform:macos`

Definition: `.mise/tasks/testing/acceptance-macos.toml`

```sh
python .mise/scripts/testing/acceptance_macos.py
```

### `test:platform:windows`

Definition: `.mise/tasks/testing/acceptance-windows.toml`

```sh
python .mise/scripts/testing/acceptance_windows.py
```

### `test:platform:wsl`

Definition: `.mise/tasks/testing/acceptance-wsl.toml`

```sh
python .mise/scripts/testing/acceptance_wsl.py
```

### `test:redis`

Definition: `.mise/tasks/testing/redis/test.toml`

```sh
mise run test:redis:connection
mise run test:redis:operations
```

### `test:redis:connection`

Definition: `.mise/tasks/testing/redis/connection.toml`

```sh
python .mise/scripts/testing/redis/connection.py
```

### `test:redis:operations`

Definition: `.mise/tasks/testing/redis/operations.toml`

```sh
python .mise/scripts/testing/redis/operations.py
```

### `test:security`

Definition: `.mise/tasks/testing/security.toml`

```sh
python .mise/scripts/testing/security/check.py
```

### `test:unit`

Definition: `.mise/tasks/testing/unit.toml`

```sh
python .mise/scripts/testing/unit.py
```

### `upgrade`

Definition: `.mise/tasks/lifecycle/upgrade.toml`

```sh
python .mise/scripts/lifecycle/operation.py upgrade
```

Serialized steps:

```sh
python .mise/scripts/lifecycle/upgrade.py
```

### `verify`

Definition: `.mise/tasks/lifecycle/verify.toml`

```sh
mise run cluster:verify
mise run database:verify
mise run networking:verify
mise run security:verify
```

## 10. Implementation module map

Every Python implementation file is listed below with its declared functions/classes and direct task entrypoints where present. Consult the actual source for bodies and edge cases.

- `.mise/scripts/backend/__init__.py` — module-level entrypoint / package
- `.mise/scripts/backend/build.py` — module-level entrypoint / package; tasks: `backend:build`
- `.mise/scripts/backend/deploy.py` — module-level entrypoint / package; tasks: `backend:deploy`
- `.mise/scripts/backend/generate.py` — module-level entrypoint / package; tasks: `backend:generate`
- `.mise/scripts/backend/verify.py` — module-level entrypoint / package; tasks: `backend:verify`
- `.mise/scripts/ci/build.py` — `commands`, `main`; tasks: `ci:build`
- `.mise/scripts/ci/checks.py` — `run_checks`, `_run`; tasks: `ci:checks`, `ci:pipeline`
- `.mise/scripts/ci/package.py` — `main`, `_package`; tasks: `ci:package`
- `.mise/scripts/ci/prepare.py` — `main`; tasks: `ci:prepare`
- `.mise/scripts/ci/scan_images.py` — `main`; tasks: `ci:scan-images`
- `.mise/scripts/cluster/__init__.py` — module-level entrypoint / package
- `.mise/scripts/cluster/create.py` — module-level entrypoint / package; tasks: `cluster:create`
- `.mise/scripts/cluster/destroy.py` — module-level entrypoint / package; tasks: `cluster:destroy`
- `.mise/scripts/cluster/start.py` — module-level entrypoint / package; tasks: `cluster:start`
- `.mise/scripts/cluster/stop.py` — module-level entrypoint / package; tasks: `cluster:stop`
- `.mise/scripts/cluster/verify.py` — module-level entrypoint / package; tasks: `cluster:verify`
- `.mise/scripts/common.py` — `run`, `out`, `docker`, `compose`, `kube`, `exists`, `owned`, `owned_kube`, `services`, `deploy`, `db`, `http`
- `.mise/scripts/database/__init__.py` — module-level entrypoint / package
- `.mise/scripts/database/backup.py` — `checksum`, `backup`, `main`; tasks: `database:backup`
- `.mise/scripts/database/create.py` — module-level entrypoint / package; tasks: `database:create`
- `.mise/scripts/database/migrate.py` — module-level entrypoint / package; tasks: `database:migrate`
- `.mise/scripts/database/publication.py` — `publish`, `resolve`
- `.mise/scripts/database/restore.py` — `restore`, `main`; tasks: `database:restore`
- `.mise/scripts/database/seed.py` — module-level entrypoint / package; tasks: `database:seed`
- `.mise/scripts/database/verify.py` — module-level entrypoint / package; tasks: `database:verify`
- `.mise/scripts/docker/__init__.py` — module-level entrypoint / package
- `.mise/scripts/docker/context.py` — module-level entrypoint / package; tasks: `docker:context`
- `.mise/scripts/docker/install.py` — module-level entrypoint / package; tasks: `docker:install`
- `.mise/scripts/docker/start.py` — module-level entrypoint / package; tasks: `docker:start`
- `.mise/scripts/docker/verify.py` — module-level entrypoint / package; tasks: `docker:verify`
- `.mise/scripts/frontend/__init__.py` — module-level entrypoint / package
- `.mise/scripts/frontend/build.py` — module-level entrypoint / package; tasks: `frontend:build`
- `.mise/scripts/frontend/deploy.py` — module-level entrypoint / package; tasks: `frontend:deploy`
- `.mise/scripts/frontend/generate.py` — module-level entrypoint / package; tasks: `frontend:generate`
- `.mise/scripts/frontend/verify.py` — module-level entrypoint / package; tasks: `frontend:verify`
- `.mise/scripts/integrations/__init__.py` — module-level entrypoint / package
- `.mise/scripts/integrations/create.py` — module-level entrypoint / package; tasks: `integrations:create`
- `.mise/scripts/integrations/verify.py` — module-level entrypoint / package; tasks: `integrations:verify`
- `.mise/scripts/lifecycle/__init__.py` — module-level entrypoint / package
- `.mise/scripts/lifecycle/daemon_ownership.py` — `token`, `label_compose`, `verify_resources`
- `.mise/scripts/lifecycle/dev.py` — module-level entrypoint / package; tasks: `dev`
- `.mise/scripts/lifecycle/export.py` — module-level entrypoint / package; tasks: `export`
- `.mise/scripts/lifecycle/kube_identity.py` — `verify_kubeconfig`
- `.mise/scripts/lifecycle/logs.py` — module-level entrypoint / package; tasks: `logs`
- `.mise/scripts/lifecycle/operation.py` — `operation_lock`, `write_state`, `execute`, `main`; tasks: `backup`, `create`, `destroy`, `purge`, `recreate`, `repair`, `restart`, `restore`, `rollback`, `snapshot`, `start`, `stop`, `upgrade`
- `.mise/scripts/lifecycle/ownership.py` — `identity`, `verify`, `record`
- `.mise/scripts/lifecycle/plan.py` — module-level entrypoint / package; tasks: `plan`
- `.mise/scripts/lifecycle/purge.py` — module-level entrypoint / package; tasks: `purge`
- `.mise/scripts/lifecycle/snapshot.py` — `snapshot`; tasks: `snapshot`
- `.mise/scripts/lifecycle/status.py` — `main`; tasks: `status`
- `.mise/scripts/lifecycle/upgrade.py` — module-level entrypoint / package; tasks: `upgrade`
- `.mise/scripts/mobile/__init__.py` — module-level entrypoint / package
- `.mise/scripts/mobile/android/__init__.py` — module-level entrypoint / package
- `.mise/scripts/mobile/android/create.py` — module-level entrypoint / package; tasks: `mobile:android:create`
- `.mise/scripts/mobile/android/install.py` — module-level entrypoint / package; tasks: `mobile:android:install`
- `.mise/scripts/mobile/android/start.py` — module-level entrypoint / package; tasks: `mobile:android:start`
- `.mise/scripts/mobile/android/stop.py` — module-level entrypoint / package; tasks: `mobile:android:stop`
- `.mise/scripts/mobile/android/verify.py` — module-level entrypoint / package; tasks: `mobile:android:verify`
- `.mise/scripts/mobile/ios/__init__.py` — module-level entrypoint / package
- `.mise/scripts/mobile/ios/create.py` — module-level entrypoint / package; tasks: `mobile:ios:create`
- `.mise/scripts/mobile/ios/install.py` — module-level entrypoint / package; tasks: `mobile:ios:install`
- `.mise/scripts/mobile/ios/start.py` — module-level entrypoint / package; tasks: `mobile:ios:start`
- `.mise/scripts/mobile/ios/stop.py` — module-level entrypoint / package; tasks: `mobile:ios:stop`
- `.mise/scripts/mobile/ios/verify.py` — module-level entrypoint / package; tasks: `mobile:ios:verify`
- `.mise/scripts/networking/__init__.py` — module-level entrypoint / package
- `.mise/scripts/networking/configure.py` — module-level entrypoint / package; tasks: `networking:configure`
- `.mise/scripts/networking/dns.py` — module-level entrypoint / package; tasks: `networking:dns`
- `.mise/scripts/networking/ports.py` — module-level entrypoint / package; tasks: `networking:ports`
- `.mise/scripts/project/__init__.py` — module-level entrypoint / package
- `.mise/scripts/project/configuration.py` — `validate_project`
- `.mise/scripts/project/native_tests.py` — `install`
- `.mise/scripts/project/scaffold.py` — `install`, `infrastructure`
- `.mise/scripts/project/setup.py` — `choose`, `write`, `generate`, `main`; tasks: `import`, `setup`
- `.mise/scripts/project/test_selection.py` — `configure`
- `.mise/scripts/quality/__init__.py` — module-level entrypoint / package
- `.mise/scripts/quality/complexity.py` — module-level entrypoint / package; tasks: `quality:complexity`
- `.mise/scripts/quality/format.py` — module-level entrypoint / package; tasks: `quality:format`
- `.mise/scripts/quality/lint.py` — module-level entrypoint / package; tasks: `quality:lint`
- `.mise/scripts/quality/release_verify.py` — module-level entrypoint / package; tasks: `release:verify`
- `.mise/scripts/quality/review.py` — module-level entrypoint / package; tasks: `quality:review`
- `.mise/scripts/quality/typecheck.py` — module-level entrypoint / package; tasks: `quality:typecheck`
- `.mise/scripts/security/__init__.py` — module-level entrypoint / package
- `.mise/scripts/security/certificates.py` — module-level entrypoint / package; tasks: `security:certificates`
- `.mise/scripts/security/container_scan.py` — `main`; tasks: `security:container-scan`
- `.mise/scripts/security/dependencies.py` — `plans`, `main`; tasks: `security:dependencies`
- `.mise/scripts/security/iac_scan.py` — `main`; tasks: `security:iac-scan`
- `.mise/scripts/security/sast.py` — `main`; tasks: `security:sast`
- `.mise/scripts/security/sbom.py` — `main`; tasks: `security:sbom`
- `.mise/scripts/security/secrets.py` — module-level entrypoint / package; tasks: `security:secrets`
- `.mise/scripts/security/secrets_scan.py` — `main`; tasks: `security:secrets-scan`
- `.mise/scripts/security/verify.py` — module-level entrypoint / package; tasks: `security:verify`
- `.mise/scripts/system/__init__.py` — module-level entrypoint / package
- `.mise/scripts/system/detect.py` — module-level entrypoint / package; tasks: `system:detect`
- `.mise/scripts/system/execution.py` — `guidance`, `require_execution`
- `.mise/scripts/system/install.py` — module-level entrypoint / package; tasks: `system:install`
- `.mise/scripts/system/permissions.py` — module-level entrypoint / package; tasks: `system:permissions`
- `.mise/scripts/system/selection.py` — `detect`, `select`, `validate`
- `.mise/scripts/system/validate.py` — module-level entrypoint / package; tasks: `system:validate`
- `.mise/scripts/testing/__init__.py` — module-level entrypoint / package
- `.mise/scripts/testing/acceptance_linux.py` — module-level entrypoint / package; tasks: `test:platform:linux`
- `.mise/scripts/testing/acceptance_macos.py` — module-level entrypoint / package; tasks: `test:platform:macos`
- `.mise/scripts/testing/acceptance_windows.py` — module-level entrypoint / package; tasks: `test:platform:windows`
- `.mise/scripts/testing/acceptance_wsl.py` — module-level entrypoint / package; tasks: `test:platform:wsl`
- `.mise/scripts/testing/backend/__init__.py` — module-level entrypoint / package
- `.mise/scripts/testing/backend/api.py` — module-level entrypoint / package; tasks: `test:backend:api`
- `.mise/scripts/testing/backend/checks.py` — `backend_health`, `backend_api`, `backend_integration`, `backend_unit`, `backend_coverage`
- `.mise/scripts/testing/backend/coverage.py` — module-level entrypoint / package; tasks: `test:backend:coverage`
- `.mise/scripts/testing/backend/health.py` — module-level entrypoint / package; tasks: `test:backend:health`
- `.mise/scripts/testing/backend/integration.py` — module-level entrypoint / package; tasks: `test:backend:integration`
- `.mise/scripts/testing/backend/unit.py` — module-level entrypoint / package; tasks: `test:backend:unit`
- `.mise/scripts/testing/compose/__init__.py` — module-level entrypoint / package
- `.mise/scripts/testing/compose/check.py` — module-level entrypoint / package; tasks: `test:compose`
- `.mise/scripts/testing/compose/checks.py` — `compose_check`
- `.mise/scripts/testing/config.py` — `load`, `selected`, `endpoint`
- `.mise/scripts/testing/coverage.py` — `line_gate`, `main`; tasks: `test:coverage`
- `.mise/scripts/testing/coverage_branch.py` — module-level entrypoint / package; tasks: `test:coverage-branch`
- `.mise/scripts/testing/coverage_critical.py` — module-level entrypoint / package; tasks: `test:coverage-critical`
- `.mise/scripts/testing/coverage_diff.py` — `changed_lines`, `evaluate`, `main`; tasks: `test:coverage-diff`
- `.mise/scripts/testing/coverage_modules.py` — `missing`; tasks: `test:coverage-modules`
- `.mise/scripts/testing/coverage_policy.py` — `evaluate`, `main`
- `.mise/scripts/testing/database/__init__.py` — module-level entrypoint / package
- `.mise/scripts/testing/database/backup.py` — module-level entrypoint / package; tasks: `test:database:backup`
- `.mise/scripts/testing/database/checks.py` — `database_connection`, `database_migrations`, `database_crud`, `database_backup`
- `.mise/scripts/testing/database/connection.py` — module-level entrypoint / package; tasks: `test:database:connection`
- `.mise/scripts/testing/database/crud.py` — module-level entrypoint / package; tasks: `test:database:crud`
- `.mise/scripts/testing/database/migrations.py` — module-level entrypoint / package; tasks: `test:database:migrations`
- `.mise/scripts/testing/docker/__init__.py` — module-level entrypoint / package
- `.mise/scripts/testing/docker/check.py` — module-level entrypoint / package; tasks: `test:docker`
- `.mise/scripts/testing/docker/checks.py` — `docker_check`
- `.mise/scripts/testing/frontend/__init__.py` — module-level entrypoint / package
- `.mise/scripts/testing/frontend/checks.py` — `frontend_integration`, `frontend_unit`, `frontend_coverage`, `frontend_e2e`
- `.mise/scripts/testing/frontend/coverage.py` — module-level entrypoint / package; tasks: `test:frontend:coverage`
- `.mise/scripts/testing/frontend/e2e.py` — module-level entrypoint / package; tasks: `test:frontend:e2e`
- `.mise/scripts/testing/frontend/integration.py` — module-level entrypoint / package; tasks: `test:frontend:integration`
- `.mise/scripts/testing/frontend/unit.py` — module-level entrypoint / package; tasks: `test:frontend:unit`
- `.mise/scripts/testing/helm.py` — module-level entrypoint / package; tasks: `test:helm`
- `.mise/scripts/testing/integration.py` — module-level entrypoint / package; tasks: `test:integration`
- `.mise/scripts/testing/kubernetes.py` — module-level entrypoint / package; tasks: `test:kubernetes`
- `.mise/scripts/testing/mailpit/__init__.py` — module-level entrypoint / package
- `.mise/scripts/testing/mailpit/api.py` — module-level entrypoint / package; tasks: `test:mailpit:api`
- `.mise/scripts/testing/mailpit/checks.py` — `mailpit_api`, `mailpit_smtp`
- `.mise/scripts/testing/mailpit/smtp.py` — module-level entrypoint / package; tasks: `test:mailpit:smtp`
- `.mise/scripts/testing/mobile/__init__.py` — module-level entrypoint / package
- `.mise/scripts/testing/mobile/android.py` — module-level entrypoint / package; tasks: `test:mobile:android`
- `.mise/scripts/testing/mobile/checks.py` — `mobile_unit`, `mobile_coverage`, `mobile_android`, `mobile_ios`, `mobile_connectivity`
- `.mise/scripts/testing/mobile/connectivity.py` — module-level entrypoint / package; tasks: `test:mobile:connectivity`
- `.mise/scripts/testing/mobile/coverage.py` — module-level entrypoint / package; tasks: `test:mobile:coverage`
- `.mise/scripts/testing/mobile/ios.py` — module-level entrypoint / package; tasks: `test:mobile:ios`
- `.mise/scripts/testing/mobile/unit.py` — module-level entrypoint / package; tasks: `test:mobile:unit`
- `.mise/scripts/testing/networking/__init__.py` — module-level entrypoint / package
- `.mise/scripts/testing/networking/check.py` — module-level entrypoint / package; tasks: `test:networking`
- `.mise/scripts/testing/networking/checks.py` — `networking_check`
- `.mise/scripts/testing/platform/__init__.py` — module-level entrypoint / package
- `.mise/scripts/testing/platform/check.py` — module-level entrypoint / package; tasks: `test:platform`
- `.mise/scripts/testing/platform/checks.py` — `platform_check`
- `.mise/scripts/testing/probes.py` — `http`, `backend`, `frontend`, `mail`, `compose_probe`
- `.mise/scripts/testing/redis/__init__.py` — module-level entrypoint / package
- `.mise/scripts/testing/redis/checks.py` — `redis_connection`, `redis_operations`
- `.mise/scripts/testing/redis/connection.py` — module-level entrypoint / package; tasks: `test:redis:connection`
- `.mise/scripts/testing/redis/operations.py` — module-level entrypoint / package; tasks: `test:redis:operations`
- `.mise/scripts/testing/security/__init__.py` — module-level entrypoint / package
- `.mise/scripts/testing/security/check.py` — module-level entrypoint / package; tasks: `test:security`
- `.mise/scripts/testing/security/checks.py` — `security_check`
- `.mise/scripts/testing/service_checks.py` — module-level entrypoint / package
- `.mise/scripts/testing/service_common.py` — `command`, `cfg`, `live`, `exec_service`, `sql`, `native`
- `.mise/scripts/testing/service_runner.py` — `run`
- `.mise/scripts/testing/unit.py` — module-level entrypoint / package; tasks: `test:unit`

## 11. Troubleshooting and maintenance

| Symptom | Action |
|---|---|
| Windows/WSL mismatch | Enter configured distro or generate a separate project for native Windows. Do not bypass execution guard. |
| Docker provider mismatch | Select intended local context manually; remove unintended override variables only after inspection. |
| Missing owner marker or label | Do not adopt unknown resources; inspect and use a fresh unique project name. |
| Kubeconfig mismatch | Inspect owned cluster and regenerate configuration through reviewed local procedure; never substitute a remote context. |
| Failed/interrupted operation | Follow recovery procedure in section 6. |
| Port collision | Select another base port in a new configuration; inspect existing listeners first. |
| Coverage failure | Inspect current XML and missing module report; add real tests rather than lowering thresholds. |
| CI lockfile missing | Generate and review lockfile for selected component, commit it in your own repository. |
| iOS on Windows | Use macOS for native simulator; Windows cannot provide Xcode simulator. |

## 12. Source layout and design contract

```text
.github
.mise
DESIGN-SPECIFICATION.md
README.md
RELEASE-REPORT.md
infrastructure
mise.toml
pyproject.toml
reports
requirements-quality.txt
requirements-test.txt
setup.py
testing.json
tests
```

The full intended design is retained below for traceability. It is a specification, not an implementation claim; where it conflicts with sections 1–11, the source-derived candidate behavior takes precedence.

---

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


## v8.14.1 TOML hotfix

Generated mise tool keys and values are now quoted using JSON string encoding for the current ASCII tool catalog. Generator regression tests parse the root mise.toml for Go, Python and Node configurations and verify the literal govulncheck key. Unit and selection suite: 222 passed. Native mise execution and tool installation remain unverified; previous coverage reports are historical, not rerun for this hotfix. All 18 acceptance gates remain unchanged.

## v8.15 update

# v8.15 candidate
Baseline: v8.14.1. Centralized tool pins in .mise/config/tools.toml; corrected Trivy to 0.77.0 (user reported installed); added diagnostic doctor with safe mismatch handling and correct command guidance. Four new tests. Unit and selection suite: 226 passed; coverage rerun: 226 passed. Python line 748/1727 (43.31%), branch 279/578 (48.27%). Native mise, Docker, Helm, kubectl and cross-platform acceptance not verified. No automatic version resolution or upgrade implemented; other pins unchanged pending compatibility evidence. All 18 gates retained; release blocked. No external publishing.

## v8.16 tool installation checks
Run `mise trust` explicitly, then `mise install`, then `mise run tools:validate` to compare project pins with `.mise/config/tools.toml`. `mise run tools:install` checks the same catalog and invokes native installation and task listing. Custom pins currently require updating both catalog and project configuration; automatic resolution and compatibility validation are not implemented. The generated-project CI smoke job exercises native installation on Windows, macOS and Linux; it has not yet been run. WSL remains a separate acceptance requirement. For WSL projects, run the suggested `wsl.exe` command from PowerShell, not Git Bash; a configured distribution must match before create.

## v8.17 — Service registry foundation

- Added versioned, read-only `services.json` planning with legacy `project.json` projection. Multiple named instances, dependency ordering, cycle detection, adapter lookup and host port collision checks are supported.
- Added ten metadata-only adapter descriptors under `adapters/<type>/<name>/adapter.toml`; discovery does not execute adapter code. Generated projects receive the descriptors.
- New task `mise run service:plan` prints JSON with `mode: preview-only`, service definitions and dependency order. Optional `services.json` uses `{"schema_version":1,"services":{"api":{"type":"backend","adapter":"go","depends_on":["db"]},"db":{"type":"database","adapter":"postgres"}}}`. Existing project configuration remains unchanged. Do not use the preview as a deployment configuration: create/dev still use the legacy generator.
- Unit and selection coverage run: 247 passed; line 45.94%, branch 50.63%, critical safety 78.95%. Full-suite execution timed out; see log. Native mise and live runtime acceptance remain unverified. All 18 acceptance criteria remain mandatory; no new gate claimed passed.
- Next: adapter contract capabilities, transactional service addition/removal, rendering Compose/Helm resources, per-service lifecycle, trust policy and community contribution tests. No external publishing.

## v8.18 — desired service configuration and container preview

- `mise run service:list` lists desired definitions; `mise run service:add -- --type database --provider postgres --name analytics --port 15432` adds a named instance; `mise run service:remove -- analytics` removes its definition only. `--depends-on NAME` is repeatable. Changes are validated and atomically written under the lifecycle lock. Legacy project.json is projected on first edit. No running resources or data are changed.
- `mise run service:render` prints standalone Compose and raw Kubernetes JSON previews for declarative container adapters (PostgreSQL, Redis, Mailpit). Backend/frontend/mobile descriptors lack container contracts and cause an explicit failure. The preview is not safe to apply as a managed deployment: ownership, health/readiness, Kubernetes host exposure, Helm integration, secret handling and reconciliation remain pending. PostgreSQL example uses local-only development credentials. Existing lifecycle still uses legacy generated resources; editing services.json does not change those resources.
- CI packaging now rejects missing or empty DEVELOPMENT-PROGRESS.md or DEVELOPMENT-PLATFORM-GUIDE.md in committed archives. Generated projects already copy both documents.
- Verified: 259 unit and selection tests passed; line 48.08%, branch 52.85%, existing critical safety policy 78.95%. Full suite timed out; no full-suite pass claimed. Native mise, Docker, Helm and kubectl unavailable. Changed-code coverage unverified (no original Git history). All 18 acceptance criteria retained; no new gate certified. Next: adapter contract completeness, safe deployment reconciliation, per-service lifecycle and reliable tool installation. No external publishing.

## v8.19 runner preparation
Added manual private-main runner workflow, three mise validation profiles and JSON step outcomes. See RUNNER-SETUP.md. Native runner execution and live acceptance pending.


### Windows portability fixes — 2026-12-10

CI run 48533059882 reported two Windows unit failures: backup fsync on a read-only descriptor and native path separators in coverage inventory. The backup now opens the validated temporary archive in read/write binary mode for fsync before publication; inventory paths use POSIX separators on every host. Existing regression tests cover both behaviors. Fresh Windows and WSL validation is pending; no acceptance gate is claimed passed by this change.


### Dedicated WSL runners
Trusted validation uses parallel quality and integration matrix jobs with dedicated labels `quality` and `integration`. Both require `wsl2,dev-platform`. Integration executes `ci:local:integration` (install, prepare, build, image scan, integration tests). Source-only checkout does not provision a live project; live acceptance remains pending. Separate workspaces are required; shared Docker resources must be isolated before live provisioning. Fresh CI evidence pending.
