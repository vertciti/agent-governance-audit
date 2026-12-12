"""Markdown rendering. JSON is the report; this is a view of it."""
from __future__ import annotations

CATEGORY_TITLES = {
    "discovery": "Discovery (contrast baseline -- everyone measures this)",
    "identity": "Identity -- who is the agent?",
    "authorization": "Authorization / mandate -- by whose authority?",
    "audit_trail": "Audit trail -- what record is left?",
    "revocation_responsibility": "Revocation & responsibility -- who can stop it, who answers for it?",
    "consistency": "Consistency & freshness",
}


def to_markdown(report: dict) -> str:
    s = report["summary"]
    lines = [
        f"# Agent governance audit -- {report['target']}",
        "",
        f"- Criteria version: `{report['criteria_version']}`",
        f"- Ran: {report['started_at']} to {report['finished_at']} "
        f"({report.get('requests_made')} GET requests, robots.txt honoured)",
        f"- Scored checks: {s['scored_checks']} -- **PASS {s['PASS']} / "
        f"FAIL {s['FAIL']} / NO_READ {s['NO_READ']}**, plus "
        f"{s['log_only_checks']} log-only observations",
        f"- Coverage: {s['coverage']:.0%}  ({s['coverage_formula']})",
        f"- Pass rate of what was readable: "
        + (f"{s['pass_rate_of_read']:.0%}" if s["pass_rate_of_read"] is not None else "n/a")
        + f"  ({s['pass_rate_formula']})",
        "",
        "NO_READ means the surface could not be read. It is never counted as a failure.",
        "",
    ]
    current = None
    for check in report["checks"]:
        if check["category"] != current:
            current = check["category"]
            lines += [f"## {CATEGORY_TITLES.get(current, current)}", "",
                      "| ID | Check | Status | Detail | Evidence |",
                      "|---|---|---|---|---|"]
        ev = "; ".join(
            f"{e['url']} [{e['status'] or e['error']}] sha256:{e['body_sha256'][:12]} @{e['fetched_at']}"
            for e in check["evidence"]) or "-"
        detail = str(check["detail"]).replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {check['id']} | {check['title']} | **{check['status']}** "
                     f"| {detail} | {ev.replace('|', chr(92) + '|')} |")
    lines += ["", "## Boundaries", ""]
    lines += [f"- {b}" for b in report["boundaries"]]
    lines.append("")
    return "\n".join(lines)
