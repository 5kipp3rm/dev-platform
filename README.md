# Modular development platform v4
Install current mise, then `mise trust`, `mise install`, `mise run setup`. Enter generated project, trust it, run `mise run bootstrap`, `mise run create`, `mise run dev`.
All task definitions are TOML fragments; ordered run arrays are the orchestration. Python scripts implement individual operations. Helm values and k3d/Compose configuration are generated from selections. The reference catalog remains Go/Python/Node, React/Vue/vanilla, Expo, PostgreSQL/Redis/Mailpit.
Limitations: mobile SDK installation and emulator creation are not automated (create lists devices); mobile connectivity not tested. TLS task explicitly fails. Debug is watcher only; rollback restores latest database dump only. Backup latest.dump is overwritten; snapshot copies it. Restore replaces objects and should be run only on disposable data. Ownership marker is basic, no lifecycle lock. Docker runtime and mise discovery not tested here. Tilt renders the same objects as Helm and can conflict with Helm ownership; use only for disposable development and stop Tilt before lifecycle changes. No production data. Windows npm invocation may need npm.cmd; WSL mobile host bridging is not implemented. Setup generates a new directory, not an existing repository migration.

## v5 platform selection
The wizard selects execution environment and container runtime before application stack. Windows/WSL may generate either target; execute lifecycle tasks inside the selected environment. macOS offers Docker Desktop or Colima. Linux/WSL native Docker Engine requires manual installation if missing. WSL Docker Desktop requires host installation and distro integration. No automatic Docker context switching. Mobile-only projects use runtime none. Imported configurations must specify execution and container_runtime explicitly.

Example configuration: {"name":"demo","execution":"wsl","container_runtime":"docker-desktop-wsl","runtime":"k3d","backend":"go","frontend":"react","mobile":"android","database":"postgres","redis":true,"mail":false,"port":18080}.

Validation: platform compatibility unit tests and syntax checks only; actual Docker startup, mise, Helm and emulator execution remain unverified. Existing v4 limitations remain. Do not use with valuable data.

## v6 initial service testing implementation

Run `python setup.py` (mise must already be installed), or `mise run setup`. Generated projects inherit testing.json, requirements-test.txt, pyproject.toml and tests. Run `mise run test:install` before tests. `mise run test:unit` is offline; `mise run test:coverage` enforces the configurable combined line/branch threshold (85% default) for the new service configuration and probe modules only, not the entire platform. `mise run test:integration` requires an already running Compose project. Backend checks JSON health, frontend checks HTML, Mailpit checks message-list API, PostgreSQL runs SELECT 1, Redis checks PONG. Unselected services are skipped. No project or non-Compose runtime produces explicit skips, not runtime acceptance. Reports are in reports/ (JUnit and coverage XML). Full Helm charts and Kubernetes templates are unavailable; existing generic scaffold is retained but not validated. Mobile device tests, application-native unit tests, code review, changed-code coverage and full platform coverage remain outside this increment. Root bootstrap does not install mise automatically. No live Docker or cross-platform validation performed.

## v7 independent test tasks
Run `mise run test:install` first. Generated projects expose selected `test:backend:*`, `test:frontend:*`, `test:database:*`, `test:redis:*`, `test:mailpit:*`, `test:mobile:*` and Compose/platform checks. Each leaf has a TOML file, Python entry point and pytest file. Reports are in reports/<service>/. Native scaffold tests cover starter logic only; frontend/mobile Node tests do not measure rendered UI. Install frontend npm dependencies and Playwright browser before browser tests. Live tests require an owned running Compose environment. PostgreSQL migration and restore probes use disposable databases; Redis uses a unique expiring key. SMTP sends a synthetic message to local Mailpit. Mobile device connectivity intentionally fails until an in-app adapter exists. Android/iOS tasks check device availability only. Full Helm/Kubernetes tests are unavailable. Review checks Python syntax and conflict markers only; changed coverage checks Python XML only, not other languages. Quality gate is partial; CI runs platform tests only. No live Docker, mise, browser or mobile execution was verified here. Existing lifecycle limitations remain. Coverage 97.22% applies only to original config/probes modules. Native starter unit tests were exercised for Go, Python, Node and frontend/mobile shared logic. Do not interpret this as complete platform coverage.

## v7.1 execution mismatch regression fix
Status now reports unconfigured/unprovisioned projects and refuses to contact Docker from a mismatched execution environment. On Windows with a WSL project, enter the selected distribution and run `mise run status` there. No automatic runtime switching is performed. The optional `wsl_distribution` configuration field selects a distribution in the diagnostic command; otherwise WSL uses its default distribution. Eight regression cases cover the execution guard and status behavior with mocked host/runtime. This is a targeted fix, not completion of the platform; live Windows/WSL, Docker, mobile and full Helm/Kubernetes validation remain outstanding.

## v8 development candidate
See RELEASE-REPORT.md for actual validation, failed gates and blockers; DESIGN-SPECIFICATION.md is the target contract, not a claim of implementation. Generate using `python setup.py --config config.json --output new-project` or interactive `python setup.py`. Install mise separately before provisioning. Do not overwrite an existing project or use valuable data. New quality and security commands require separately installed tools. Full coverage gates currently fail; this archive is not an accepted release.

## v8.1 candidate changes
Configuration is validated before project directory creation. Boolean fields must be JSON booleans; ports must be integers; empty projects and incompatible integrations are rejected. Changed-code coverage includes untracked Python source and rejects unsupported application languages instead of silently ignoring them. See RELEASE-REPORT.md for current failed release gates.

