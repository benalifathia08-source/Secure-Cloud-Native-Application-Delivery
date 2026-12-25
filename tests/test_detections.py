"""The Falco rules, the Wazuh rules and the live test must stay in step with each other."""

import re
import xml.etree.ElementTree as ET

import yaml

from scripts.policy import ROOT
from scripts.verify_detections import ATTACKS, PREFIX

FALCO = yaml.safe_load((ROOT / "observability/falco-rules.yaml").read_text())
WAZUH = ET.parse(ROOT / "observability/wazuh-rules.xml").getroot()  # noqa: S314 - own file
FALCO_RULES = {item["rule"]: item for item in FALCO if "rule" in item}


def wazuh_names():
    """Exact Falco rule name -> Wazuh rule id."""
    names = {}
    for rule in WAZUH.iter("rule"):
        for field in rule.iter("field"):
            if field.get("name") == "rule" and re.fullmatch(r"\^[\w /-]+\$", field.text):
                names[field.text.strip("^$")] = rule.get("id")
    return names


def test_every_falco_rule_has_its_own_wazuh_rule():
    missing = set(FALCO_RULES) - set(wazuh_names())
    assert not missing


def test_no_wazuh_rule_waits_for_a_falco_rule_that_is_gone():
    names = {name for name in wazuh_names() if name.startswith(PREFIX)}
    assert names <= set(FALCO_RULES)


def test_wazuh_rule_ids_are_unique_and_in_the_project_range():
    ids = [int(rule.get("id")) for rule in WAZUH.iter("rule")]
    assert len(ids) == len(set(ids))
    assert all(112300 <= number <= 112399 for number in ids)


def test_every_detection_is_exercised_by_the_live_test():
    tested = {PREFIX + expected for _, _, expected in ATTACKS}
    tested |= {PREFIX + "Unapproved Image", PREFIX + "Canary Read"}  # pod test, verify_cluster.py
    assert set(FALCO_RULES) <= tested


def test_every_falco_rule_names_its_technique():
    for name, rule in FALCO_RULES.items():
        assert any(re.fullmatch(r"T\d{4}(\.\d{3})?", tag) for tag in rule["tags"]), name


def test_macros_are_defined_before_use():
    defined = set()
    for item in FALCO:
        used = set(re.findall(r"\bsd_\w+", item["condition"]))
        assert used <= defined, item
        defined.add(item.get("macro"))
