# Engineering decisions

## ADR-001 — GitHub-hosted CI and Flux deployment

Accepted 2026-10-23. Run untrusted pull-request work on disposable hosted runners. No public-repository self-hosted runner with lab access. Flux pulls approved deployment configuration; the Kubernetes API remains private. Promotion must depend on every security gate and reference the tested image digest. Flux is not itself a vulnerability gate.

## ADR-002 — Small read-only application

Accepted 2026-10-23. Use a Flask release inventory backed by PostgreSQL. Keep product behavior deliberately small so security controls are the focus. A SELECT-only database identity demonstrates least privilege. Credentials are generated locally and never committed. This is a local security lab, not an AWS/Azure production system.

## ADR-003 — Linux VM and k3s

Accepted 2026-10-23. Prefer an isolated Linux VM to installing a second virtualization stack on Windows. k3s provides network policy enforcement. Existing SOC workloads must not be modified until host identity and resource suitability are verified.

## ADR-004 — Complementary scanners

Accepted 2026-10-23. Gitleaks checks secrets; Trivy checks dependencies, images and configuration; Checkov checks a documented Kubernetes baseline; ZAP tests the running candidate; Falco detects runtime behavior. No blanket ignores or automatic suppression of unfixed vulnerabilities. Scanner infrastructure failure must block the release.

## ADR-005 — Host Falco and Wazuh collection

Accepted 2026-10-23. Prefer host-installed Falco writing JSON lines, collected by the existing Wazuh agent. This avoids weakening the application's Restricted namespace for a privileged sensor. Verify kernel compatibility and Wazuh field decoding before recording success.

## ADR-006 — Replace Debian application base after actual scan findings

Accepted 2026-10-23. The initial Debian bookworm base produced numerous unfixed HIGH/CRITICAL
OS findings. Keep the blocking policy and test the smaller official Alpine Python base.
The application has no dependency on glibc; psycopg distributes musllinux wheels.
Align the builder and runtime virtual-environment paths so executable shebangs remain valid.

## ADR-007 — Scoped PostgreSQL identity exception

Accepted 2026-10-23. Official PostgreSQL Alpine uses UID 70. Retain the vendor non-root identity
and all other restrictions. The later derived image removes an unused executable while retaining
that upstream identity. Changing the UID also requires reviewing initdb identity lookup and
persistent-volume ownership; raising a numeric UID alone does not improve this lab's isolation.
Record EX-001 for CKV_K8S_40 only, expiring 2027-02-27 (renewed after review on 2026-11-27). This does not waive root or privileged execution.

## ADR-008 — Private VM network, cluster-reachable API

Accepted 2026-10-23. A loopback-only API binding broke Kubernetes Service routing and k3s
agent connections. Use the default binding on the isolated NAT VM, without a router port forward
or public ingress. Kubernetes components need API reachability; loopback-only binding is not
a valid isolation mechanism for this cluster. kubeconfig remains mode 0600.

## ADR-009 — Isolated CI transport exception

Accepted 2026-10-23. ZAP's only finding in the second run was rule 10106, HTTP Only Site.
Retain it as informational for exactly http://app:8080 in the ephemeral Docker test context,
with no published ports or durable credentials. EX-002 expires 2027-02-27. Other targets
remain subject to the normal threshold; a future public ingress must use TLS.

## ADR-010 — Separate platform bootstrap from application reconciliation

Accepted 2026-10-23. A platform administrator creates the Restricted namespace and Flux
RBAC. Flux applies application resources using an impersonated namespace-scoped identity
that cannot read secrets, alter RBAC, create namespaces, or deploy outside the namespace.

## ADR-011 — Review necessary networking reconciliation privilege

Accepted 2026-10-23. Trivy KSV-0056 correctly identifies that Flux can change Services and
NetworkPolicies. This is required for delivery but limited to the application namespace.
EX-003 expires 2027-02-27 and applies only to this Role file. Scan both platform manifests
and final rendered application manifests so overlays cannot bypass configuration checks.

## ADR-012 — Selected application log forwarding

Accepted 2026-10-23. A host collector reads recent application pod logs, selects only known
HTTP event fields, deduplicates request IDs in bounded memory, and writes JSON for the Wazuh
agent. It does not forward arbitrary pod output, request data, or database credentials.
This lab collector polls every 15 seconds and is not a lossless production logging system.

