# VAOS 1.3.26 — detector dependency source update

The detector build pin advances from Ultralytics 8.4.183 to 8.4.220, with the
upstream THOP/Platform minimums synchronized. Existing Windows installations now
check the pin during optional-runtime setup. Contrib-headless OpenCV is retained.

Validation includes existing-checkpoint inference, the application test suite,
cross-version optimizer-preserving checkpoint resume, native Windows script
parsing and a real CPU train/resume/calibration probe in the container gate.

The live training environment remains unchanged until jobs finish and a safe
maintenance window is available. This source update is not a new stable release.
See [upgrade guide](ULTRALYTICS_UPGRADE_8.4.220.md) and
[validation record](VALIDATION_1.3.26.md).
