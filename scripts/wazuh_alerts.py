"""List the Falco alerts (rules 112300-112399) since a start time.

Run on the Wazuh server: sudo python3 wazuh_alerts.py 2026-12-25T09:48:24
"""

import collections
import json
import sys

ALERTS = "/var/ossec/logs/alerts/alerts.json"


def main():
    counts = collections.Counter()
    with open(ALERTS, encoding="utf-8", errors="replace") as lines:
        for line in lines:
            if '"id":"1123' not in line:
                continue
            alert = json.loads(line)
            data = alert.get("data", {})
            if data.get("time", "") >= sys.argv[1] and "falco" in alert["rule"]["groups"]:
                counts[(alert["rule"]["id"], alert["rule"]["level"], data["rule"])] += 1
    for (rule, level, name), count in sorted(counts.items()):
        print(f"{rule}  level {level:<2}  {count:>3}  {name}")


if __name__ == "__main__":
    main()
