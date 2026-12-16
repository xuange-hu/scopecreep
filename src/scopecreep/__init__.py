"""scopecreep - OAuth/API permission scope creep analyzer.

Zero dependency. Distinct detector; shared evidence-first report core.
Every finding carries source, line, rule id and a truncated raw evidence line.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from ._core import (SEVERITIES, SEV_ORDER, Finding, Report, Rule, build_report,
                    make, passes, render_json, render_text)

RULES: tuple[Rule, ...] = (
    Rule("SC001", 'admin scope added', "critical", 'a privileged scope appeared in the new grant'),
    Rule("SC002", 'write scope added', "high", 'a write scope was added to a previously read-only grant'),
    Rule("SC003", 'scope count increased', "medium", 'total number of granted scopes grew'),
    Rule("SC004", 'scope undocumented', "low", 'new scope is absent from the changelog'),
)
RULE_BY_ID = {r.id: r for r in RULES}


_ADMIN = {"repo", "admin", "*", "full", "sudo", "workflow"}


def audit_files(before_path: str, after_path: str) -> Report:
    try:
        before = json.loads(Path(before_path).read_text(encoding="utf-8"))
        after = json.loads(Path(after_path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        r = Report()
        r.errors.append(str(exc))
        return r
    old = set(before.get("scopes", []))
    new = set(after.get("scopes", []))
    added = new - old
    changelog = " ".join(after.get("changelog", [])).lower()
    findings = []
    for scope in sorted(added):
        base = scope.split(":")[-1].lower()
        if ":" not in scope and (base in _ADMIN or scope.lower() in _ADMIN):
            findings.append(make(RULE_BY_ID, "after.json", 1, "SC001", "+" + scope + " (admin)"))
        elif scope.lower().startswith("write") or ":write" in scope.lower():
            findings.append(make(RULE_BY_ID, "after.json", 1, "SC002", "+" + scope + " (write)"))
        if scope.lower() not in changelog:
            findings.append(make(RULE_BY_ID, "after.json", 1, "SC004", "+" + scope + " undocumented"))
    if len(new) > len(old):
        findings.append(make(RULE_BY_ID, "after.json", 1, "SC003",
                             f"{len(old)} -> {len(new)} scopes"))
    return build_report(findings, scanned=len(new))


def audit_file(path, *extra):
    report = Report()
    report.errors.append("this tool needs two inputs; call audit_files(first, second)")
    return report
