"""Model the v0.5 preflight with fixture inputs. No ClickUp client is used."""

from dataclasses import dataclass, replace
import re


@dataclass(frozen=True)
class Registry:
    list_name: str = "PRD - New Product"
    initial_status: str = "backlog"
    capability_type: str = "drop_down"
    capability_options: tuple = ("Core Platform Services",)
    owner_type: str = "users"
    appointed_pm: str = "pm-fixture"
    selectable_members: tuple = ("pm-fixture",)


def verdict(target, *, exercise_only=False):
    if exercise_only:
        return "Not run"
    if not target or not target.list_name or not target.initial_status:
        return "Pending"
    if (
        target.capability_type != "drop_down"
        or "Core Platform Services" not in target.capability_options
        or target.owner_type != "users"
    ):
        return "Blocked"
    if target.appointed_pm not in target.selectable_members:
        return "Pending"
    return "Pass"


def evaluate(prd, template):
    assert re.findall(r"^## (\d+)\.", prd, re.M) == [str(i) for i in range(1, 16)]
    checklist = template.split("## Checklist preflight Registry PRD", 1)[1].split("## Bahan", 1)[0]
    for part in ("Business Capability", "Dropdown", "Doc Owner", "People", "PM penanggung jawab"):
        assert part in checklist
    ready = Registry()
    cases = [
        ("Local-only draft", ready, "Not run"),
        ("Unknown list", None, "Pending"),
        ("Missing Business Capability", replace(ready, capability_type=""), "Blocked"),
        ("Missing Doc Owner", replace(ready, owner_type=""), "Blocked"),
        ("Wrong Doc Owner type", replace(ready, owner_type="text"), "Blocked"),
        ("Missing capability option", replace(ready, capability_options=()), "Blocked"),
        ("PM unconfirmed", replace(ready, appointed_pm=""), "Pending"),
        ("Both fields present, PM selectable", ready, "Pass"),
    ]
    evidence = {}
    for name, settings, expected in cases:
        result = verdict(settings, exercise_only=name == "Local-only draft")
        assert result == expected, (name, result, expected)
        evidence[name] = result
    return {"sop_sections": 15, "live_preflight": "Not run", "cases": evidence,
            "g1_fixture_decision": "SYN-G1-D01",
            "scope": "simulate only with synthetic PRD and no ClickUp calls"}
