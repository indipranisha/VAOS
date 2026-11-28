# VAOS 1.3.7 — source update (not yet published)

- Removed the six Control room overview cards, Current Match Threshold tile and “Keep the data on your PC” heading text. Removed their chart/update handlers; the match-threshold setting remains in Settings.
- Removed the “Privacy by design” notice cards from the shared Control room/Settings template and Project bundles. This changes the interface only; privacy/access controls and bundle behavior remain intact.
- Moved Host telemetry to Hardware, using the existing authenticated status endpoint and the same OS-dependent counters. Refreshes are bounded, stale/unavailable states are explicit, and automatic refresh pauses while the Hardware page is hidden.
- Removed Hardware’s Measured Device Inventory and Guidance · Estimate Only panels. Hardware summaries, compatibility facts, diagnostics export and underlying APIs remain available.
- Moved Training activity immediately below ML training in shared navigation, preserving the legacy Detection compatibility link.

Validation: **395 Python tests and 13 JavaScript tests passed**. Rendered Control room, Settings, Hardware and Project bundles scripts passed syntax checks. Live pages returned HTTP 200 from the existing service and reflected the removals and menu order. Host telemetry’s status response supplied nine numeric counters on this host. No browser/GPU preview or training restart was used.
