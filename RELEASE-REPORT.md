# v8.16 candidate
Baseline: actual v8.15 archive. Added catalog drift validation and native installation tasks, generated-project CI smoke matrix (Windows/macOS/Linux), WSL distribution validation and PowerShell handoff guidance, and inclusion of both documentation files in generated projects. Eight new regression cases. Full pytest: 235 passed, 31 skipped (26.32s); unit/selection coverage: 234 passed (12.81s), 777/1783 lines (43.58%), 286/590 branches (48.47%), critical 78.95%. Native mise, Docker, Helm, kubectl and live CI not available; no version upgrades or automatic resolution verified. WSL CI still missing. Existing 18 gates retained; release blocked. No external publishing.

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
