# VAOS documentation

VAOS was originally created by Prateek Dubey and is developed with contributions from the open-source community.

See [creator and community credits](CREDITS.md) for the creator's role and profile links, or open the in-app **About VAOS** page. VAOS is an AGPL-3.0-only open-source project. Community contributions are welcome; see the [contribution guide](../CONTRIBUTING.md). Keep existing project and third-party notices when reusing the code or assets.

## Guides

- [Project overview](PROJECT_OVERVIEW.md)
- [Installation and upgrade entry point](INSTALLATION.md)
- [Beginner's quick start](QUICK_START.md)
- [User guide](user-guide.md)
- [Administrator guide](ADMIN_GUIDE.md)
- [Model and training guide](MODEL_TRAINING.md)
- [Camera and streaming guide](CAMERA_STREAMING.md)
- [Security and privacy guide](SECURITY_PRIVACY.md)
- [Database schema overview](DATABASE_SCHEMA.md)
- [Frontend page and asset catalogue](FRONTEND_CATALOG.md)
- [Extension and contribution guide](EXTENDING_VAOS.md)
- [User and production setup](../README.md)
- [REST API](API.md) and [API Explorer](API_EXPLORER.md)
- [Application function catalogue](function-catalogue.md)
- [MCP agent bridge](MCP.md)
- [MCP host setup and safe first connection](MCP_HOST_SETUP.md)
- [MCP controls in VAOS Settings](MCP_SETTINGS.md)
- [Hardware Intelligence](HARDWARE.md)
- [Operating-system and hardware support matrix](PLATFORM_SUPPORT.md)
- [Apple Silicon Mac development handoff](MAC_DEVELOPMENT.md)
- [Observability & Analytics Centre](observability/overview.md), [metric dictionary](observability/metrics-dictionary.md), [reporting](observability/reporting.md), [security](observability/security.md), and [CLI](observability/cli-reference.md)
- [Observability storage and rollback](observability/database-schema.md), [lifecycle](observability/lifecycle.md), [Log Explorer](observability/log-explorer.md), [event schema](observability/log-schema.md), [signed webhook](observability/siem-soar.md), and [energy measurement limits](observability/energy-measurement.md)
- [Observability source and function catalogue](observability/source-function-catalogue.md)
- [Tracking and event rules](TRACKING_AND_EVENTS.md)
- [Project bundle format](PROJECT_BUNDLES.md)
- [Observability implementation plan](observability/implementation-plan.md), [validation record](observability/validation.md), and [Feature 8 release-readiness report](observability/release-readiness.md)
- [Architecture](ARCHITECTURE.md)
- [Testing and validation](TESTING.md)
- [Platform and MCP validation record](validation/platform-mcp.md)
- [v1.1.0 staging readiness report](RELEASE_READINESS_1.1.0.md)
- [Feature catalogue](FEATURE_CATALOG.md) and [traceability](TRACEABILITY_MATRIX.md)
- [Current release status](PROJECT_STATUS.md) and [release notes](../CHANGELOG.md)
- [License](../LICENSE) and [creator citation](../CITATION.cff)

This documentation describes the source tree and marks untested or incomplete behavior explicitly. It is not evidence that every feature has been released or tested on a live camera or GPU.

Current release documentation: **1.3.27**. See the main documentation index and release knowledgebase for current product behavior. Historical validation records retain their original versions.

API/MCP feature coverage and upgrade limits: docs/API.md, docs/MCP.md and docs/KNOWLEDGEBASE.md (see current feature contracts).

## Daksh-AI — training adviser and supervisor

- [Functional requirements (FRS)](TRAINING_ADVISER_FRS.md)
- [Software requirements (SRS)](TRAINING_ADVISER_SRS.md)

The current source includes the Daksh FRS/SRS baseline. See [capabilities and guide](DAKSH_AI.md) and [current source validation](VALIDATION_1.3.24.md) for activation and platform limits.

Daksh-AI **1.3.24**: see [Daksh capabilities and API contracts](DAKSH_AI.md). The source includes supervision, calibration/retraining jobs and schedules, adviser promotion/rollback and checkpoint-resume contracts; see the guide for hardware validation limits.

VAOS **1.3.24** source retains persistent Daksh engine Start/Stop in Settings, historical checkpoint-metric learning, a dedicated Detection workspace and full-width ML TRAINING workspace. See [release notes](RELEASE_NOTES_1.3.24.md) for behavior, rationale and validation limits.

[1.3.24 source validation](VALIDATION_1.3.24.md) records API/MCP regression results and activation limits. Historical model evaluation remains in [1.3.3 validation](VALIDATION_1.3.3.md).

## Navigation and account access

Settings and About VAOS are in the bottom-left account card above the theme selector. Open Hardware & host telemetry from About. Statistics section cards expand their initially collapsed panels; Live event stream also starts collapsed. `/detection` is the direct Detection URL. Browser sessions support real logout without stopping training. See [1.3.24 changes and rationale](RELEASE_NOTES_1.3.24.md) and [browser account contracts](API.md#browser-account-sessions-1310). Backend activation requires a restart after active training is safely finished.

Storage configuration: see [Storage and sample limits](STORAGE.md) for Settings controls, the 75% free-space ceiling, projections, API/MCP access and enforcement scope.

[Time-based sample deletion and verified external transfer](SAMPLE_STORAGE.md) are available from Settings → Storage.

[API/MCP recent-feature coverage](API_MCP_FEATURES.md) documents 30 tools, compact endpoints, the Storage permission group and upgrade requirements.

## Source configuration 1.3.25

Routine dependency updates are grouped to reduce branch clutter; security updates remain independent. See [dependency policy](DEPENDENCY_UPDATES.md), [configuration notes](RELEASE_NOTES_1.3.25.md) and [focused validation](VALIDATION_1.3.25.md). The published stable release remains v1.3.24.

## Ultralytics compatibility update — source 1.3.26

The next detector installation is pinned to 8.4.220. See [upgrade behavior and evidence](ULTRALYTICS_UPGRADE_8.4.220.md), [source notes](RELEASE_NOTES_1.3.26.md) and [validation](VALIDATION_1.3.26.md). Active training keeps its existing environment until a safe maintenance window.

## Stable release 1.3.27

See [release notes](RELEASE_NOTES_1.3.27.md) and [release validation](VALIDATION_1.3.27.md). This release consolidates grouped dependency proposals and the validated Ultralytics 8.4.220 installer/build pin. Running services and active training keep their current environment until a maintenance window.
