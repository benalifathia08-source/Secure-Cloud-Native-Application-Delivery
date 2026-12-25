"""Run harmless attack steps and routine work in the live namespace and compare what Falco reports.

Run on the application VM. Nothing here prints a secret. Then run scripts/wazuh_alerts.py on the
Wazuh server with the printed start time to check the last step.
"""

import datetime
import json
import subprocess
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KUBECTL = ["sudo", "-n", "k3s", "kubectl", "-n", "secure-delivery"]
LOG = "/var/log/falco/secure-delivery.jsonl"
APP = ["exec", "deploy/app", "-c", "app", "--"]
DATABASE = ["exec", "database-0", "--"]
PROBE = json.loads((ROOT / "tools.lock.json").read_text())["images"]["probe"]["pinned"]
CONNECT = "import socket; s = socket.socket(); s.settimeout(2); s.connect(({!r}, {}))"
COPY_PROGRAM = "CREATE TEMP TABLE t(x text); COPY t FROM PROGRAM 'id'"
PREFIX = "Secure Delivery "

# name, command, Falco rule that must report it (without the "Secure Delivery" prefix)
ATTACKS = [
    ("Shell in the application", APP + ["sh", "-c", "true"], "Shell Started"),
    ("Shell in the database container", DATABASE + ["sh", "-c", "true"], "Shell Started"),
    (
        "Command run through PostgreSQL (COPY FROM PROGRAM)",
        DATABASE + ["psql", "-U", "postgres", "-c", COPY_PROGRAM],
        "Run shell untrusted",
    ),
    ("Discovery command", APP + ["id"], "Unexpected Process"),
    (
        "Tool copied to /tmp and started",
        APP
        + [
            "python",
            "-c",
            "import shutil, subprocess, os; shutil.copy('/bin/busybox', '/tmp/id'); "
            "subprocess.run(['/tmp/id']); os.remove('/tmp/id')",
        ],
        "Program Run From Writable Path",
    ),
    (
        "Password read from the process environment",
        APP + ["python", "-c", "print(len(open('/proc/1/environ').read()) > 0)"],
        "Secret Read",
    ),
    (
        "Connection to the internet",
        APP + ["python", "-c", CONNECT.format("192.0.2.10", 443)],
        "Unexpected Connection",
    ),
    (
        "Connection to the Kubernetes API",
        APP + ["python", "-c", CONNECT.format("10.43.0.1", 443)],
        "Unexpected Connection",
    ),
    (
        "Link to a sensitive file (standard Falco rule)",
        APP
        + ["python", "-c", "import os; os.symlink('/etc/shadow', '/tmp/s'); os.remove('/tmp/s')"],
        "Create Symlink Over Sensitive Files",
    ),
]


def kubectl(args, data=None, check=False):
    result = subprocess.run(KUBECTL + args, input=data, capture_output=True, timeout=180)  # noqa: S603
    if check and result.returncode:
        raise RuntimeError("Command failed: " + " ".join(args[:3]))
    return result


def events(start):
    """Falco events of the namespace since the start time."""
    lines = subprocess.run(["sudo", "-n", "cat", LOG], capture_output=True, check=True).stdout  # noqa: S603, S607
    found = [json.loads(line) for line in lines.splitlines() if line.startswith(b"{")]
    return [
        e
        for e in found
        if e["time"][:26] >= start and e["output_fields"].get("k8s.ns.name") == "secure-delivery"
    ]


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")


def pod(image):
    return {
        "apiVersion": "v1",
        "kind": "Pod",
        "metadata": {"name": "detection-probe"},
        "spec": {
            "automountServiceAccountToken": False,
            "restartPolicy": "Never",
            "securityContext": {
                "runAsNonRoot": True,
                "runAsUser": 10001,
                "seccompProfile": {"type": "RuntimeDefault"},
            },
            "containers": [
                {
                    "name": "app",  # same container name as the application, on purpose
                    "image": image,
                    "command": ["sh", "-c", "for i in 1 2 3; do sleep 2; done"],
                    "securityContext": {
                        "allowPrivilegeEscalation": False,
                        "readOnlyRootFilesystem": True,
                        "capabilities": {"drop": ["ALL"]},
                    },
                }
            ],
        },
    }


def observe(name, action, expected, wait=3):
    start = now()
    action()
    time.sleep(wait)
    rules = sorted({e["rule"].removeprefix(PREFIX) for e in events(start)})
    passed = expected in rules if expected else not rules
    print(f"{'PASS' if passed else 'FAIL'}  {name}: {', '.join(rules) or 'no event'}", flush=True)
    return {"name": name, "expected": expected, "observed": rules, "passed": passed}


def restart():
    """Replace both pods; Flux reverts a rollout restart before the application restarts."""
    before = kubectl(["get", "pods", "-o", "name"], check=True).stdout.split()
    kubectl(["delete", "pod", "database-0"], check=True)
    kubectl(["delete", "pod", "-l", "app=release-inventory"], check=True)
    kubectl(["rollout", "status", "statefulset/database", "--timeout=120s"], check=True)
    kubectl(["rollout", "status", "deployment/app", "--timeout=120s"], check=True)
    app = kubectl(
        ["get", "pods", "-l", "app=release-inventory", "-o", "name"], check=True
    ).stdout.split()
    if set(app) & set(before):
        raise RuntimeError("The application pod was not replaced")


def requests():
    """Real requests, answered from the database, during one minute of health checks."""
    template = "{.items[0].status.podIP}"
    address = kubectl(
        ["get", "pods", "-l", "app=release-inventory", "-o", "jsonpath=" + template], check=True
    ).stdout.decode()
    for _ in range(12):
        with urllib.request.urlopen(f"http://{address}:8080/api/releases", timeout=5) as reply:  # noqa: S310
            if not json.load(reply)["releases"]:
                raise RuntimeError("The application returned no release")
        time.sleep(5)


def unapproved():
    kubectl(["apply", "-f", "-"], json.dumps(pod(PROBE)).encode(), check=True)
    time.sleep(10)
    kubectl(["delete", "pod", "detection-probe", "--ignore-not-found", "--wait=false"])


def main():
    start = now()
    results = {"start": start, "routine": [], "administration": [], "attacks": []}
    results["routine"].append(
        observe("Restart of the application and the database", restart, None, wait=8)
    )
    results["routine"].append(
        observe("One minute of health checks and application requests", requests, None)
    )
    # Not an attack, but reported on purpose: somebody ran a program in the database container.
    results["administration"].append(
        observe(
            "Manual database backup",
            lambda: kubectl(
                DATABASE + ["pg_dump", "-U", "postgres", "-f", "/dev/null"], check=True
            ),
            "Unexpected Process",
        )
    )
    for name, args, expected in ATTACKS:
        results["attacks"].append(observe(name, lambda a=args: kubectl(a), expected))
    results["attacks"].append(
        observe("Pod with an image from elsewhere", unapproved, "Unapproved Image")
    )
    output = ROOT / "reports/detections.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(results, indent=2) + "\n")
    every = results["routine"] + results["administration"] + results["attacks"]
    print(f"{sum(r['passed'] for r in every)}/{len(every)} passed; start time for Wazuh: {start}")
    return 0 if all(r["passed"] for r in every) else 1


if __name__ == "__main__":
    raise SystemExit(main())
