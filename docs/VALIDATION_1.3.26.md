# VAOS 1.3.26 validation

This source change targets Ultralytics 8.4.220 without changing the environment
used by active training. Full upstream compatibility details and limitations are
in [the upgrade record](ULTRALYTICS_UPGRADE_8.4.220.md).

Local evidence: 445 application tests passed in an isolated 8.4.220 environment
(35.933s); existing 80-class checkpoint CPU inference passed; same-version and
8.4.183-to-8.4.220 checkpoint resume passed with optimizer state retained and batch
changed from 1 to 2. Core installed dependencies meet the new requirements, with
VAOS's deliberate contrib-headless OpenCV substitution. Official wheel hash and
installed-wheel advisory checks passed. Active packages and training were untouched.

Local positive calibration was resource-guarded on the busy host. Native MPS/CUDA
training or accuracy comparisons are not certified. The fresh CPU container gate
adds real calibration; hosted Windows parsing and cross-platform contracts are
required before accepting the candidate into main. CI results are recorded after
those checks complete. The published stable release remains v1.3.24.

A pre-existing intermittent Windows telemetry-fixture cleanup race was also corrected: its temporary database is cleaned after TestClient lifecycle workers stop. Assertions remain enabled; this changes test lifetime only. JavaScript regressions: 32 passed.

## Hosted compatibility gates passed

All eight jobs passed for application-code commit `08c1ab3ae028fde3af3c3920befaa3969b61a671`: [workflow](https://github.com/indipranisha/VAOS/actions/runs/46184679746). This follow-up records results only. Windows launcher parsing and the native Windows/macOS/Linux contract suites passed, along with all three MCP host jobs and the browser audit.

The fresh production CPU image imported Ultralytics 8.4.220 with OpenCV 4.14.0 and PyTorch 2.15.0+cpu. Its real synthetic checkpoint stop/resume reached epoch 2 with batch 2; calibration produced one record, preserved the source weights, and verified one CPU thread. The built image's Python advisory audit reported no known vulnerabilities. Native MPS/CUDA operation remains a maintenance-window validation task; active training was not migrated.
