# VAOS 1.3.4 — source update (not yet published)

Fixes About → Check for updates when the unauthenticated GitHub REST quota is exhausted. HTTP 403/429 now triggers a bounded, credential-free HEAD request to the official public latest-release permalink; only a same-repository stable semantic-version tag is accepted. Response HTML and arbitrary remote links are not used. No authentication token is requested or sent.

Manual checks bypass cached results. Failure caching is reduced from one hour to 30 seconds; successful automatic checks remain cached for one hour. The UI distinguishes rate limiting from an unavailable connection. The authenticated release endpoint accepts `refresh=true`; normal background checks preserve caching and opt-out behavior.

The issue was reproduced locally as HTTP 403 “rate limit exceeded”; the permalink returned v1.3.3. The fixed checker was verified against the live published release. Regression coverage includes rate-limit fallback, unsafe/prerelease URL rejection, failure expiry, forced refresh and authenticated route behavior.

Running services must restart to load backend changes. Active training was not interrupted. This source version does not create or publish a new GitHub release.

Validation: **393 Python tests and 10 JavaScript tests passed**. The live checker returned `status=ok`, `latest=1.3.3`, `source=github_latest_permalink` despite the REST quota error. The observed running backend was 1.2.6 with training active at epoch 8/20; it was left running.
