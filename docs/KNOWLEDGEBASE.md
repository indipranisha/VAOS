# VAOS knowledgebase — 1.3.27

See [release notes](RELEASE_NOTES_1.3.24.md) for current behavior and upgrade requirements.

## Training

Settings → Detection → Processing and performance → Training status refresh controls polling from 1 to 10 seconds. Save controls and refresh Training. Older services use a browser preference fallback. ETAs use recent batch speed over up to two minutes; validation/checkpoint time is additional. Image counts are approximate from batch size.

Review detections opens a zoom dialog with Previous/Next, arrow keys, metadata and Approve, Reject, Correct label, Don’t know and Save for later. Boxes require updated backend metadata. Browsing follows the current filtered page.

Only one GPU training job should run at a time. Standalone tools do not share the application's lock. Resume from a checkpoint after verifying no other GPU training run is active.

## Project bundles

See [bundle guide](PROJECT_BUNDLES.md). Export/import uses an eight-character case-sensitive alphanumeric passphrase. Forgotten passphrases cannot be recovered. Imported configuration is stored unencrypted locally. A Method Not Allowed export response means the backend needs restarting after jobs finish.

## Current feature contracts — 1.3.24

- Settings: GET/POST `/api/v1/admin/engine-settings`, field `training_status_refresh_seconds` integer 1–10, default 5.
- Training: POST `/api/v1/admin/ml/train`, optional `batch_size`: null (automatic), or any integer 1–10. The worker clamps requested batches using available RAM/VRAM and memory pressure at startup, reserving OS headroom. Requested/effective values and adjustment reason are reported in training status. This is a conservative estimate, not an OOM guarantee. This starts a new run; active-run batch mutation and checkpoint resume are not exposed.
- Review: POST `/api/v1/admin/ml/samples/{id}/review` with `choice` correct, reject, incorrect, dont_know or later; incorrect requires label. Sample listing includes stored bbox metadata.
- Video frames: binary POST accepts `X-Analysis-Device: auto|cpu`, `X-Video-Time`, `X-Save-Samples`. CPU may run alongside accelerator training, subject to server checks.
- Projects: POST `/api/v1/admin/projects/export` with JSON name/passphrase. Response is encrypted binary; MCP returns data_base64. Multipart import uses file and passphrase, with dry_run=true for preview. Never place passphrases in URLs.
- UI playback speeds, image zoom/navigation and recent-speed ETA displays are browser features; they do not require separate mutation endpoints.

MCP uses `vaos_api_request` for JSON operations, `vaos_upload_file` with fields_json containing passphrase for imports, and `vaos_send_binary` with headers_json for CPU/automatic video frames. Existing capability groups, sensitive-read rules, read-only restrictions and exact-request human approvals continue to apply. A token needs matching projects/training/settings/review/video groups as appropriate. Retrying approved writes must preserve all input fields.

Upgrade the backend and restart the MCP host to load new contracts. Do this after active training finishes. The installed source version can differ from the running service version. System RAM is used/total host memory, not Python RSS; Apple GPU memory shares physical RAM and must not be added to host RAM as separate memory. YOLO26 records L1 loss rather than DFL; completed-epoch fallback values are labeled.

Daksh-AI **1.3.24**: see [Daksh capabilities and API contracts](DAKSH_AI.md). The source includes supervision, calibration/retraining jobs and schedules, adviser promotion/rollback and checkpoint-resume contracts; see the guide for hardware validation limits.

VAOS **1.3.24** source retains persistent Daksh engine Start/Stop in Settings, historical checkpoint-metric learning, a dedicated Detection workspace and full-width ML TRAINING workspace. See [release notes](RELEASE_NOTES_1.3.24.md) for behavior, rationale and validation limits.

## Navigation and account access

Settings and About VAOS are in the bottom-left account card above the theme selector. Open Hardware & host telemetry from About. Statistics section cards expand their initially collapsed panels; Live event stream also starts collapsed. `/detection` is the direct Detection URL. Browser sessions support real logout without stopping training. See [1.3.24 changes and rationale](RELEASE_NOTES_1.3.24.md) and [browser account contracts](API.md#browser-account-sessions-1310). Backend activation requires a restart after active training is safely finished.

Storage configuration: see [Storage and sample limits](STORAGE.md) for Settings controls, the 75% free-space ceiling, projections, API/MCP access and enforcement scope.

[Time-based sample deletion and verified external transfer](SAMPLE_STORAGE.md) are available from Settings → Storage.

[API/MCP recent-feature coverage](API_MCP_FEATURES.md) documents 30 tools, compact endpoints, the Storage permission group and upgrade requirements.

[Current source validation](VALIDATION_1.3.24.md) distinguishes tested source from the older running service.

## 1.3.24 release validation

The release reconciles previous main-branch upload/XML/Windows supply-chain protections, fixes Daksh guardian and batch-progress regressions, and adds a repeatable 52-case accessibility/links audit. See [release notes](RELEASE_NOTES_1.3.24.md) and [validation boundaries](VALIDATION_1.3.24.md). Staging credentials remain local-only. Updating source does not restart running services.

## Source configuration 1.3.25

Routine dependency updates are grouped to reduce branch clutter; security updates remain independent. See [dependency policy](DEPENDENCY_UPDATES.md), [configuration notes](RELEASE_NOTES_1.3.25.md) and [focused validation](VALIDATION_1.3.25.md). The published stable release remains v1.3.24.

## Ultralytics compatibility update — source 1.3.26

The next detector installation is pinned to 8.4.220. See [upgrade behavior and evidence](ULTRALYTICS_UPGRADE_8.4.220.md), [source notes](RELEASE_NOTES_1.3.26.md) and [validation](VALIDATION_1.3.26.md). Active training keeps its existing environment until a safe maintenance window.

## Stable release 1.3.27

See [release notes](RELEASE_NOTES_1.3.27.md) and [release validation](VALIDATION_1.3.27.md). This release consolidates grouped dependency proposals and the validated Ultralytics 8.4.220 installer/build pin. Running services and active training keep their current environment until a maintenance window.
