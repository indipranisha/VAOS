# VAOS 1.3.6 — source update (not yet published)

Adds `/training?view=detection` as a compatibility entry point for Detection. The shared navigation uses that URL when the running backend predates 1.3.1, and uses `/detection` on newer backends. The Detection navigation item remains the only active entry for the compatibility view. Collection, reviewed samples, filtering, modal exports and enlarged-image actions use their existing API routes.

This allows an older running process to render the updated review template without restarting an active training job. It does not hot-reload backend routes: `/detection` itself still requires a backend restart on older instances. The observed service was 1.2.6 with training active at epoch 9/20; no restart or stop was requested.

Validation: the compatibility URL returned HTTP 200 from the live 1.2.6 service, with Detection collection/review markup and exactly one active navigation item. Training remained running at epoch 9/20. All 94 API/security tests and 8 UI-shell checks passed.
