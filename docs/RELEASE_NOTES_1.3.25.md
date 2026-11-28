# VAOS 1.3.25 — source configuration update

Routine Dependabot updates are grouped into one Python pull request and one
GitHub Actions pull request, each limited to one open routine proposal. Separate
security groups preserve security updates independently of that limit. This
reduces branch clutter while retaining review and CI before changes reach main.

No dependency upgrade is merged or installed by this change. Security alerts,
automatic security updates and secret scanning remain enabled. The running app
and active training are untouched; the published stable release remains v1.3.24.

See [dependency policy](DEPENDENCY_UPDATES.md) and
[focused validation](VALIDATION_1.3.25.md). This is not a new stable publication.

Verification also corrected the service-status container's missing ARIA group role, preserving its label and controls.