## ADR-013 — Remove an unused vulnerable database executable

Accepted 2026-10-23. Scanning the official PostgreSQL image exposed HIGH/CRITICAL Go runtime
findings in `/usr/local/bin/gosu`. Since the database always starts as UID 70, its entrypoint
does not need the root-to-postgres helper. A minimal derived image removes it and sets USER 70.
Scan that final image, test it with a read-only root, and publish/promote its exact digest
alongside the application. No vulnerability suppression was added.

## ADR-014 — Minimal, machine-maintained release branch

Accepted 2026-10-23. Publish only application deployment files and release provenance to
`lab-release`, not the complete source tree or workflows. This keeps the GitOps trust boundary
small and avoids granting the promotion token workflow-editing privileges. Source commit and
CI run ID remain explicit in release.json. Reject stale main runs and mutable image references.

## ADR-015 — Pin controller images and restrict Kustomize sources

Accepted 2026-10-23. Render the pinned Flux release's installation manifests, replace controller
tags with verified registry digests, and disable remote Kustomize bases and cross-namespace
references. An upstream release/lock mismatch stops bootstrap for review.

## ADR-016 — Scan candidate ancestry, not unrelated branches

Accepted 2026-10-23. Scan the full history reachable from checked-out HEAD, plus the worktree.
Scanning every fetched branch lets an unmerged demonstration or untrusted branch block a clean
main release. Pull-request HEAD includes its proposed ancestry; main still scans all history
that can reach deployment. A real leaked credential must be revoked even if later removed.

## ADR-017 — Reviewed dependency update and scope boundary

Accepted 2026-10-23. Review Gunicorn 26.2.0's upstream release notes and the exact Dependabot
diff, refresh PR #1 against protected main, and require the complete security/integration
suite before merging. Keep the existing gthread server settings; do not enable the new
cleartext HTTP/2 feature. Verify the installed dependency in the running approved image.
[Upstream release](https://github.com/benoitc/gunicorn/releases/tag/26.2.0).

Close the original scope with repeatable written demonstrations and recovery evidence. A fresh operating-system VM rebuild, recorded video, off-host disaster
recovery, scheduled rescans and image signing remain explicitly outside the verified scope.
These are future enhancements, not reasons to describe the completed lab as a production system.

## ADR-018 — Patch base-image packages and renew reviewed exceptions

Accepted 2026-11-27. New HIGH findings in Alpine packages (krb5-libs, libxml2, libxslt) made the
Trivy image gates block every candidate, including Dependabot updates. The newest upstream
`python:3.12-alpine` and `postgres:17-alpine` images still shipped the vulnerable versions, while
Alpine had already published fixed packages. Both Dockerfiles therefore run `apk upgrade --no-cache`
after the pinned base image. Base digests stay pinned; the trade-off is that two builds of the same
commit can contain different patch-level packages. The scanned image digest is what gets promoted,
so the deployed artifact is still exactly the one that passed the gates. No CVE was suppressed.

The policy gate also failed on the three expired exceptions, as designed. Each was re-reviewed
against its original reasoning; the conditions are unchanged, so all three are renewed to 2027-02-27.

## ADR-019 — Pin base images by tag and digest

Accepted 2026-12-21. The Dockerfiles pinned base images by digest only. Without a tag, Dependabot
could not tell which variant was in use and proposed images that are not Alpine-based (PRs #16
and #17). The build gates blocked both, as designed: `apk` does not exist in the proposed Python
image. The Dockerfiles now name the tag and the digest (`python:3.12-alpine@sha256:...`), so the
build still uses the exact digest while updates stay on the intended variant. Both digests were
refreshed from the registry in the same change.

## ADR-020 — Report everything that is not the expected program

Accepted 2026-12-25. Until now the only runtime detection was a canary file. Falco's standard rules were
loaded, but no Wazuh rule accepted their events, so they were dropped.

Each container runs one known program. The new Falco rules therefore describe the expected behaviour and
report the rest, which needs no list of attack tools. The exceptions are narrow: process 1, the container
runtime's own first step, the PostgreSQL health check, and the helpers of the PostgreSQL start script.
A manual backup is reported on purpose. The approved image is recognised by its repository name; the digest
is already fixed by Flux.

Wazuh accepts any Falco event that comes from a container. Events of the virtual machine itself stay out: in
the saved logs nearly all of them were the lab's own Splunk and Wazuh agents.
