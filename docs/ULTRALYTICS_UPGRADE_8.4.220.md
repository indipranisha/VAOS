# Ultralytics 8.4.220 compatibility update

Checked 29 November 2026. Upstream's current stable PyPI release is **8.4.220**
(released 26 November), replacing VAOS's 8.4.183 build pin. The compatibility update was prepared in source 1.3.26 and is included in
VAOS stable 1.3.27.

## Changes

- Docker and the Windows installer pin Ultralytics 8.4.220 with `--no-deps`.
- The Windows optional-runtime check detects an older working Ultralytics version
  and prepares the validated pin during setup, after the launcher's existing
  running-service checks. A successful old import no longer silently skips it.
- Detector requirements raise THOP to 2.2.4 and the optional Python 3.11+ Platform
  SDK to 0.1.102, matching upstream's new minimums. PyYAML remains required by VAOS.
- VAOS retains contrib-headless OpenCV and `cv2.face`. Installing Ultralytics with
  its default competing OpenCV wheel remains unsupported.
- Container checks assert the exact version and contrib face support, then perform
  real bounded CPU checkpoint stop/resume and calibration on synthetic data.
- Windows CI parses the installer with PowerShell's native parser.

## Measured local checks

An isolated virtual environment installs only the new wheel and reads the existing
runtime dependencies through a separate `.pth` entry. The active `.venv` is not
modified. Its core dependency versions meet 8.4.220's platform requirements; the
intentional OpenCV provider substitution is checked at the actual `cv2` API.
The downloaded wheel's SHA-256 matches the official PyPI artifact metadata.

- 445 application/API/security tests passed under Ultralytics 8.4.220 (35.933s).
- CPU inference loaded an immutable existing release checkpoint with 80 classes.
  Expected `boxes.xyxy`, `boxes.conf` and `boxes.cls` APIs and `cv2.face` remained.
- Tiny synthetic VAOS training stopped at a checkpoint and resumed to its original
  epoch target with optimizer state preserved and a batch change from 1 to 2.
- A separate checkpoint produced under 8.4.183 resumed under 8.4.220, preserving
  optimizer state and reaching epoch 2. One CPU thread and synthetic images only.
- The new wheel's installed-package advisory scan reported no known vulnerability.
  It does not represent an audit of every optional export/tracker dependency.

The local calibration portion correctly refused to start with insufficient
headroom while real MPS training was active (about 7.5 GiB available versus a
7.7 GiB reserve/candidate threshold). Its guard was not bypassed. Fresh container
CPU calibration is an additional gate; native MPS/CUDA calibration and real model
quality are not claimed by these checks.

## Safe activation

The shared live `.venv` remains on 8.4.183 while its MPS training is running.
Changing package files under a live interpreter risks mixing already imported
modules with newly imported code. Neither the service nor its training is stopped.
Source/build pins take effect only when installing a fresh environment or applying
an upgrade after jobs finish and services are stopped.

After the maintenance window begins, use the environment's Python:

```sh
python -m pip install -r requirements-object-detection.txt
python -m pip install --no-deps "ultralytics==8.4.220"
python -c "import ultralytics, cv2; print(ultralytics.__version__); assert hasattr(cv2, 'face')"
```

Keep the prior environment available for rollback. Confirm a trusted checkpoint,
run CPU inference, then validate the intended accelerator before a long run.
Do not replace or strip an existing resumable checkpoint while upgrading.

Daksh calibration/adviser signatures include library versions. Existing records
remain stored, but old-runtime calibration predictions may fall back to heuristic
settings until recalibration under the new runtime. This preserves provenance.
Upstream changed COCO evaluation handling, so retain runtime provenance when
comparing old and new mAP results. A synthetic smoke test is not an accuracy or
throughput benchmark.

VAOS uses its own lightweight object tracker; Ultralytics' optional native tracker
and export backends are outside these checks. No optional `lap` package is added
or auto-installed during testing.

Sources:
- https://pypi.org/project/ultralytics/8.4.220/
- https://github.com/ultralytics/ultralytics/releases/tag/v8.4.220

Hosted result: all eight [compatibility gates passed](https://github.com/indipranisha/VAOS/actions/runs/46184679746), including the fresh CPU train/resume/calibration probe and built-image package audit. The live Mac environment remains unchanged.
