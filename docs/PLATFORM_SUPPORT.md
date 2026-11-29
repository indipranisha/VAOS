# Operating-system and hardware support

## Support scope

VAOS has Windows, macOS and Linux paths, with CPU fallback and optional NVIDIA
CUDA or Apple MPS when the installed PyTorch build reports availability. Release
contracts run on Windows, macOS Intel and Ubuntu; local Apple Silicon CPU evidence
and fresh Linux CPU-container checks supplement that matrix. See the current
[release validation](VALIDATION_1.3.27.md) for exact results. These checks do not
certify every OS release, driver, accelerator, camera, workload or memory size.

## Current evidence and remaining acceptance

| Environment | Verified scope | Remaining acceptance |
| --- | --- | --- |
| Windows + CPU | Hosted Python 3.12 app/API/security/CLI contracts and native PowerShell launcher parsing. | Full native Windows ML workloads, camera hardware and target-host clean installation. |
| Windows + NVIDIA CUDA | NVIDIA discovery and runtime/device selection paths; installer uses a compatible PyTorch CUDA build. | Real CUDA training/inference, driver combinations and multiple GPUs. |
| macOS + Apple Silicon | Native CPU checkpoint inference, synthetic training and optimizer-preserving 8.4.183-to-8.4.220 resume; app/browser/API checks on the Mac. | The existing live MPS job remains on its prior environment. Validate the upgraded runtime on MPS after active jobs finish. |
| macOS Intel | Hosted app/security/CLI and official MCP SDK contracts. | Target-machine camera/accelerator workloads. |
| Linux + CPU | Fresh production admin/camera images and authentication; Ultralytics 8.4.220 imports, real bounded CPU train/resume/calibration and installed-package advisory checks. | Large production data, capacity, restore procedures and intended camera hardware. |
| Linux + NVIDIA CUDA | Documented NVIDIA Compose override with an explicitly selected compatible wheel index. | Fresh CUDA-image and real GPU-host validation. CPU-image success does not certify CUDA. |
| AMD, Intel and other accelerators | Generic CPU fallback and OS host telemetry where available. | Vendor-specific accelerator discovery, telemetry and workload certification. |

Use local staging credentials only on a protected local installation. Production
requires independent strong secrets, HTTPS and an administrator access boundary.
A library upgrade does not migrate a running training process; schedule a safe
maintenance window rather than changing its shared environment during a run.

## Native macOS and Linux quick start

The Windows PowerShell launcher is not used on macOS/Linux. For a local single-machine development run, use Python 3.12 and the repository's cross-platform `start_vaos.py` from the project root. It starts the admin service on loopback port 8000 and camera service on loopback port 8001, verifies both health endpoints, and stops only its own child processes on Ctrl+C (or SIGTERM on Unix-like systems). It does not create a public tunnel. Settings still lets you save the selected detector, but local model changes require restarting the launcher. The Windows-only Quick Tunnel and restart buttons are hidden on macOS/Linux so they do not imply unsupported control.

Create and activate a virtual environment and install web-service dependencies:

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Start both services:

```sh
python start_vaos.py
```

Open `http://127.0.0.1:8000`. On a fresh development data directory, VAOS creates an admin password in `data/admin_password.txt`; protect that file. Stop both services with Ctrl+C in the launcher terminal or send SIGTERM to the launcher on macOS/Linux. The launcher refuses non-loopback binds and occupied ports; it will not stop another process. Do not run the development services on an internet-facing interface. For production, follow the protected HTTPS reverse-proxy/container procedure in the [main README](../README.md).

### Optional object detection and training dependencies

The base requirements intentionally do not install PyTorch or model weights. Install the PyTorch and torchvision build for the machine using the official [PyTorch installation selector](https://pytorch.org/get-started/locally/), then install the detector dependencies and pinned Ultralytics package:

```sh
python -m pip install -r requirements-object-detection.txt
python -m pip install --no-deps "ultralytics==8.4.220"
```

VAOS installs Ultralytics without its default OpenCV wheel so it retains `opencv-contrib-python-headless` for `cv2.face`; the object-detection requirements explicitly include the remaining Ultralytics runtime dependencies, including NVIDIA telemetry and the optional platform SDK on Python 3.11+. On Apple Silicon, use a macOS/Python combination supported by that PyTorch build and check `torch.backends.mps.is_available()` before selecting MPS. On Linux, select CPU or a CUDA-compatible wheel matching the installed driver. A successful package install does not prove that a model, kernel or training workload will fit available memory.

The source launcher does not provide the Windows-only tunnel or in-app service-restart controls. A remote camera deployment needs a separately configured authenticated HTTPS reverse proxy and firewall policy; never expose the admin service directly.

## Memory and performance limits

No application can guarantee training on *any* amount of RAM. The minimum depends on the detector, image size, batch, dataset loader, OS and concurrently running programs. VAOS now derives CPU capacity from the process-visible CPU count where available and chooses a cautious batch/image-size/data-worker starting profile from currently available RAM. With unknown RAM it uses zero loader workers and a smaller profile. CUDA single-GPU enrichment may use Ultralytics automatic batch sizing. These are safeguards, not an out-of-memory guarantee or a speed promise; monitor RAM/VRAM and reduce the workload if the operating system is under pressure.

Apple unified memory is shared by the OS, GPU and other apps. VAOS reports whether MPS is available/active but does not currently measure Apple GPU utilization or split out GPU memory. Live utilization/temperature/power readings are currently NVIDIA-only. Unsupported telemetry is shown as unavailable, never estimated as measured.

## Cross-platform gaps before staging

- The source launcher now starts and supervises both local services on Windows, macOS and Linux. The temporary public tunnel and in-app restart controls remain Windows PowerShell features; on other platforms, stop and restart the source launcher or use the production process manager.
- The macOS and Linux clean-install, startup, camera, dataset, training and shutdown journeys need to pass in CI or on isolated target machines. Configured contract jobs are not yet recorded as passing results and cannot establish a real camera/GPU run.
- Verify model checkpoint load/save, MPS fallback behavior, supported PyTorch/Ultralytics versions, and actual training stability on an Apple Silicon Mac.
- Verify Linux CPU and NVIDIA Docker image builds, migrations, storage permissions, proxy configuration, and rollback on a representative host.
- Decide and document tested minimum RAM/CPU/disk profiles from repeatable tests. Do not advertise support for arbitrary hardware or memory sizes.
- Add hardware discovery and truthful telemetry for any additional GPU vendor before calling its accelerator supported.

## Verification policy

Platform support is recorded only for an OS/runtime/device combination actually exercised. Unit tests with mocked device inventory verify selection logic, not drivers, kernels, throughput, accuracy, or memory stability. See [the release status](PROJECT_STATUS.md) and [the validation log](observability/validation.md) for dated evidence and open gates.

## Daksh-AI beta coverage

The 1.3.0-beta.2 source provides portable CPU coordination, SQLite jobs/schedules, IANA timezone handling (tzdata on Windows), bounded calibration workers and CPU-only adviser learning. CPU checkpoint stop/resume and calibration were exercised on Apple Silicon macOS with generated data. Native Windows/Linux execution and CUDA/MPS resume continuity are pending platform-specific validation. These are release evidence gaps, not claims of unsupported hardware being tested. Unknown telemetry stays unavailable; unrelated GPU workloads are detected only where recognizable.
