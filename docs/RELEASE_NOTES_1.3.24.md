# VAOS 1.3.24 — stable release

Release date: 29 November 2026 (Asia/Kolkata). Creator: **Prateek Dubey**.
Repository: https://github.com/indipranisha/VAOS

This release consolidates the source changes after v1.3.3, including the
previously documented 1.3.4–1.3.23 changes. It does not replace a running
service or restart a detector-training job automatically.

## Changes and reasons

| Area | Result | Reason |
| --- | --- | --- |
| Detection workspace | `/detection` contains reviewed samples, live sample collection and detection review. Legacy training review links redirect there. | Keep collection/review separate from model training and remove dead navigation. |
| Review workflow | Zoomed previews include boxes, image details, previous/next arrows, keyboard navigation and per-image review choices. Class distribution opens in a modal with exports. | Review multiple images without repeatedly leaving the enlarged view. |
| ML Training layout | Three summary cards share one desktop row; training controls and progress share two columns and stack on small screens. | Show useful information together without excessive empty space. |
| Readiness | Confirmed-crop readiness is separate from installed-model validation. Class balance displays small nonzero ratios and source counts; a single class is not assigned a misleading balance value. | Collection volume is not a model-accuracy score. |
| Empty readiness | An empty collection says there are no confirmed classes. | Avoid describing zero classes as a single-class dataset. |
| Training progress | Batch progress now counts actual callbacks and resets on each epoch, including resumed epochs. | Ultralytics keeps its loop index local; reading `trainer.batch_i` left progress at zero. |
| Daksh worker supervision | A direct worker checks its parent relationship rather than a wall-clock creation timestamp. Watchdog exits persist a reason; missing results include the exit code. | A creation-time mismatch could terminate a worker while its parent service was still running. |
| Daksh Settings | Compact spacing, bounded engine-status requests and explicit unavailable/retry states. | Stop indefinite “Checking engine…” and preserve every setting. |
| Storage limits | Configurable sample count and managed-data budget, with a budget ceiling of 75% of currently free DATA-volume space. | Bound additional collection and reject limits below existing usage. |
| Date-based storage | Preview a day, hour or custom range, then delete or transfer matching samples to eligible attached storage. | Make retention decisions using counts and measured image bytes. |
| Verified transfer | A portable SQLite archive is checked before local records are removed. Camera credentials are excluded. | Preserve data on copy/verification failure and avoid exporting access secrets. |
| Storage status | Explicit loading, stale, unavailable and retry behavior; saves remain disabled until measurements are usable. | Avoid perpetual “Measuring storage…” and unsafe saves against unknown usage. |
| API/MCP | Compact sample, readiness, training and host endpoints; capability discovery; storage policy and archive controls; 30 native MCP tools. | Expose the newer functions with explicit permission contracts rather than broad private status reads. |
| MCP security | Storage is a separate opt-in capability group. Sensitive reads/actions, deletions and human approvals remain distinct. Existing tokens gain no automatic privilege. | New functionality must not silently expand old token access. |
| Navigation/account | Training activity sits below ML Training. Settings/About/logout are in the account menu. Hardware opens from About in a modal. | Keep frequent workflows prominent and account actions together. |
| Observability | Compact section navigation and initially collapsed detail sections; training live stream also starts collapsed. | Reduce screen clutter without removing controls. |
| Hardware | Measured host telemetry is in Hardware; its modal uses consistent themes and spacing. | Keep hardware information together and improve readability. |
| Software updates | Bounded GitHub checks with validated release-page fallback and cached results. Canonical repository, issue, wiki and release links. | Tolerate GitHub API rate limits without redirecting updates to another repository. |
| Documentation links | Restricted in-app routes serve the linked Daksh and Project bundle guides; license routing remains available. | Fix guide links that returned 404 during the release crawl. |
| Accessibility | Contrast corrections in both themes, readable native file controls and a keyboard-focusable participants table. | Address issues found by the release browser audit. |
| Security reconciliation | Preserve main-branch request-body limits, defused XML parsing, fixed dataset revision, verified Windows tunnel download and bounded Syslog TLS shutdown. | Avoid losing security fixes when consolidating divergent development history. |
| Windows portability | Archive fsync uses a writable descriptor; test fixtures close SQLite handles and read Unicode source as UTF-8. | Correct the transfer failure and Windows-only test failures caught by hosted CI. |
| Verification | Restore cross-platform, official MCP-host, browser and production CPU-container CI; add pinned axe/Playwright browser audits. | Make the release gates repeatable rather than relying only on manual inspection. |

## Upgrade

1. Let active training and transfers finish, or request a supported checkpoint stop.
   Do not stop an active process merely to make the displayed version change.
2. Back up the complete application data directory, models, dataset manifests and
   configuration. Keep backups access-controlled; they can contain private images.
3. Fetch the release into a clean checkout. Preserve local configuration and
   external datasets. Do not blindly overwrite a checkout containing ongoing jobs.
4. Install `requirements.txt` in the deployment environment. Optional detector and
   MCP requirements remain separate; see [installation](INSTALLATION.md).
5. Restart the services during an appropriate maintenance window. The launcher
   prints the actual randomized `8xx0` dashboard port, version and log location.
6. Confirm `/health`, About version, Settings storage measurements, Detection,
   training status and the API/MCP capability policy before allowing new writes.

Use `main` for current stable source and `v1.3.24` for this exact release. Older
release tags remain available. Both development histories are retained when the
branches are reconciled; no historical commit needs to be force-erased.

## Security and compatibility boundaries

- Staging intentionally retains the requested fixed administrator credentials.
  **Never expose staging publicly.** Production requires independent strong secrets,
  HTTPS and the documented administrator access boundary.
- The storage budget is application admission control, not a filesystem quota.
  Existing jobs, external writers and third-party downloads can consume space.
- Deleting SQLite rows frees reusable pages; it does not promise immediate physical
  file shrinkage. No automatic VACUUM or archive reimport is introduced.
- Storage jobs and preview tokens are process-local. Restart recovery has the
  limitations described in [sample storage](SAMPLE_STORAGE.md).
- Automated archive tests use synthetic removable volumes. A real USB drive,
  vendor SIEM receiver and every accelerator/driver combination require deployment
  acceptance; this release does not certify arbitrary hardware or model accuracy.
- Update checks announce releases; installation and rollback remain manual.
- The CLI wheel is a terminal client, **not the complete VAOS server installer**.
  Use GitHub's source archives or a tagged checkout for the application.

## Contracts, documentation and evidence

- [Validation and release gate record](VALIDATION_1.3.24.md)
- [API](API.md), [MCP](MCP.md), [feature/permission matrix](API_MCP_FEATURES.md)
- [Storage policy](STORAGE.md), [range deletion and external transfer](SAMPLE_STORAGE.md)
- [Daksh-AI](DAKSH_AI.md), [knowledgebase](KNOWLEDGEBASE.md)
- Historical per-change notes remain in `RELEASE_NOTES_1.3.4.md` through
  `RELEASE_NOTES_1.3.23.md`; their original validation limits remain historical.
