# VAOS 1.3.27 release validation

Date: **29 November 2026 (Asia/Kolkata)**.
This record distinguishes measured release checks from deployment-specific
acceptance. It is not a claim of defect-free software, complete penetration-test
certification or support for untested accelerators.

## Required gates

Local checks include the full Python functionality/security/API suite, JavaScript
behavior, official MCP stdio host, native CPU model/checkpoint compatibility,
CLI packaging, source compilation, dependency audits and relative/public links.
Browser checks use isolated services, GPU-disabled Chromium, synthetic images and
private temporary data directories. They cover 13 pages × two themes × two viewport
sizes, plus interactive review, storage, layout, account and modal checks.

Hosted promotion requires all eight jobs on the final application source:
Windows/macOS/Linux application contracts; all three real MCP SDK hosts; the
production CPU container; and the browser workflow/accessibility audit. The
container checks exact Ultralytics 8.4.220 imports, contrib OpenCV support, real
CPU checkpoint stop/resume and calibration, unchanged weights, a one-thread cap
and installed Python advisories. Windows also parses the launcher natively.

Exact measured counts and workflow evidence are added after completion and are
included in the GitHub release notes/assets. Stable publication is withheld while
any required gate fails.

## Coverage

Tests exercise authentication, session revocation, scoped API/MCP policy, human
approval/replay binding, sensitive reads and deletion controls; request/upload/XML
limits and credentialed HTTP safeguards; encrypted project bundles; review actions
and dataset validation; storage-budget constraints and verified transfer failure
paths; active-job exclusion; Daksh scheduling/orchestration/checkpoints; telemetry,
observability recovery and SIEM transport behavior. The real SDK tests use a
synthetic loopback API rather than writing to the user's running installation.

UI acceptance checks cover login/logout, three summary cards and two training
columns, mobile stacking, every batch-slider value 1–10, class-distribution modal,
zoomed previous/next navigation and review choices, completed storage measurement,
invalid-limit rejection, range previews, collapsed observability/live stream,
Hardware modal lifecycle and canonical Detection redirects.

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

Install detector dependencies using the validated platform-specific
PyTorch/torchvision build and `ultralytics==8.4.220` with `--no-deps` when running
real CPU ML checks. Do not modify a shared environment used by active training.
The container script removes only its own isolated test volumes.

## Limits and live installation

The running local service is checked read-only through VAOS MCP and authenticated
health/status reads. Its old app/library environment and active MPS training are
preserved. No live samples are corrected, deleted or exported by release tests.

Native MPS/CUDA workloads, physical external-drive interruption, vendor SIEM
receivers, large production datasets and model accuracy require deployment
acceptance. Upstream metric changes and Daksh runtime signatures require provenance
and appropriate recalibration. The v1.3.26 compatibility report retains the exact
cross-version checkpoint evidence and the local memory guard's correct refusal to
calibrate on a busy host. Automated checks cannot certify every usability scenario.

## Measured local results

| Check | Result |
| --- | --- |
| Python application/API/security | 448 tests passed in 36.391s under isolated Ultralytics 8.4.220. |
| JavaScript behavior | 32 passed; zero failures or skips. |
| Integrated browser/accessibility | 52 cases, 13 pages, both themes at 1440/390px; zero reported WCAG A/AA violations, horizontal overflow or JavaScript errors. |
| Local links and fragments | 138 passed; relative documentation targets all exist. |
| Interactive acceptance | 15 checks passed, including review zoom navigation, storage constraints, modal lifecycle and session revocation. |
| Bounded API concurrency | 40 requests at concurrency 4, zero errors; p50 5.8ms, p95 62.3ms, max 81.9ms. |
| Known Python advisories | Baseline 83 distributions and the isolated new wheel/pip audit reported zero. The live environment was not upgraded. |
| Browser dependency advisories | npm audit reported zero. |
| Public targets | 27 targets reviewed, including planned release targets. All fetched targets responded successfully except LinkedIn's bot-blocking 999. Its configured profile handle resolves to the creator in LinkedIn's indexed primary result; direct reachability is not certified. |
| Packaging/source | CLI wheel/source build and separate install/help check; Python/JavaScript/shell syntax and whitespace checks passed. |

The final hosted gate outcome, exact tested commit and workflow link are included
in the published GitHub release and attached machine-readable evidence. The local
report above does not substitute for those required hosted jobs.

## Contention failure found during promotion

The first hosted Windows gate exposed SQLite lock starvation in the existing
four-process durable-counter test. The source now uses short, jittered busy waits
within the existing bounded budget, retries only busy/locked errors, and rolls
back before retry. Three additional regressions check no duplicate counts after
a busy commit, immediate propagation of non-busy failures and budget exhaustion.
The original four-process assertion remains enabled; all required hosted jobs
are rerun against the corrected source before publication. Windows additionally
requires five consecutive four-process counter runs, with every run required to pass.
