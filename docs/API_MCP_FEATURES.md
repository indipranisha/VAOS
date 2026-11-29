# API and MCP coverage — VAOS 1.3.27

The source exposes 30 MCP tools (the extended set of 18 was introduced in 1.3.23) through the existing local stdio bridge, plus OpenAPI and policy resources. Capabilities are discovered from the **running** backend, not assumed from files on disk. The bridge does not provide a hosted HTTP/SSE MCP endpoint.

## Recent-feature coverage

All REST paths below are relative to `/api/v1`.

| Feature | REST contract | Capability group | MCP access |
| --- | --- | --- | --- |
| Feature and policy discovery | GET `/admin/capabilities` | Diagnostics | `vaos_get_capabilities` |
| Host CPU/GPU/RAM and OS-selected counters | GET `/admin/hardware/telemetry`; GET `/admin/hardware` | Diagnostics | `vaos_get_host_telemetry`; generic API request for inventory |
| Current training, batch selection, losses and ETA | GET `/admin/ml/train-status`; existing POST `/admin/ml/train`, POST `/admin/ml/train/stop`, checkpoints/resume | Training | `vaos_get_training_status`; generic API request for control |
| Pending, deferred and reviewed sample metadata | GET `/admin/ml/samples/list` with label, review_state, limit 1–100, offset and optional after/before | Review samples | `vaos_list_samples` |
| Private sample previews | GET `/admin/ml/samples/{id}/image` | Review samples + sensitive reads | `vaos_get_sample_image` returns bounded base64 bytes; inline rendering depends on the host |
| Approve/reject/correct/unknown/defer | POST `/admin/ml/samples/{id}/review`; existing batch-review | Review samples | `vaos_review_sample`; generic API request for batch review |
| Reviewed sample readiness and class balance | GET `/admin/ml/samples/readiness` | Review samples | `vaos_get_sample_readiness`; precise ratio stays numeric, one class is null |
| Installed model validation provenance | Same readiness endpoint, separate `installed_model_validation` object | Review samples | Same tool; recorded model dataset/run is not merged into sample readiness |
| Sample count and application storage budget | GET/POST `/admin/storage-settings` | **Storage** | `vaos_get_storage_settings`, `vaos_set_storage_limits` |
| Day/hour/range counts and bytes | GET `/admin/ml/samples/storage/preview` with offset-aware after/before | **Storage** | `vaos_preview_sample_storage` |
| Attached writable external destinations | GET `/admin/ml/samples/storage/volumes` | **Storage** | `vaos_list_sample_storage_volumes` |
| Exact selected-range deletion | DELETE `/admin/ml/samples/storage/range` | **Storage** + deletion/control | `vaos_delete_sample_range` |
| Verified external archive, then local removal | POST `/admin/ml/samples/storage/transfer` | **Storage** + private reads, sensitive action, deletion/control | `vaos_transfer_sample_range` |
| Archive/delete job progress and terminal outcome | GET `/admin/ml/samples/storage/jobs/{id}` | **Storage** | `vaos_get_sample_storage_job` |
| Daksh engine and supervision | Existing settings/status/engine start/stop/incidents | Training | `vaos_get_daksh_status`, `vaos_control_daksh_engine`; generic request for other controls |
| Daksh calibration, historical learning, schedules and versions | Existing `/admin/training-adviser/jobs`, history/retrain, schedules, promotion/rollback | Training | `vaos_list_daksh_jobs`; generic API request for documented create/cancel/edit/promote operations |
| Validated datasets and preparation/import/purge | Existing `/admin/ml/datasets/*` | Datasets | Generic API request, preserving conflicts/confirmation/deletion controls |
| Model sources and selection | Existing model-sources, Hugging Face models and model-selection | Models / Engine settings as specified by OpenAPI | Generic API request, file upload tool where appropriate |
| CPU video analysis and captured crops | Existing video-review session/frame APIs | Video review | Generic API request / binary tool; playback speed is a browser control |
| Encrypted project bundles | Existing project export/import/apply APIs | Project bundles | Generic request / upload tool; passphrase remains required |
| GitHub release availability | GET `/admin/releases?refresh=false` | Diagnostics | `vaos_check_updates` checks only; no code install, Git mutation or restart |
| Statistics, metrics, logs, lifecycle, reports and SIEM | Existing observability contracts | Diagnostics / Engine settings, as annotated | Existing dedicated wrappers and generic API request |

