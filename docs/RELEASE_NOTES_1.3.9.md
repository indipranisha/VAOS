# VAOS 1.3.9 — source update (not yet published)

Corrects the Daksh Settings compaction approach: removes the new collapsible groups and shows the options directly. Advanced supervision/data-retention controls are also visible. The engine-status and unsupported-backend handling from 1.3.8 remain unchanged.

Whitespace is reduced using 14 px section padding, 8 px group padding, 4 px label/input gaps, compact 32 px desktop inputs/buttons, and responsive grids for numeric options and calibration/schedule fields. Touch-device controls retain a 44 px minimum height. Calibration status text is moved outside the action-button row so it cannot force a blank gap between buttons. All control IDs and operations are preserved. Settings stylesheet cache version is advanced so a page refresh picks up the change.

Validation: 96 API/security tests, 8 UI-shell checks and 19 JavaScript tests passed. The live Settings page serves the visible controls and updated stylesheet URL. Existing control IDs are preserved and form/group markup is balanced. No GPU preview or training restart was used.
