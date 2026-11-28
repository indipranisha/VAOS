# Manage sample storage by day, hour or range

Open **Settings → Storage → Manage samples by date & time**.

1. Choose Day, Hour or Custom range. The browser timezone is displayed. Day/hour selections follow the local calendar; custom start/end inputs use local time and are converted to UTC. The start is inclusive and the end exclusive. Times in a daylight-saving transition follow the browser's local-calendar interpretation; UTC API ranges can distinguish repeated hours precisely.
2. Preview updates after a valid selection, or use **Preview range**. It shows all matching records, review-state counts, exact JPEG image-data bytes and an estimated SQLite footprint. All review states are included, not just pending samples.
3. For deletion, select **Delete selected samples** and confirm the count and period. For a move, attach an external drive, **Refresh attached storage**, select its volume and choose **Transfer to external storage**. Confirm the range/count before starting.
4. Follow the job status. Keep external storage connected until verification and local removal complete. Reloading the same browser tab resumes status polling through a session-stored opaque job ID. Network status failures do not automatically retry the mutation.

## What is measured

Images live as BLOBs in SQLite, rather than separate local JPEG files. The image-byte total is exact. Attributable database space is a proportional estimate using the sample table's pages where SQLite's dbstat is available, or the database file size as a fallback. Shared pages and database overhead prevent an exact physical allocation per hour/day. Deletion normally makes pages reusable **inside the database**; it does not guarantee an immediate reduction in the file's physical allocation. The manager does not automatically VACUUM a live database. Unused database pages can remain counted by the application storage budget until separately reclaimed.

## Transfer safety and format

Each transfer writes a private, uniquely named `.vaossamples.sqlite3` archive under `VAOS Sample Archives` on the selected external volume. The original local database is not moved.

The archive contains a `samples` table with original IDs, timestamps, suggested/corrected labels, review states, bounding boxes, confidence, video time, JPEG bytes, per-image SHA-256 values and hashed camera references. The `manifest` table contains format/schema version 1, selection times, count, image bytes and selection digest. Live camera credentials are not exported. SQLite tools can inspect the archive and extract the BLOBs; automatic archive reimport is not included in this change.

VAOS fixes the selected ID boundary and reads small batches, releasing source database locks before external I/O. It verifies SQLite integrity, verifies every image's SHA-256 and checks selected metadata/counts against the preview. The archive is flushed before local deletion. If copy/verification/mount/space checks fail, local samples remain. If the archive is valid but selected records changed or the local transaction/audit cannot commit, the job reports **copy_only**: the verified archive stays on the drive and the local records remain. Refresh the selection before retrying; an additional archive may be created. Source deletion and its audit event commit together.

External transfers reserve at least 25% of the destination’s initially free space, check a conservative archive/verification estimate before starting, and recheck actual archive allocation and free-space headroom before local deletion. Only currently mounted, writable external/removable candidates are selectable; arbitrary destination paths, the data volume, symlink destinations and known network filesystems are rejected. Detection uses diskutil on macOS, USB/removable device information on Windows, and USB/removable mount information on Linux. A drive that the OS cannot identify as external may not be listed. Physical disconnection, hardware failure and power loss cannot be made atomic with a SQLite transaction on another disk; verified files and clear copy-only outcomes reduce this risk without claiming filesystem-wide atomicity.

## Protections and operation status

- Deletion and transfer are blocked while detector training holds its training lock. Starting training is blocked while a storage mutation holds that lock. Preview remains available.
- Preview tokens expire after ten minutes and bind the UTC range, count and selected record metadata. Changed, expired or tampered previews cannot authorize deletion.
- Only records in the previewed range are removed. New or relabelled records inside the range invalidate the selection rather than being silently added to it.
- Background jobs retain at most 50 finished in-process records. Previews and job status belong to the current single admin-service process; a service restart invalidates previews/status. If a restart interrupts a job, inspect the current range and external archives before retrying. Source transactions roll back if uncommitted; verified archives may remain.
- No records are deleted or transferred by installing this feature. The updated backend must be restarted after active training finishes before these controls work.

## API and MCP

Use the `/api/v1` base (the existing `/api/admin` aliases also work):

- `GET /admin/ml/samples/storage/preview?after=<offset-aware ISO timestamp>&before=<timestamp>` returns counts, byte totals, estimated database bytes, review states, preview token/expiry and training/operation activity flags.
- `GET /admin/ml/samples/storage/volumes` lists allowed mounted destinations with opaque IDs, names, free bytes and mount locations.
- `DELETE /admin/ml/samples/storage/range` requires JSON `after`, `before`, `preview_token`, `confirm_count` and returns HTTP 202 with `job_id`.
- `POST /admin/ml/samples/storage/transfer` requires those same fields plus `volume_id`, returning HTTP 202.
- `GET /admin/ml/samples/storage/jobs/{job_id}` returns the requesting identity's queued/running/complete/copy_only/failed status, progress, removed count and verified archive path when applicable. Unknown/other-owned jobs return 404.

Invalid inputs use 400/422; expired/changed previews and active-training conflicts use 409 at admission or a failed job with no removal. Poll until terminal status before claiming completion. From 1.3.23, these range-storage operations use the dedicated Storage capability group; ordinary review access does not grant them. MCP transfer requires private-image sensitive-read grants, sensitive-action permission, deletion permission, control scope and exact-request human approval. Deletion requires deletion permission/control and human approval. Neither the bridge nor a token can bypass range integrity, training protection or external-volume validation.

Validation on macOS: 423 isolated Python tests and 29 JavaScript tests passed. Tests cover range/time-zone boundaries, stale/tampered previews, exact deletion, audit rollback, archive verification, changed selections, destination/mount/space failures, private-read/delete/sensitive MCP permissions, active-training blocking, background job status and UI confirmation. Real external-drive transfers on macOS, Windows and Linux were not performed; platform discovery remains hardware-dependent. No GPU browser preview was used.
