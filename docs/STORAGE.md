# Storage and sample limits

Open **Settings → Storage** to configure:

- **Maximum stored samples**: defaults to 50,000. The value must be a whole number and cannot be below the current stored count. All samples count, including confirmed, pending, rejected, unknown and deferred crops. Deleting records lowers this minimum; changing the limit does not delete anything.
- **Maximum application data storage (GiB)**: an application-managed budget. On every save the backend measures the current data-volume free space and rejects budgets above exactly 75% of that free space. This is free space, not total disk capacity. It also rejects budgets below already allocated application data.

The measurement covers the VAOS data directory, the configured datasets directory on the same volume, and known model files on that volume. Symlinks are not traversed. Hard-linked files are counted once; allocated filesystem blocks are used where available (rounded file sizes on systems without that counter). Repository source, virtual environments and files on other volumes are outside this budget. Inventory is cached for 30 seconds during write admission; saving limits forces a fresh inventory and a fresh sample count in the settings transaction. The initial scan can take longer on large datasets.

For each additional sample the estimate reserves the larger of 256 KiB and twice the largest current JPEG plus 8 KiB overhead. The projected total is existing allocated data plus those future sample estimates. Limits whose projections exceed the budget are rejected. The estimate is conservative but is not a prediction of future image sizes; actual encoded crops are checked during capture.

Live and video capture enforce the stored sample count in the SQLite insert itself, so concurrent captures cannot exceed it. When space is unavailable, new crop saving stops while inference can continue. Existing samples are retained. Video Review turns crop saving off with a warning. New frame capture checks the actual encoded byte size plus overhead. The 25% free-space headroom measured when saving is retained as an additional write-admission floor.

Model uploads/downloads and managed image copies check writes against the budget. Training, enrichment, resume, reports, stored project imports and public dataset imports have admission checks. Known large third-party COCO/UVH downloads require conservative archive/extraction headroom before launch. These are application guards, **not an OS filesystem quota**: external tools, third-party subprocesses, an already running training checkpoint, emergency logs, database overhead and other processes can still consume disk space. Active training is not forcibly killed to impose a new budget. Use an OS volume/container quota if an absolute byte ceiling across all writers is required. Space measurement or storage errors fail closed for new crop saving. Crop capture refreshes stale filesystem inventory in a background thread; saving pauses during measurement so a scan does not block inference.

No disk partitions are resized and no stored data is automatically purged. Backend activation requires a restart; finish or explicitly stop active training before restarting. Once the updated backend is running, saved storage limits apply to subsequent capture requests without another restart.

## API and MCP

- `GET /api/v1/admin/storage-settings`: current sample count/limit, budget, allocated usage, free bytes, maximum budget, sample-size estimate, projected total, measured roots and volume.
- `POST /api/v1/admin/storage-settings`: JSON `{ "sample_limit": 60000, "budget_bytes": 107374182400 }`. Strict positive integer fields; sample limit has a maximum of 2,147,483,647. Save validates capacity and records an audit event in the same transaction as the settings. Invalid capacity returns 400; invalid input shape/types return 422; unavailable measurements/storage return 503. The example budget is 100 GiB and is accepted only if the current limits permit it.
- Crop-writing operations can report `sample_storage_blocked` for video review; the samples endpoint includes `sample_storage_warning`. Budget-exhausted storage-producing operations can return HTTP 507. Inference itself need not stop when saving is blocked.

Both versioned and existing `/api/admin` routes are supported. From 1.3.23, MCP uses the dedicated **Storage** capability group and the same read/control scopes, read-only restrictions and exact-request approval rules as other setting changes. Tokens or MCP tools cannot bypass the count or disk-capacity checks.

## Time-based sample cleanup and external transfer

Settings → Storage also includes [Manage samples by date & time](SAMPLE_STORAGE.md): local day/hour/custom UTC-converted ranges, counts, exact image bytes, estimated database allocation, confirmed deletion and verified external archival. Writes are blocked during training. Deleting rows may leave reusable SQLite pages in the same file; it is not an immediate filesystem-compaction operation.
