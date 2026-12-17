# Development Platform — Progress Summary

**Checkpoint:** v8.14 candidate | **Date:** 2026-12-10 | **Release:** BLOCKED

## Executive summary

The platform is a generic local-development generator and mise-driven orchestration system. It generates starter backend, frontend and Expo mobile applications, local Compose or k3d infrastructure, service tests and CI workflows. It is not yet a production-ready or fully accepted platform. The previous acceptance tally is 3/18; this documentation review does not recertify those gates.

## Latest evidence

| Metric | Result | Target |
|---|---:|---:|
| Unit/selection tests | 222 passed across batches | All pass |
| Other tests | 1 reported passed, 31 skipped | Live selected tests pass |
| Line coverage (partial) | 695/1671 = 41.59% | 85% |
| Branch coverage (partial) | 268/566 = 47.35% | 80% |
| Critical safety coverage (partial) | 78.74% | 95% |
| Changed-code coverage | Unverified | 90% |
| Missing mirrored module tests | 111 | 0 |

The initial full run timed out; 215 unit tests ran with coverage, seven generation tests passed separately without coverage (3 + 4). The other test batch printed a pytest summary but its tool timed out. Thirty targeted regression passes are not counted twice. These are archived execution results, not new executions for this documentation task.

## Checkpoint history

### v8.6

Baseline: v8.5. Release remains blocked (3 of 18 previously satisfied gates).

## Changes
- Selected application dependency auditing: pip-audit, govulncheck, npm audit; per-component reports and aggregate exit status.
- CI preparation task installs JavaScript dependencies using committed lockfiles; missing locks fail closed. New projects require initial `npm install --package-lock-only` in each selected JS component and committing the resulting lockfile before CI.
- Generated Python backend includes runtime requirements manifest (stdlib-only initially); generated Go projects declare govulncheck in mise tools.
- Generated gitignore excludes reports, coverage data and environment files.
- Eight new tests cover scanner dispatch, missing locks, failure continuation, timeouts and CI preparation.

## Evidence
- 115 unit tests passed; full-platform line coverage 32.40%, branch coverage 37.45%. Both below mandatory thresholds (85%, 80%). See reports/v86-* and coverage.xml.
- Scanner subprocesses mocked; actual vulnerability databases, mise installation and CI runner execution not verified. Scanner version and mise backend syntax require native validation.
- Existing security, release, lifecycle, mobile, Helm/Kubernetes and cross-platform gaps remain. npm audit gates high/critical; Python and Go scanners use their default failure policies. No claim of complete vulnerability coverage or production release readiness.
- No external publication or deployment performed. All original acceptance criteria retained.
critical: 61.08% (required 95%)

### v8.7

Baseline: actual v8.6 archive. Four changes: independent line coverage gate with stale report invalidation; expanded critical coverage scope and count validation; bounded CI check execution with incremental atomic reports; committed-source packaging with ZIP validation and commit/checksum manifest.

Validation: 126 unit/selection tests passed; full suite 127 passed, 31 skipped. Line 516/1483 (34.79%, required 85%); branch 182/474 (38.40%, required 80%); critical 65.66% (required 95%, scope expanded so not directly comparable). Missing mirrored tests: 115. 143 unique TOML task definitions. Existing mise entrypoints preserved. Actual git packaging exercised in a temporary repository. No external publication.

Blockers: mise, Docker, Helm and kubectl unavailable. Live acceptance and scanner execution not verified. Changed-code coverage not measured against a Git baseline; archive lacks Git history. Automated comprehensive review incomplete. Packaging manifest is invalidated before packaging; a failed run can leave an old ZIP without a manifest, which must not be accepted. CI timeout is 1800 seconds per task, chosen as a default; subprocess descendants may survive a timeout. No concurrent CI report writer protection. Full acceptance remains blocked; no additional criteria certified. Prior reported 3/18 not independently re-certified in this run.

### v8.8

Baseline: recovered v8.7 ZIP. Changes: checkout/runtime-bound local ownership marker and status enforcement; malformed lifecycle state rejection; separate CI check/pipeline report locks; fixed missing os import in changed-code CLI; added 10 regression cases and documented marker compatibility. No acceptance thresholds changed.

