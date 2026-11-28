# VAOS 1.3.23 source validation

Validated locally on macOS on 28 November 2026. This is evidence for the installed source, not a claim that the running backend or GitHub release has upgraded.

| Check | Result |
| --- | --- |
| Full isolated Python suite | 428 tests passed, 36.216 s |
| JavaScript suites | 31 tests passed |
| Real MCP SDK stdio host | Passed as part of the Python suite; new tools were discovered against a synthetic loopback API |
| Typed compact/storage API responses | API-security module passed all 103 tests after response schemas were added |
| Python compile, JS syntax, whitespace | Passed |
| Live MCP health | Healthy; running version **1.3.11** |
| Live new capability endpoint | 404, as expected for the older running process |
| Active training at final verification | Running, epoch 8/35; no restart/stop was performed |

Coverage includes compact sample filtering and exclusive time ranges; reviewed-sample readiness separated from installed-model validation; host telemetry without camera credentials; Storage group isolation; read-only, sensitive-read, deletion and sensitive-action controls; exact approval retry payloads; all 30 tool telemetry names; OpenAPI permission annotations; API Explorer access hints; and existing API/MCP/storage regressions.

The source contains 30 tools, including 18 added in this update, and two existing MCP resources. Source version is 1.3.23. Enable the new contracts by restarting the backend after training completes and reloading the MCP connection. Existing tokens and global MCP capability selections are not automatically granted Storage access.

These tests do not certify physical GPU/sensor behaviour, real external-drive transfers on every OS, production data recovery, live model calibration, external SIEM receivers or GitHub CI. No business data or live token settings were changed. The previously diagnosed Daksh parent-process timestamp mismatch is outside this contract update; do not assume that adding control tools repairs that worker issue. See [feature coverage and activation](API_MCP_FEATURES.md).
