# VAOS 1.3.27 — stable

Release date: **29 November 2026 (Asia/Kolkata)**.
Creator: **Prateek Dubey**, Founder and Original Creator.
Repository: https://github.com/indipranisha/VAOS

This release includes the source 1.3.25–1.3.26 changes after stable v1.3.24.
Existing detection, review, training, storage, API/MCP and observability features
remain available. Publishing source does not restart or migrate a running job.

## Changes and reasons

| Area | Change | Reason |
| --- | --- | --- |
| Dependency proposals | Routine Python updates share one group; GitHub Actions updates share another. Each ecosystem allows one open routine proposal. | Reduce individual update branches and duplicated review work. |
| Security updates | Independent Python/Actions security groups; alerts, automatic security updates and secret scanning remain enabled. | A full routine-update queue must not block security proposals. |
| Existing proposals | Five individual Python proposals were replaced by a single 28-update proposal. The existing Actions proposal remains. | Preserve proposed changes and their history while reducing clutter. No dependency PR is merged automatically. |
| Detector runtime | New installations and images pin Ultralytics **8.4.220**, using `--no-deps`. | Adopt the latest validated upstream patch while retaining contrib-headless OpenCV and `cv2.face`. |
| Detector dependencies | THOP minimum rises to 2.2.4; the Python 3.11+ Platform SDK minimum rises to 0.1.102. | Match the new upstream runtime requirements. |
| Windows setup | A working older Ultralytics installation no longer bypasses the version check during optional setup. | Make the validated pin effective for subsequent maintenance/setup runs. |
| Windows validation | CI parses the launcher with PowerShell's native parser. | Catch platform-specific script syntax problems. |
| Real ML validation | The CPU-container gate runs synthetic checkpoint stop/resume and Daksh calibration, verifies weights are unchanged, and checks a one-thread cap. | Validate real library behavior alongside mocked API contracts. |
| CPU test limits | The validation tool sets the upstream CPU-thread constant as well as PyTorch's thread count. | Ultralytics CPU device selection can otherwise reset the requested test cap. |
| Accessibility | The service-status container has an explicit ARIA group role. | Its accessible label requires a nameable semantic role; browser CI caught the missing role. |
| Windows fixtures | A temporary telemetry database is cleaned after TestClient lifecycle workers stop. | Remove an intermittent Windows handle-cleanup race without disabling assertions. |
| Telemetry contention | Primary counter writes retry only SQLite busy/locked errors with short jittered waits within a bounded budget. Non-contention storage failures still reach durable fallback. | Four-process Windows testing found lock starvation; rollback/retry tests protect against duplicate counts. |
| Publishing workflow | `AGENTS.md` records the owner's publishing command, gates and data-protection requirements. | Keep future chats consistent without relying on this conversation's full history. |
| Documentation | README, dependency policy, installation guide, knowledgebase, release records and wiki are synchronized. | Make release status, tested scope and activation requirements clear. |

## What was verified

The full release gates cover application/API/security tests, JavaScript behavior,
real MCP SDK hosts, desktop/mobile browser workflows, accessibility, links,
Windows/macOS/Linux contracts, native PowerShell parsing, CLI packaging and a
fresh production CPU-container build with real training/resume/calibration.
Exact results and scope are recorded in [validation](VALIDATION_1.3.27.md).

Earlier 1.3.26 compatibility work additionally verified CPU inference from an
immutable existing 80-class checkpoint and resume from an 8.4.183 checkpoint under
8.4.220, retaining optimizer state and changing the batch from 1 to 2. These are
synthetic compatibility checks, not accuracy or throughput benchmarks.

## Upgrade safely

1. Allow active training and transfers to finish, or use the supported checkpoint
   stop when appropriate. Do not replace packages underneath a running interpreter.
2. Stop the relevant VAOS services during a maintenance window and back up data,
   models, manifests and private configuration. Preserve local work.
3. Install this release from a clean tagged checkout. Follow the
   [installation guide](INSTALLATION.md) for the OS and accelerator.
4. Install base requirements and the optional detector requirements as applicable.
   Keep the existing validated PyTorch/torchvision build unless a separate
   compatibility change is intended. Install Ultralytics with `--no-deps`:

   ```sh
   python -m pip install -r requirements-object-detection.txt
   python -m pip install --no-deps "ultralytics==8.4.220"
   ```

5. Verify imports, `cv2.face`, checkpoint loading and the intended accelerator, then
   restart services. Confirm `/health`, About version, storage measurements and
   API/MCP capabilities using the actual dashboard port printed by the launcher.

The existing live installation is deliberately left running on its old environment.
Its current MPS training is not stopped or migrated by publication. The new pin
applies to new images/installations or a later safe environment upgrade.

## Compatibility boundaries

- Native MPS/CUDA training and every driver/hardware combination require operator
  acceptance. Local release testing uses CPU-only ML and GPU-disabled browsers.
- Daksh signatures include runtime versions. Historical records remain stored;
  old-runtime calibration predictions can fall back to heuristics until a new
  calibration is measured under the upgraded runtime.
- Upstream changed COCO evaluation handling. Preserve library-version provenance
  when comparing old and new mAP results; no detector-accuracy improvement is
  claimed solely from a library update.
- Physical USB failure/reconnection, vendor SIEM interoperability and large real
  deployments retain the acceptance limits documented in v1.3.24.
- Security proposals may create additional branches beyond the two routine groups.
  Dependency upgrades, including major versions, require review and passing CI.
- Staging's fixed local credentials must not be used for public production access.
  Production retains its strong-secret, HTTPS and administrator-boundary checks.
- The storage budget is admission control, not a filesystem quota. SQLite deletion
  may free reusable pages without immediately shrinking the database file.
- Dependency audits report known advisories at a point in time; automated
  accessibility checks do not replace user research or screen-reader evaluation.

## Distribution and documentation

The `vaos_cli` wheel and source distribution are the **terminal client**. Use the
GitHub source archive or tagged checkout for the complete application. Private
runtime databases, credentials, datasets and the changing live checkpoint are
excluded from publication changes. Uploaded assets include validation evidence
and SHA-256 checksums.

- [Release validation](VALIDATION_1.3.27.md)
- [Ultralytics compatibility and activation](ULTRALYTICS_UPGRADE_8.4.220.md)
- [Dependency policy](DEPENDENCY_UPDATES.md)
- [API](API.md), [MCP](MCP.md), [feature/permission matrix](API_MCP_FEATURES.md)
- [Previous stable release](RELEASE_NOTES_1.3.24.md)

Historical source notes and test records retain their original versions.
