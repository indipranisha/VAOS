# VAOS 1.3.12 — Reviewed sample readiness

Renames Training maturity to Reviewed sample readiness and scopes it to confirmed camera crops. Multiple classes receive up to 80 volume points (500 crops) and 20 balance points (smallest/largest ratio of 25%). Single-class collections use volume alone, with class balance shown as Not applicable. No points depend on class count, installed checkpoints or validation performance. Labels are Foundation below 20 crops, Developing below 100 and Samples collected thereafter; these are collection heuristics, not accuracy or production-readiness ratings.

The reviewed-sample training gate now accepts at least 20 crops in one or more classes, including reviewed contributions to combined sources. Installed model validation is displayed separately with its recorded source, run, path and training timestamp. Missing provenance or metrics is explicitly unavailable. Existing current-run losses, validation, progress and ETA remain in ML Training.

Source changes require backend restart for the revised training gate. No active job was interrupted. GPU rendering was not used for verification.
