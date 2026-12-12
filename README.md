# agent-governance-audit

**The agent-readiness scanners we reviewed measure whether an agent *can* get something done on your site. This one measures whether it should, by whose authority, and who answers for it afterwards.**

Discovery is solved and mostly free: robots.txt, llms.txt, sitemaps, schema, MCP declarations. We have not found a published check for the layer underneath — how an agent identifies itself, what it was actually delegated to do, which actions are gated behind a human, what record is left, how the authority gets revoked, and whose name is on it when something goes wrong (if you know of one, open an issue and we will link it). Those are the questions that decide whether agent traffic is a channel or a liability, and on the four sites in the table below, most of them are answered nowhere in public.

This is a small, dependency-free CLI that reads a site's **public** signals and reports, check by check, what it found and what it could not read.

- **26 checks** — 24 scored, 2 log-only. Discovery is included as a contrast baseline; the point is identity, authorization/mandate, audit trail, revocation and responsibility, consistency.
- **No total score.** Counts, coverage, and a pass rate of what was readable, with both formulas printed in every report. A single number is how a wall becomes a zero and a placeholder file becomes a pass.
- **NO_READ is not FAIL.** Network error, 403, robots-disallowed, missing dependency: named, excluded from the pass rate, never graded.
- **Evidence per check:** URL, fetch time, status, SHA-256 of the body read, excerpt. Re-fetch it and disagree with us.
- **Polite by construction:** GET only (there is no code path that sends anything else), robots.txt first and honoured, named User-Agent, rate-limited, bounded redirects and body size, no credentials, no browser impersonation. MCP and API endpoints are checked for *declarations* — nothing is probed, no `initialize` is sent.
- **Criteria are versioned** (`1.1.0`) and the version travels in every report.

**No users yet.** This was built and calibrated on four sites in December 2026. Nobody depends on it, it has no adopters to point at, and the calibration log below is more honest about its limits than this paragraph is.

## Quickstart

Python 3.10+, standard library only. Nothing to install.

CI is not wired up yet — no workflow, no badge. The tests are run locally (26 passed, 2026-12-11, Python 3.12).

```bash
git clone https://github.com/vertciti/agent-governance-audit
cd agent-governance-audit

python3 -m agent_governance_audit audit https://example.com
python3 -m agent_governance_audit audit https://example.com --format json
python3 -m agent_governance_audit audit https://example.com --out-dir results
python3 -m agent_governance_audit checks          # the registry, with criteria
python3 -m unittest discover -s tests -v          # offline, no network
```

In CI, `--fail-on-fail` exits 1 if any scored check fails. NO_READ never fails a build — your pipeline should not go red because a proxy hiccuped.

### MCP

Read-only stdio server, two tools (`audit_url`, `list_checks`). There is deliberately no tool that writes, posts, registers or contacts anyone.

```bash
python3 -m agent_governance_audit mcp
```

```json
{
  "mcpServers": {
    "agent-governance-audit": {
      "command": "python3",
      "args": ["-m", "agent_governance_audit", "mcp"],
      "cwd": "/path/to/agent-governance-audit"
    }
  }
}
```

## What it found on four real sites

Run 2026-12-11 (UTC times and body hashes in each report), criteria 1.0.0, 24 scored checks + 2 log-only. Layer columns are PASS out of scored checks in that layer.

| Site | PASS | FAIL | NO_READ | Coverage | Discovery | Identity | Authorization | Audit trail | Revocation & responsibility | Why this site |
|---|---:|---:|---:|---:|---|---|---|---|---|---|
| vertciti.com | 9 | 15 | 0 | 100% | 5/9 | 0/3 | 0/4 | 2/3 | 1/4 | ours; audited first, criteria tightened by class, never by site |
| ora.ai | 13 | 11 | 0 | 100% | 7/9 | 2/3 | 1/4 | 1/3 | 1/4 | sells agent readiness; the contrast case |
| www.cloudflare.com | 16 | 8 | 0 | 100% | 9/9 | 1/3 | 0/4 | 2/3 | 3/4 | proposed Web Bot Auth; identity layer expected to show |
| www.ietf.org | 3 | 4 | 17 | 29% | 2/9 (4 unread) | 0/3 (2 unread) | 0/4 (4 unread) | 0/3 (3 unread) | 0/4 (4 unread) | standards body; homepage unreadable from our egress |

Full reports, evidence and all, in [`results/`](results/). Read the vertciti.com row first: that is our own site, it fails the entire identity and authorization layer, and no criterion was adjusted to make it look better — criteria are tightened by class, never by site (see [`CALIBRATION.md`](CALIBRATION.md)). Two of the false positives in the calibration log were ours. Read the coverage column with the counts: the ietf.org row is 17 NO_READ of 24 scored checks, so its PASS/FAIL counts describe a quarter of the instrument, not the site.

