# Evidence index

All files in this directory contain actual observed results, with private addresses, agent
identities, credentials, full raw events and kubeconfigs excluded.

| File | What it proves |
|---|---|
| ci-gates.json | All hosted security gates passed for the recorded source commit |
| scanner-negative-tests.json | Real scanners rejected generated secret and insecure workload fixtures |
| admission-rbac-runtime.json | Restricted admission and deployment identity limits were enforced |
| network-isolation.json | Equivalent ready clients had allowed versus denied application connectivity |
| runtime-detection.json | A controlled container canary read produced a level-10 Wazuh alert |
| runtime-detections.json | Ten attack steps raised Falco events and Wazuh alerts; a restart and normal requests raised none |
| indexed-alerts.json | Runtime and selected application alerts reached the Wazuh indexer |
| backup-restore.json | A private backup restored successfully into a disposable database |
| rejected-demo.json | The intentionally insecure PR failed secret and configuration gates |
| release-before-rollback.json | Version 0.1.1 ran with the configured immutable image digest |
| rollback-action.json | A new Git commit restored a previously approved release without force push |
| release-after-rollback.json | Version 0.1.0 became healthy with the expected runtime digest |
| release-restored-current.json | Version 0.1.1 was restored after the recovery test |
| dependency-update-ci.json | All sixteen main gates passed after the Gunicorn 26.2.0 update |
| final-live-check.json | Updated dependency ran healthy, both image digests matched, Flux was Ready and test resources were removed |
| final-cluster-verification.json | Repeated live admission, RBAC, network allow/deny and runtime canary checks passed |
| final-indexed-alerts.json | Fresh runtime and application events reached the Wazuh indexer over verified TLS |
| final-backup-restore.json | Final private backup restored with the expected inventory; disposable restore database removed |
| final-branch-protection.json | Main still requires the Actions verify check and PR, including administrators |

The runtime canary is a controlled simulation, not a claim of a successful exploit.
Workflow artifacts contain detailed scanner reports and expire after seven days; these
sanitized summaries preserve essential results. See [validation](../docs/VALIDATION.md) for run links and limitations.