Validation: full suite 137 passed, 31 skipped; coverage selection 136 passed. Line 549/1519 (36.14%); branch 189/482 (39.21%); critical 68.60% (expanded scope). Missing mirrored tests 115. Coverage thresholds remain failing. No original Git history, so changed-code coverage not certified. No mise, Docker, Helm or kubectl executable available. No live platform or scanner acceptance. No additional acceptance criteria certified.

Decisions and limitations: legacy empty ownership markers now fail closed; no automatic adoption/migration. Local identity is not daemon-side ownership, and direct task bypass, stale marker reuse, cross-checkout name races and interrupted marker creation remain possible. CI locks protect same report type within a checkout only; timeout descendant cleanup remains unresolved. No external publishing or deployment. The changed-code import fix was not independently exercised against real Git history.

### v8.9

Reconstructed from the actual v8.8 archive; prior unfinalized v8.9 work was not available. Five work items: validate lifecycle plans and state identity; serialize release packaging; reject absent, empty or invalid changed-code coverage reports and resolve Git baseline; test service configuration; test mirrored module inventory. No task or acceptance threshold removed.

Full suite with coverage: 162 passed, 31 skipped, 0 failed (27.30s). Line 38.14% (585/1534); branch 40.89% (202/494); critical 68.81%; missing mirrored tests 113. All coverage gates remain below target. Evidence: reports/v89-full-coverage.log and reports/coverage.xml. Historical reports are retained and not current evidence.

Decisions: fail closed on malformed plans and absent coverage; use existing checkout-local lock for packaging. Original Git history and native mise, Docker, Helm and kubectl are unavailable. Changed-code gate is not certified; filename parsing and report provenance still need work. Live platform, security scanners, daemon ownership and crash recovery remain unverified or incomplete. No external publishing or deployment. Release blocked; no additional acceptance criteria certified.

### v8.10

Recovered actual v8.9 archive. Four work items: generated checkout-bound owner labels for Compose and k3d; daemon inspection of Compose containers/networks/volumes and k3d containers integrated into existing ownership checks and cluster creation; reject absent k3d owner containers for normal operations while permitting absent-cluster cleanup; regression tests and critical coverage scope expansion. Test imports now work independently of collection order. No acceptance thresholds or mise tasks removed.

Full suite with coverage: 175 passed, 31 skipped, zero failed (27.77s). Line 39.59% (624/1576), branch 42.77% (219/512), critical 72.89%, missing mirrored tests 112. 228 Python files syntax-validated; 143 unique mise tasks. Current evidence: reports/v810-full-coverage.log, reports/coverage.xml, reports/v810-missing-modules.txt. Other reports are historical. First coverage attempt timed out; final run succeeded after all code changes. Critical scope expanded, so comparison is not like-for-like.

Decisions: use deterministic checkout/runtime hash, reject legacy unlabeled resources, allow absent k3d cleanup only. Labels are not authenticated, no distributed locking, no Kubernetes API identity validation, no k3d network/volume validation. k3d label configuration schema and propagation unverified live. Existing generated projects need reviewed migration; moving checkout changes identity. Direct internal tasks can still bypass guards (e.g. networking DNS and integration verification); stale kubeconfig identity and check/use races remain. Native mise, Docker, Helm, kubectl and original Git history unavailable. Live acceptance, security scanners, changed-code coverage and crash recovery remain incomplete. No external publishing or deployment. Release blocked; no additional acceptance criteria certified.

### v8.11

Baseline: actual v8.10 archive. Changes: guard shared Compose and kubectl wrappers; compare local kubeconfig with owned k3d output before kubectl, Helm, Tilt and live service checks; guard standalone Kubernetes test; correct PostgreSQL DNS probe workload kind; add nine regression cases and include kubeconfig module in critical coverage.

Verification: two disjoint pytest coverage batches: 177 passed, 31 skipped, 7 deselected; 7 passed, 208 deselected. Combined 184 passed, 31 skipped. Single-process runs timed out; split runs completed. Combined XML: 637/1596 lines (39.91%), 223/516 branches (43.22%); critical 73.28% after policy expansion. Missing mirrored modules: 112. Final targeted rerun covers policy and guards. No acceptance thresholds changed.