Three findings worth the trip:

1. **The authorization layer is nearly empty on the surfaces read.** On the surfaces this tool reads (homepage, llms.txt and up to 8 discovered same-host pages, English patterns), none of the three fully readable sites — a company that sells agent readiness, the company that proposed Web Bot Auth, and us — states a delegation scope, an action gate, a human-review control, or a revocation path for agents: A2, A3, A4 and R3 read 0/4, 0/4 and 0/4 (the fourth site was mostly unreadable). One partial exception: ora.ai passes A1, the policy-surface check, at 1/4 for the layer. Several discovery files are present on these sites. The governance sentences, by and large, are not.
2. **A discovery document that disclaims itself.** One site in the set publishes an OIDC discovery document whose own comment says it is an "agent discovery signal only — not a real OIDC provider", present so probing agents find something machine-readable. Status-code checking passes it. This tool reads the document and grades it as what it says it is. That is an observation about one document's self-description, not a claim about its publisher's intent.
3. **Terms-of-service boilerplate carries the governance vocabulary without making a governance statement about agents.** DMCA "authorized to act on behalf of the owner", privacy "withdraw consent", "we may revoke an abuse API token", "we are not responsible for…". Those sentences bind the site's users in their own contexts; they are not statements about agent delegation, gates or revocation, and treating them as such produced about a third of our first governance PASSes. [`CALIBRATION.md`](CALIBRATION.md) is the full list, and each one is now a regression test.

Update, same day: vertciti.com then published an agent-governance page, the
tool graded five of its statements FAIL, and the diagnosis found the tool at
fault -- truncated bodies graded as whole pages, `@graph` JSON-LD not
flattened, pattern families narrower than plain governance English.
Criteria 1.1.0 and the full record are in [`CALIBRATION.md`](CALIBRATION.md)
section 11; re-runs in `results-r3/` (ora.ai 15/9/0 with the disclaimed
document still FAIL, cloudflare.com 16/8/0, vertciti.com mostly NO_READ from
our truncating egress, all five statements PASS on complete bytes offline).
The table above stays as the 1.0.0 reading it was.

## Honest boundaries

- **Declaration is not behaviour.** This reads what a site says in public. A page that promises human approval for every payment may sit in front of a system that does no such thing, and a site with excellent internal controls and a silent website will read FAIL. Both errors are real; the excerpts are there so you can see which one you are looking at.
- **Not a compliance certification**, not legal advice, not a security test. It sends no payloads and tests no defences.
- **English patterns, capped corpus.** Statement checks read the homepage, llms.txt and up to 8 discovered same-host pages, and the pattern lists are English. A FAIL means "not found by these patterns on these surfaces", and the report names the surfaces.
- **Four sites is a smoke test.** No site in the set yet publishes a real mandate or revocation statement, so those checks have fixture and boilerplate coverage but no positive real-world example. A 10–20 site set is the next honest step.
- **Where you run it from changes what you can read.** ietf.org's homepage would not come through our egress proxy on any attempt, so most of its checks are NO_READ. Run it from somewhere else and you will get a fuller report — which is the argument for a CLI over a hosted scanner.

## Why no score

Because the interesting output is a list of sentences a site has not written yet, and a number hides which ones. If you need a number for a dashboard, `pass_rate_of_read` and `coverage` are both in the JSON with their formulas, and they should never be shown apart.

## Files

| | |
|---|---|
| [`SPEC.md`](SPEC.md) | Every check: signal, fetch path, criterion, NO_READ conditions. Generated from the registry so it cannot drift. |
| [`CALIBRATION.md`](CALIBRATION.md) | What the first real runs got wrong, and what is still wrong. |
| [`results/`](results/) | The four runs above, JSON and markdown. |
| `agent_governance_audit/` | `registry.py` (criteria), `fetch.py` (polite GET), `audit.py`, `report.py`, `cli.py`, `mcp_server.py` |
| `tests/` | 19 offline tests: a site that does it right, a bare site, a wall, robots disallow, SPA soft-404s, and every calibration false positive pinned. |

## Corrections

If we graded your site wrong, open an issue at
https://github.com/vertciti/agent-governance-audit/issues with the check id
and what we misread. Confirmed errors are fixed by class, never by site,
and the timed record of the original run stays in `results/` — the
correction lands as a new run, not a rewritten one.

## Provenance

The criteria are versioned (`1.1.0`) and the version travels in every
report. Every false positive and false negative found in calibration is
pinned as a regression test, and every published run carries its fetch
times and a SHA-256 of each body read, so a report can be re-checked
against the bytes it graded.

MIT. Issues and disagreement welcome — especially a site that publishes a real mandate or revocation statement, because we have not found one yet.
