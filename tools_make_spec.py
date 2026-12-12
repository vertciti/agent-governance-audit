#!/usr/bin/env python3
"""Regenerate SPEC.md from the check registry. Run after any criteria change."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from agent_governance_audit.registry import CHECKS, CRITERIA_VERSION
from agent_governance_audit.report import CATEGORY_TITLES

lines = [f"# SPEC -- agent-governance-audit criteria {CRITERIA_VERSION}", "",
 "Generated from `agent_governance_audit/registry.py` by `tools_make_spec.py`; "
 "the registry is the source of truth and this file is a view of it.", "",
 "## Rules that apply to every check", "",
 "- **Public signals only.** What a site declares to anyone who asks. A declaration is not proof of behaviour.",
 "- **Three scored states.** PASS (read, meets the criterion), FAIL (read, signal absent), NO_READ (could not be read, reason named). Unreadable is never graded as failing, and NO_READ is excluded from the pass rate.",
 "- **Log-only checks carry no verdict.** They report an observation where calibration showed a hard verdict would be dishonest.",
 "- **Evidence per check:** URL, fetch time (UTC), HTTP status or transport error, SHA-256 of the body read, and an excerpt. Anyone can re-fetch and disagree.",
 "- **No total score.** The summary is counts, coverage = (PASS + FAIL) / scored checks, and pass rate of what was readable = PASS / (PASS + FAIL), formulas printed in every report.",
 "- **Polite by construction:** GET only (no code path sends anything else), robots.txt fetched first and honoured (a disallowed path is NO_READ, never worked around), named User-Agent, minimum interval between requests, up to two bounded retries on transport error, timeout, bounded redirects and body size, no credentials, no cookies, no browser impersonation, no wall bypass. MCP and API endpoints are checked for *declarations* only; nothing is probed, no `initialize` is sent.",
 "- **Soft 404s are failures, not passes.** An SPA shell served with 200 at /llms.txt is not an llms.txt; shape is checked, not just status.",
 "- **Disclaimed documents are graded as what they say they are.** A discovery document that states it is not a real provider does not pass.",
 "- **Criteria are versioned** and the version travels in every report, so runs across time stay comparable.",
 "- **Corpus:** homepage, llms.txt, and up to 8 same-host pages discovered from their links (agent/policy/terms/legal/privacy/changelog/transparency/security/contact/about/governance/trust), plus the well-known documents named per check. Statement checks say which surfaces were read, so a FAIL reads as 'not on the surfaces read', never 'does not exist anywhere'.",
 ""]
current = None
for c in CHECKS:
    if c["category"] != current:
        current = c["category"]
        lines += [f"## {CATEGORY_TITLES[current]}", ""]
    lines += [f"### {c['id']} -- {c['title']}  ({c['mode']})", "",
              f"- **Signal:** {c['signal']}",
              f"- **Fetch path:** {c['path']}",
              f"- **Criterion:** {c['criterion']}",
              f"- **NO_READ when:** {c['no_read']}", ""]
pathlib.Path(__file__).with_name("SPEC.md").write_text("\n".join(lines))
print(f"SPEC.md: {len(CHECKS)} checks, criteria {CRITERIA_VERSION}")
