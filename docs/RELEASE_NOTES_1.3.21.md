# VAOS 1.3.21 — Time-based sample management

Adds Settings → Storage → Manage samples by date & time. Day/hour/custom selections use the browser timezone, with UTC boundaries sent to the server. Read-only preview reports sample count, review-state breakdown, exact image bytes and estimated SQLite allocation. The user can confirm deletion or select attached external storage for a verified archive-and-remove operation.

Transfers preserve images, labels and review metadata, verify SHA-256 image hashes and the previewed metadata/count, and retain local data on copy/verification failure. Verified archives remain if local deletion cannot commit. Active training blocks mutations; changed/expired selections require a fresh preview. Long operations report background status and copying/verification progress. API/MCP contracts retain control, deletion, sensitive-read/export and approval boundaries. No real samples were deleted or transferred while implementing this feature.

SQLite row deletion frees pages for reuse but may not shrink the database file. External archives are portable SQLite files; automatic reimport is outside this change. Attached-drive detection is platform-dependent; physical Windows/Linux/macOS drive transfers were not performed. See SAMPLE_STORAGE.md for exact storage semantics, format, permissions and recovery limits.

Validation: 423 isolated Python and 29 JavaScript tests passed, including verification failure, changed selection, insufficient external space, mount identity changes, audit rollback, exact range deletion, training blocking, API authorization/MCP approval and UI cancellation. Backend activation requires restart after active training finishes; running jobs were not interrupted.

Live inventory was checked read-only for 28 November IST: 46,815 matching samples and 476,798,858 image-data bytes. The live database uses rollback-journal mode, so archive reads use batches to avoid holding a source read lock while writing to slow external storage. A regression test verifies concurrent source writes during transfer progress callbacks. No external writable volume was detected on this host during verification.
