START HERE
==========
VAOS 1.3.26 — Video Analytics Operating System

1. Extract the folder.
2. Install Python 3.12 if needed (python.org; enable Add Python to PATH).
3. Double-click start_windows.bat.
4. Open the dashboard URL printed by the launcher (private dashboard). The cross-platform Python launcher chooses an available 8xx0 port.
5. Use username admin. Use the password in data\admin_password.txt or the configured environment credential. Staging uses its documented fixed credential.
6. The first setup installs the NVIDIA CUDA runtime on GPU systems and downloads YOLO26m automatically when object detection first runs. The dashboard can enroll from a photo or its live camera.
7. The launcher creates the HTTPS camera-only tunnel and opens the dashboard. Keep the launcher window open; press Enter there to stop all services.
8. The dashboard shows camera health, model status, object activity, enrolled profiles, and sightings. Object detection uses NVIDIA GPU 0 when available, with CPU fallback.
9. Read README.md for full setup and privacy notes.

Face templates and profile photos are sensitive biometric data. Use only with informed consent and appropriate authorization. See README.md for production deployment, privacy and operations guidance.


Current release guide: docs/KNOWLEDGEBASE.md and docs/RELEASE_NOTES_1.3.26.md.

API/MCP feature coverage and upgrade limits: docs/API.md, docs/MCP.md and docs/KNOWLEDGEBASE.md (see current feature contracts).
