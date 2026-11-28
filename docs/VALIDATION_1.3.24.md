# VAOS 1.3.24 validation and release gates

Date: **29 November 2026, Asia/Kolkata**. This record separates measured results
from deployment-specific acceptance. It is not a penetration-test certification,
proof that software has no defects, or a claim about untested hardware.

## Local results

| Gate | Evidence/result |
| --- | --- |
| Python functionality/security/contracts | 445 tests passed in 36.858 seconds; isolated temporary databases and synthetic assets. |
| JavaScript behavior | 32 tests passed, none failed or skipped. |
| Official MCP SDK host | Two real stdio-host tests passed, including permission denial, human-approval retry, exact-body matching, replay protection, tool discovery and resource/health access. |
| Browser workflow | 13 pages; navigation, creator links, keyboard focus, MCP Settings approval/revocation and mobile overflow checks passed. |
| Accessibility/responsive | Repeatable axe WCAG 2 A/AA + 2.1 AA checks across 13 pages × dark/light × 1440/390px. Final gate requires no reported violation, page overflow or JavaScript error. The integrated local run passed all 52 cases and checked 138 local links. The machine-readable report is also attached by CI. |
| Python dependency advisories | `pip-audit` examined 83 installed packages and reported zero known vulnerabilities at audit time. This is not an OS/container image scan. |
| Browser tooling advisories | `npm audit` reported zero vulnerabilities for the pinned audit dependency tree. |
| CLI packaging | Built wheel and source distribution; installed the wheel in a separate tools environment; `vaos --help` passed. |
| Bounded API concurrency | 40 requests, concurrency 4, zero errors; p50 12.8ms, p95 24.3ms, max 46.9ms. Empty isolated database on a host with existing training; not a production capacity claim. |
| Syntax/source closure | Python compilation, shell syntax, JavaScript behavior and container import-closure tests. Docker copies newly required local modules. |
| Documentation links | Relative Markdown targets checked across README and docs; all must exist in the release tree. Historical records remain dated. |
| Public links | Documentation and configured UI links checked with TLS-validated requests. LinkedIn returns 999 to automated clients; its configured creator profile remains unchanged, with reachability unverified. |
| Active installation | Read-only VAOS MCP health returned `ok`, running version 1.3.11. The source release is 1.3.24; no active training was interrupted or restarted. |

## Browser and usability scope

Routes: Control room, Settings, Detection, ML Training, Training activity,
Dataset preparation, Video review, Project bundles, Statistics/observability,
Tracking, About, Hardware and API Explorer. Fifteen additional interactive acceptance checks passed, covering login/logout,
three-card/two-column training layouts, all batch slider values, mobile stacking,
class-distribution and zoom navigation, invalid storage limits, range previews,
collapsed sections, Hardware modal lifecycle and legacy Detection redirects.
The fixture contains three synthetic samples in an isolated temporary database. Desktop and mobile layout checks supplement component tests;
keyboard interaction, modal behavior, permission feedback and empty/error states
are tested where the isolated environment can provide them.

The browser runs headlessly with GPU acceleration disabled. No test starts real
GPU training or uses the user's samples. The browser audit is automated
accessibility evidence, not a substitute for user research or a complete screen
reader evaluation.

## Functionality and security contracts

The Python suite includes authentication/session revocation, API capability
policy, sensitive-read restrictions, deletion controls, MCP approval bindings,
SSRF/redirect and TLS behavior, upload limits, XML entity rejection, signed and
bounded project bundles, dataset validation, storage constraints, stale preview
rejection, verified transfer/copy-failure retention, active-training exclusion,
Daksh orchestration, scheduling, training resume and telemetry normalization.
Failure injection verifies audit/state atomicity and bounded recovery behavior.

Release regressions cover the worker parent-identity failure and advancing/resetting
batch callbacks without relying on the unavailable Ultralytics `batch_i` field.
No historical failed job is silently retried by this release process.

## GitHub promotion gates

The release is published as stable only after the source candidate's GitHub
workflow succeeds. Required jobs:

1. Python functionality/security/API tests on Ubuntu, Windows and macOS Intel.
2. Official MCP SDK host tests on all three operating systems, plus an OSV audit
   of the resolved MCP environment on Ubuntu.
3. Production CPU-container build and isolated admin/camera health/security smoke.
4. Browser workflow and the 52-case accessibility/links audit on Ubuntu Chromium.

These are eight jobs in total. Workflow results and run URLs are recorded in the
GitHub release notes. The final tag points to the tested source. `main` preserves
both previous branch histories; private runtime data and the active training
checkpoint are excluded from release changes. The wiki has its own Git repository
and is updated after successful source promotion.

## Reproduction

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -q
node --test tests/*.js
python -m pip install -r requirements-mcp.txt
python -m unittest discover -s tests -p 'test_mcp_stdio_host.py' -v
python -m pip install -r requirements-ui-test.txt
python -m playwright install --with-deps chromium
npm ci --prefix tools/browser-audit --ignore-scripts
VAOS_RUN_ACCESSIBILITY=1 python tools/ci_ui_smoke.py
bash tools/ci_container_smoke.sh
```

The UI script creates disposable data directories and services, then stops only
its own processes. On macOS with an existing Chrome install, set
`VAOS_UI_BROWSER_EXECUTABLE` to its executable path. The container script requires
Docker and deliberately removes **only its generated test volumes**.

## Deployment acceptance still required

Physical external-drive removal/reconnection, large real-world data volumes,
vendor SIEM interoperability, long-running model quality, native Windows GPU,
Linux CUDA and all Apple accelerator/thermal configurations are not certified by
these tests. Existing model accuracy and completed training metrics are not
changed by a UI release. A dependency audit cannot guarantee absence of unknown
vulnerabilities. Staging's fixed password must not be used for public deployment.

## Hosted Windows follow-up

The first candidate run (46180206028) passed seven jobs but failed Windows unit
checks. Logs identified a real archive-transfer defect (`fsync` on a read-only
Windows descriptor), plus test-fixture SQLite handles left open and source files
read using the Windows default code page. The release fixes the archive descriptor
and makes fixture closure/UTF-8 explicit; no failing test is disabled. Stable
publication waits for a fresh full matrix. The final passing run is linked in
the GitHub release notes.
