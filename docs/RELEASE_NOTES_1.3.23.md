# VAOS 1.3.23 — API and MCP recent-feature coverage

Adds compact endpoints for sample listing across review states and time ranges, camera-sample readiness with separate installed-model validation, current training status and host telemetry. Adds capability/policy discovery from registered runtime routes and exposes release checks in OpenAPI. Browser login/logout and visual-only controls remain outside agent administration.

Adds 18 named MCP tools, bringing the bridge to 30 tools plus its existing OpenAPI/policy resources. All wrappers use the guarded dispatcher, preserve approval payloads and participate in argument-free telemetry. Existing generic request, upload and binary tools retain coverage of dataset, model, Daksh calibration/history/schedules, video, project, observability and SIEM contracts.

Adds a separate Storage group to global MCP controls and token creation. Existing saved/token grants are not elevated. OpenAPI includes capability, sensitive-read/action, deletion and approval metadata; API Explorer displays access requirements and groups recent features. Full status is now treated as sensitive because it includes camera credentials; the new telemetry endpoint omits those credentials.

Backend restart after active training finishes and MCP host reload are required for activation. Source/template changes do not update already-running Python processes. No real data mutations, training starts/stops, token changes or Git operations were performed by this feature update. See API_MCP_FEATURES.md for coverage, migration, examples and validation limits.

Validation: 428 isolated Python tests and 31 JavaScript tests passed, including real SDK stdio discovery of new tools and typed response/API permission checks. See VALIDATION_1.3.23.md. The live MCP connection remains healthy on version 1.3.11 while detector training continues; new contracts remain pending backend restart and MCP connection reload.
