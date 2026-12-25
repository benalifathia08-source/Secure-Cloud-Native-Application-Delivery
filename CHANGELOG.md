# Changelog

## Runtime detections — 2026-12-25

- Six new Falco rules: shell, unexpected program, program from a writable path, secret read, unexpected
  connection and unapproved image. Each has a Wazuh rule.
- Wazuh now also accepts Falco's standard rules for containers; it had dropped them (ADR-020).
- New live test with ten attack steps and three normal situations, and tests that keep the Falco rules,
  the Wazuh rules and the live test in step.

## Maintenance — 2026-12-21

- Base images are pinned by tag and digest, so Dependabot stays on the Alpine variants (ADR-019).
- Refreshed the Python 3.12 and PostgreSQL 17 Alpine base images.
- Dependabot no longer proposes new Python or PostgreSQL release lines; those need a planned upgrade.
- A review found that protection of `main` was no longer active; it was enabled again with the
  declared policy.

## Maintenance — 2026-11-27

- New HIGH CVEs in Alpine packages (krb5-libs, libxml2, libxslt) blocked every candidate at the
  Trivy image gates. Both images now apply published Alpine fixes at build time (ADR-018).
- Reviewed EX-001, EX-002 and EX-003 after they expired and blocked releases; renewed to 2027-02-27.
- Consolidated project documentation and removed internal working notes.

## 0.1.1 maintenance — 2026-10-23

- Reviewed Gunicorn 26.2.0 update, full PR/main gates and live deployment verification.
- Repeated admission, RBAC, networking, runtime telemetry and backup/restore checks.
- Clarified the retained PostgreSQL identity exception and added a written demonstration.

## 0.1.1 — 2026-10-23

- Flask release inventory and PostgreSQL with a SELECT-only application identity.
- Sixteen fail-closed CI gate stages covering tests, repository policy, secrets, vulnerabilities,
  rendered configuration, real scanner negative fixtures, container integration and ZAP.
- Separate publication of the tested app/database image digests and scoped Flux reconciliation.
- Restricted k3s workloads, resource boundaries, default-deny networking and tested access controls.
- Falco modern-eBPF detection, selected application logs, and verified Wazuh indexing.
- Tested database backup/restore and durable GitOps rollback, with sanitized evidence.
- Protected main branch, expiring exceptions, operational runbooks and a backlog.