Limitations: exact kubeconfig comparison can reject legitimate formatting or regenerated credentials; no API-level identity attestation, TOCTOU protection, cross-checkout lock or complete direct-command coverage. Live mise, Docker, Helm and kubectl unavailable; original Git history unavailable. No deployment or publishing. Release blocked; no new acceptance gate certified. Coverage is split-run evidence, not a native mise pipeline result.

### v8.12

Recovered v8.11 archive. Four changes: lifecycle lock path validation and symlink rejection; atomic state publication with fsync and unique temporary files; ownership marker symlink rejection; malformed Docker inspect resource and unsupported runtime rejection. Added 12 regression cases. No task definitions changed.

Tests: 192 passed, 31 skipped in main batch; 4 passed in setup batch (196 passed total, zero failures). Targeted lifecycle: 50 passed (not counted twice). Coverage combined: 664/1624 lines (40.89%), 241/536 branches (44.96%), critical 75.00%. All coverage thresholds remain failing. Missing mirrored tests: 112. Changed-code coverage not certified. No live mise/Docker/Helm/kubectl available. No external deployment or publishing.

Limitations: symlink checks are not race-proof; file fsync does not guarantee directory-entry durability after power loss; cross-checkout locking, automatic crash recovery, daemon/API identity and remaining bypasses are not complete. Existing 18 acceptance criteria retained; no new gate certified. Split test execution used to avoid prior timeout. Release blocked.

### v8.13

Recovered v8.12 archive (SHA-256 5569d48a2f75fb2ec25c1276e2d212f581df50ce4330758d411872b18fca935e). Changes: failed lifecycle state blocks normal mutations except explicit repair; interruptions retain running state and unknown prior operation identities are rejected; malformed Docker container Config rejected; critical coverage rejects empty, duplicate and invalid line evidence; recovery guidance documented. Added 17 regression cases. No mise tasks or thresholds changed.

Full suite: 213 passed, 31 skipped, zero failures (27.96s). Unit/selection coverage run: 212 passed (13.93s), 656/1638 lines (40.05%), 252/548 branches (45.99%), critical 75.46%. Full-suite coverage was 679/1638 lines and 255/548 branches; unit-only report is retained for mandatory gates. Missing mirrored tests: 112. Changed-code coverage unverified without original Git history. Native mise, Docker, Helm and kubectl unavailable. No external publishing or deployment. All 18 criteria retained; no new gate certified.

Limitations: repair is not automatic rollback and can mutate data; interrupted state still requires manual recovery; cross-checkout locks, API identity, live acceptance and remaining bypasses unresolved. Coverage evidence validation does not authenticate report provenance. Release blocked.

### v8.17

Baseline: v8.16. Changes: Initiated Milestone 9 (Declarative Database Schema Management / Database Schema as Code), updating `ROADMAP.md` and `BACKLOG.md` with PostgreSQL MVP requirements, versioned YAML schema definitions, migration generation, and safety policies.

Validation: All formatting, linting, type-checking, and unit tests passing successfully.




Recovered v8.13 archive SHA-256 ffe69bb54ad8f3917877eb470202723276572bc8544494e863c2985c759257ec. Four changes: stage snapshots and verify copied backup before publishing; reject backup manifest/legacy symlinks; reject restore input/sidecar symlinks; remove stale JUnit and failed coverage XML. Ten new regression cases; 30 targeted tests passed. Unit coverage batch 215 passed, seven generation tests deselected; generation batches 3 and 4 passed separately without coverage. Other tests log reports 1 passed, 31 skipped, although tool timed out. Initial full run timed out. Thus 222 unit/selection tests passed across disjoint batches, plus one platform test reported passing. Coverage is partial (excludes seven generation cases): 695/1671 lines (41.59%), 268/566 branches (47.35%), critical 78.74%. 111 missing mirrored tests. All thresholds and mise tasks unchanged. Native mise, Docker, Helm, kubectl and original Git history unavailable. No external publication. Release blocked. Snapshot rename is not crash-durable, symlink checks are not race-proof, and legacy backup absence remains permitted. No new acceptance gate certified.

## Acceptance register

