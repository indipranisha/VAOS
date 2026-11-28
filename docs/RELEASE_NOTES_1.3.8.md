# VAOS 1.3.8 — source update (not yet published)

Daksh-AI Settings now keeps a compact engine/status/action row visible and folds detailed controls into three groups: supervision/resource policy; calibration/retraining/schedules; and jobs/versions/incidents. All 45 pre-existing control IDs remain present. No setting or operation was removed.

Engine status loads independently of the history endpoints. Failed status requests replace the loading indicator with an explicit unavailable state, disable engine writes and configuration, and keep Refresh available. HTTP 404 identifies an older unsupported backend and stops repeated polling until manual retry. Refresh can recover after a backend upgrade. Secondary list failures no longer prevent engine status from appearing. Start/Stop show a pending state, prevent duplicate commands and refresh actual server state after completion. Requests are fresh and bounded. Hidden Control room settings no longer poll Daksh.

The reported issue was reproduced on the live service: running version 1.2.6 returns HTTP 404 for Daksh status/jobs routes. Starting Daksh there requires restarting VAOS with the updated backend after active training can finish safely. No stop or restart was performed.

Validation: **396 Python tests and 19 JavaScript tests passed**. New DOM contracts cover unsupported and offline backends, manual recovery, independent history failures, start/stop requests, pending command controls and no hidden-page polling. Live Settings serves the compact markup and updated script; all three groups default collapsed and engine controls default disabled until status succeeds. Existing engine/backend safety tests remain in the suite.