`vaos_api_request`, `vaos_upload_file` and `vaos_send_binary` remain available for the full documented contract. New wrappers delegate to the same guarded dispatcher; they do not bypass policy or perform writes automatically. Thin sample/status/readiness/telemetry responses omit the old combined endpoint's training logs and unrelated state. The legacy combined samples response is retained for the UI and older clients.

## Permission controls and migration

In Settings → API and AI agent access, **Storage limits & sample archives** is a separate checkbox both for token creation and global MCP capabilities. It is off by default and is not silently added to existing tokens or saved MCP groups. Create an appropriate token and enable Storage globally before using new storage operations. Ordinary Review or Engine settings access no longer grants these newer storage routes. The historical clear-all-samples route retains its prior Review/deletion contract; this change does not silently rewrite that older endpoint.

- Reads require the corresponding token group and, for MCP, matching global enabled group.
- Writes require a control token and MCP read-only mode disabled.
- MCP changes require human approval for the exact request. Preserve payload and approval ID when retrying.
- Sample transfer requires global and token sensitive-read grants **and** sensitive-action and deletion permission. It moves private image data and removes local records only after verification.
- Range deletion requires deletion permission and a fresh preview. Both mutations are blocked during active training; never interpret HTTP 202 as completion.
- The broad `/admin/status` response includes camera credentials and now requires sensitive reads. Use `/admin/hardware/telemetry` for nonprivate host metrics instead.
- Browser sessions, login/logout, token issuance, integration-setting changes, theme/navigation/card layouts and client playback speeds are human/browser controls. They are not newly exposed as agent administration tools.

Compact and recent storage responses have typed OpenAPI response schemas. OpenAPI also publishes `x-vaos-capability-group`, `x-vaos-sensitive-read`, `x-vaos-sensitive-action`, `x-vaos-deletion-action` and `x-vaos-human-approval` on documented admin operations. API Explorer displays them and groups Storage, Daksh-AI, Hardware, Updates and Project operations clearly. The bridge consumes these annotations with existing conservative path checks as fallback. `/admin/capabilities` returns registered operations and this identity's effective group/policy flags, with `Cache-Control: no-store`. Policy allowance does not promise sufficient resources, available data, a valid preview or an approved action.

## Examples

Ask the agent:

- “Use VAOS MCP to show which features this connection is permitted to use.”
- “List 10 confirmed truck samples without changing them.”
- “Read host telemetry without camera data.”
- “Preview sample storage for 28 November in IST; do not delete anything.”
- “Show current training status without historical logs.”

For a range, the caller must supply timezone-aware timestamps. An IST day can be represented as `after=2026-11-28T00:00:00+05:30`, `before=2026-11-29T00:00:00+05:30`. End is exclusive. Preview reports exact image bytes and estimated SQLite allocation. Deleting rows need not immediately shrink the database file. See [sample archive and recovery semantics](SAMPLE_STORAGE.md) and [application budget rules](STORAGE.md).

## Activation and validation limits

Restart the updated VAOS backend **after active training finishes**, then reload the MCP host so it discovers the new tools. Keep VAOS_BASE_URL pointed to the current admin port. An old backend cannot serve new contracts merely because its templates or bridge source have changed; the bridge now explains missing-operation/version mismatch errors. Storage checkboxes are disabled when the running backend does not advertise that group.

Local tests cover permission boundaries, read-only/private-read/deletion enforcement, exact approval payload forwarding, compact sample/time/state filtering, readiness/model provenance separation, OpenAPI metadata, tool telemetry names and real SDK stdio tool discovery. These are not physical GPU/sensor, external-drive, third-party SIEM or model-training benchmarks. This contract update does not change Daksh resource bounds or repair previously diagnosed worker identity failures.

Release 1.3.27 retains these contracts. Grouped dependency proposals and the Ultralytics installer pin do not expand token permissions or auto-migrate running services. See [release validation](VALIDATION_1.3.27.md).