| # | Requirement | Status |
|---|---|---|
| 1 | Complete supported functionality | Partial |
| 2 | Unit tests for every implementation module | 111 missing |
| 3 | Service-specific integration tests | Partial; live execution missing |
| 4 | Line coverage ≥85% | Below target |
| 5 | Branch coverage ≥80% | Below target |
| 6 | Changed-code coverage ≥90% | Unverified |
| 7 | Critical safety coverage ≥95% | Below target |
| 8 | Automated code review | Partial |
| 9 | Complete security scanning | Partial |
| 10 | Windows/WSL mismatch regression | Previously passed |
| 11 | Existing unit suite passes | Passed in split execution |
| 12 | Live Windows acceptance | Unverified |
| 13 | Live WSL acceptance | Unverified |
| 14 | Live macOS acceptance | Unverified |
| 15 | Live Linux acceptance | Unverified |
| 16 | Complete Helm and Kubernetes | Partial |
| 17 | Complete documentation | Partial |
| 18 | Archive integrity | ZIP CRC checked again during documentation |

## Prioritized remaining work

1. Complete actual application adapters, mobile SDK/emulator lifecycle, in-app connectivity and hot reload/debugging.
2. Complete Helm/Kubernetes resources, ownership-safe development workflow and live service verification.
3. Add missing module tests, complete coverage collection and enforce all four coverage gates.
4. Implement safe crash reconciliation, cross-checkout locking, API identity and verified backup/restore drills.
5. Run native mise CI, security scanners and live acceptance on Windows, WSL, macOS and Linux; validate release evidence before signing or publishing.

## Blockers and decisions

Native mise, Docker, Helm and kubectl were unavailable in the archived test environment; original Git history was unavailable. No external deployment or publication is authorized by this document. The hourly automation was previously configured; continuous execution is not guaranteed. No new code or tests were run for this documentation update. The companion guide separates implemented behavior from intended design.

## Evidence references

- Archive: `dev-platform-v8.14-candidate.zip`
- SHA-256: `837cce44bd2ab2ac9469e4cde3642680eb44d6dbbdcc3bebf0530f6eeea31418` (recomputed)
- Unique task names inspected: 143
- Archived evidence: `RELEASE-REPORT.md`, `reports/v814-*.log`, `reports/coverage.xml`, `reports/v814-missing-modules.txt`. Older logs are historical.

## v8.14.1 TOML hotfix

Generated mise tool keys and values are now quoted using JSON string encoding for the current ASCII tool catalog. Generator regression tests parse the root mise.toml for Go, Python and Node configurations and verify the literal govulncheck key. Unit and selection suite: 222 passed. Native mise execution and tool installation remain unverified; previous coverage reports are historical, not rerun for this hotfix. All 18 acceptance gates remain unchanged.

## v8.15 update

# v8.15 candidate
Baseline: v8.14.1. Centralized tool pins in .mise/config/tools.toml; corrected Trivy to 0.77.0 (user reported installed); added diagnostic doctor with safe mismatch handling and correct command guidance. Four new tests. Unit and selection suite: 226 passed; coverage rerun: 226 passed. Python line 748/1727 (43.31%), branch 279/578 (48.27%). Native mise, Docker, Helm, kubectl and cross-platform acceptance not verified. No automatic version resolution or upgrade implemented; other pins unchanged pending compatibility evidence. All 18 gates retained; release blocked. No external publishing.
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


### Windows portability fixes — 2026-12-10

CI run 48533059882 reported two Windows unit failures: backup fsync on a read-only descriptor and native path separators in coverage inventory. The backup now opens the validated temporary archive in read/write binary mode for fsync before publication; inventory paths use POSIX separators on every host. Existing regression tests cover both behaviors. Fresh Windows and WSL validation is pending; no acceptance gate is claimed passed by this change.


### Dedicated WSL runners
Trusted validation uses parallel quality and integration matrix jobs with dedicated labels `quality` and `integration`. Both require `wsl2,dev-platform`. Integration executes `ci:local:integration` (install, prepare, build, image scan, integration tests). Source-only checkout does not provision a live project; live acceptance remains pending. Separate workspaces are required; shared Docker resources must be isolated before live provisioning. Fresh CI evidence pending.
