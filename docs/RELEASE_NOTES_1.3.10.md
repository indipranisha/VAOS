# VAOS 1.3.10 — source update (not yet published)

- Removes the Detection/ML Training cross-link buttons and makes `/detection` canonical. The old query URL redirects, preserving bookmarks without maintaining a second workspace URL.
- Collapses the Training Activity live event stream initially. Its arrow/heading expands the existing controls and log.
- Moves Hardware into a lazy-loaded, scrollable About modal, retaining its diagnostics, telemetry, refresh and report actions. Closing unloads the embedded page so background polling stops. The standalone authenticated route remains available for bookmarks.
- Adds eight section cards to Statistics & Observability and collapses the corresponding panels initially. Cards and deep links expand the selected panel. Existing search, filters, retention, reports and SIEM/SOAR operations remain available. Tighter padding and removal of reserved blank KPI space reduce unused screen area.
- Orders Settings cards to match the content: People & enrollment, Daksh-AI, Detection, Models & services, API & AI agents, ML training. Invitation and participant controls remain in the People section.
- Replaces primary Settings/About/Hardware sidebar entries with an account card immediately above the mode selector. Its submenu shows Settings, About VAOS and Log out, while the card displays the authenticated administrator.
- Adds revocable browser sessions and a local sign-in page to make logout effective despite cached HTTP Basic credentials. Sessions expire after eight hours and are invalidated by password changes. API tokens and MCP authorization remain unchanged. Logout does not stop running jobs.

Backend activation requires restarting VAOS after the active training is safely finished or stopped by its owner. Template/static edits can appear before restart, but an old backend cannot provide canonical Detection or account-session endpoints. Unsupported account controls show an explicit message and remain disabled. No service or training process was restarted during this change. No GPU browser preview was used.

Validation: 401 isolated Python tests and 23 JavaScript tests passed. All existing Statistics and Training Activity element IDs were preserved; disclosure markup is balanced. Browser-session tests cover credential rotation, expiry, revocation, cached-Basic logout bypass prevention and cross-origin denial. JavaScript tests cover lazy modal loading/unloading, section navigation and account error handling. No GPU-based visual validation was performed.