## v8.2 candidate update
Backup and restore now expose independently testable functions with unique temporary dump files, streaming SHA-256 checksums and validation before replacing the latest dump. Eight new regression tests use mocked database commands. See RELEASE-REPORT.md for measured coverage and unresolved safety gaps. Live PostgreSQL acceptance and concurrent lifecycle locking are still required.

### v8.3 backup publication
New backups use immutable numbered dump files and an atomically replaced `latest.json` reference. Use the platform restore task; do not assume `latest.dump` is current. Legacy backups remain readable. See RELEASE-REPORT.md for limitations.

## v8.4 lifecycle serialization
Public lifecycle tasks use `.mise/scripts/lifecycle/operation.py` and ordered steps in their own TOML files. `.local/operation.lock` is held for the operation; `.local/operation.json` records state. Never delete the lock file while a process may hold it. If state remains `running` after a crash, inspect actual resources and ensure all child processes have stopped before manually reconciling the state. Internal tasks bypass this guard; do not run them concurrently. Windows and WSL shared-filesystem locking are not yet validated. See RELEASE-REPORT.md.

## v8.5: Mise-owned CI/CD

GitHub Actions installs mise and invokes `mise run ci:pipeline` (quality, coverage, review, security, build, image scanning). `mise run ci:release` additionally requires the existing release verification gate before packaging tracked source. No registry push or deployment is performed. Generated projects add selected native unit and coverage tasks to CI checks. `CI_DIFF_BASE` sets the comparison revision; use a valid Git revision locally. The independent checks aggregate failures in `reports/ci/checks.json`; pipeline stages aggregate in `reports/ci/pipeline.json`. The release gate intentionally remains blocked until live acceptance evidence can be verified. Mobile build is an Expo export, not a signed native binary, and requires a lockfile. Scanner installation and workflow execution have not been verified. Existing dependency scanning covers Python test requirements only; application dependency scanning, image publishing, signing, deployment and live acceptance remain outstanding.

## v8.6: application dependency audits

For each selected JavaScript component, run `npm install --package-lock-only` in its directory and commit the lockfile before CI. `mise run ci:prepare` uses `npm ci` and rejects missing locks. `mise run security:dependencies` audits platform Python dependencies and selected applications, writing individual JSON reports and an aggregate summary under `reports/security/`. Go uses govulncheck; Python uses pip-audit; JavaScript uses npm audit with high severity threshold. Scanner failures block CI. Actual scanner and mise execution remain unverified. See RELEASE-REPORT.md.

### v8.7 CI evidence hardening

`mise run test:coverage` collects branch-enabled coverage but enforces the independent line threshold from testing.json. Separate branch and critical tasks enforce their own thresholds. Critical scope now includes backup, publication and snapshot. CI check aggregation records timeout as 124 and missing executable as 127, and publishes results after each check. `mise run ci:package` packages a resolved Git commit and writes `reports/release/source.json` with its SHA-256; consumers must reject archives without a matching manifest. See RELEASE-REPORT.md for verified results and limitations.

### Local ownership marker (v8.8)

The `.local/owned` marker now binds the resolved checkout path, project name,
container runtime and orchestration runtime. Existing empty markers are rejected.
Do not delete or recreate a marker to adopt existing resources: inspect the daemon
and back up data first. A reviewed migration procedure is still required. This
local check does not establish daemon-side resource identity or prevent another
checkout from racing to claim a name. CI check and pipeline reports use separate
nonblocking locks; this does not serialize unrelated direct tasks.

### Resource ownership (candidate)
Generated Compose services, default network and named volumes carry an `io.dev-platform.owner` label derived from the checkout and runtime identity. Lifecycle ownership checks inspect matching daemon resources and refuse unlabeled or mismatched resources. Generated k3d configurations request the same label on nodes; live k3d schema and node-label propagation still require acceptance testing. Existing unlabeled environments are not automatically adopted: inspect and back up resources before migration or reprovisioning. Moving a checkout changes its identity. These checks are not a distributed lock, do not authenticate labels, and do not validate Kubernetes API identity or k3d networks/volumes. Do not use them as proof of complete isolation.

### Recovering an interrupted lifecycle operation

A failed serialized operation blocks subsequent normal lifecycle mutations. Inspect
its logs, local operation state and actual owned resources before invoking
`mise run repair`. Repair is an explicit reconciliation attempt, not a rollback;
it can run provisioning and migration steps. Back up data before repair.
A state of `running` after the operation process exits (including interruption)
requires manual investigation: verify no child process is still running and
inspect resource ownership and partial changes before manually recovering the
state. Do not delete the lock file or reset the state while work is active.

## v8.14.1 TOML hotfix

Generated mise tool keys and values are now quoted using JSON string encoding for the current ASCII tool catalog. Generator regression tests parse the root mise.toml for Go, Python and Node configurations and verify the literal govulncheck key. Unit and selection suite: 222 passed. Native mise execution and tool installation remain unverified; previous coverage reports are historical, not rerun for this hotfix. All 18 acceptance gates remain unchanged.

## v8.15 tool configuration

Tool pins are maintained in `.mise/config/tools.toml`; generated projects receive the selected pins. `mise run doctor` reports independent checks and refuses Docker access in the wrong shell. Run it inside the configured WSL distribution if selected.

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
