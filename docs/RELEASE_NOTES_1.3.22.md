# VAOS 1.3.22 — Storage loading-state correction

Fixes Samples & disk storage remaining at “Measuring storage…” after a request fails. Missing-backend, network, timeout and incomplete-response failures now replace the loading line with an explicit unavailable state. A 404 explains that the running backend needs updating and includes its version. Previously successful readings are labelled stale. Inputs and Save stay disabled until measurements refresh successfully; Refresh usage remains available, preserves unsaved values and clears old errors on recovery. The stylesheet-independent script cache URL is advanced.

Live diagnosis: running VAOS 1.3.11 on port 8850 returns 404 for /api/admin/storage-settings. Its active training was left running. This patch improves frontend failure reporting; it cannot add Storage APIs to an already running older Python process. Restart the updated backend after training finishes to activate storage settings.

Validation: four JavaScript storage UI tests and eleven UI shell checks passed, covering missing backend, recovery, stale readings, network/timeout failure and incomplete measurements.
