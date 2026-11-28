# Dependency update policy

Dependabot checks Python requirements and GitHub Actions weekly. Routine updates
are grouped into one Python proposal and one Actions proposal, with at most one
open routine pull request per ecosystem. This replaces one branch per dependency.

Security updates use separate wildcard groups for each ecosystem. GitHub's
security-update queue is independent of the routine pull-request limit, so urgent
security proposals can create additional branches. Repository security alerts,
automatic security updates and secret-scanning protection remain enabled.

All proposed versions, including major upgrades, require review and passing CI.
Grouping never merges or installs an update automatically. A failing group stays
outside `main`; individual changes can be split for investigation when necessary.
No dependency version is changed by this configuration update itself.

Existing individual proposals may remain visible until Dependabot processes the
new configuration and replaces them with grouped proposals. Superseded branches
can then be deleted after their pull requests close. Closing an old proposal does
not erase its review history. Do not suppress a dependency or security alert merely
to reduce the branch count.

The published stable application release remains v1.3.24. Source configuration
1.3.25 is a subsequent change and does not create a stable tag or release. The
operator's full publishing workflow is required for the next stable publication.

Reference: https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference
