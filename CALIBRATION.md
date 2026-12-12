# Calibration log

First real run: 2026-12-11, four sites, criteria still in draft. Every PASS
was checked back against its evidence excerpt. Roughly a third of the
governance-layer PASSes in that first pass were false, and they were false in
instructive ways. This file is the record; the fixes are pinned as regression
tests (`CalibrationRegressions` in `tests/test_audit.py`), and the numbers in
`results/` are from a full re-run after the fixes, under criteria 1.0.0.

## 1. Terms-of-service boilerplate matches almost everything

The single biggest source of false PASSes. Generic legal text contains much of
the governance vocabulary, without making a governance statement about agents:

| Check | What matched | What it actually was |
|---|---|---|
| A2 mandate/scope | "a person authorized to act on behalf of the owner" | DMCA takedown boilerplate |
| A4 human review | "including using human review as appropriate" | an obligation placed on the *user*, not a control offered by the site |
| U2 receipts | "statistical data, device generated reports and audit logs" | audit logs listed as data the operator collects about you |
| R2 dispute | "not a party to any transaction, commitment or dispute between you and any third party arising from an Agent Action" | a disclaimer of involvement -- the opposite of a dispute surface, and agent-scoped enough to beat a context filter |
| R3 revocation | "You may withdraw consent at any time" | privacy/cookie consent |
| R3 revocation | "may suspend or revoke an abuse API token in our reasonable discretion" | the operator revoking *you* |
| R4 responsibility | "at any time without notice or liability"; "The Administrator is solely responsible for the access" | a liability disclaimer; the customer's own admin |
| A2 mandate | "Proof of Mandate (whitepaper v0.9)"; "five elements of a verifiable mandate" | a publication title and its abstract, in a catalog (both on our own site) |
| R4 responsibility | "We are not responsible for the internal management" | a negation -- the pattern had no idea what "not" means |
| R4 responsibility | "on behalf of a company or another legal entity" | the reader's legal entity, not the operator's |

Fix: statement patterns are scoped to agent/action context *and* to who is
acting. Dispute must be something you may do; revocation must name agent
access, authorization, permission or mandate; responsibility must be the
operator's; mandate needs a verb. This trades recall for precision on
purpose: a site that states its controls in unusual words will read FAIL with
the surfaces named, which is a visible, arguable error. A false PASS is an
invisible one.

## 2. A discovery document that disclaims itself

One site in the set publishes `/.well-known/openid-configuration` whose own
`_comment` says it is an "agent discovery signal only - not a real OIDC
provider", present so that agents probing `.well-known` find something
machine-readable. Status-code-and-key checking passes it. That is exactly the
kind of signal this tool exists to catch, so I2 now reads the document and
grades a self-disclaimed one as what it says it is, with the reason in the
report. Expect more of this as readiness scores become a market: the cheapest
way to raise a score is to publish the files the scanner looks for.

The same site's HTTP Message Signatures directory, by contrast, contains real
Ed25519 keys and a contact, and passes I1 on its merits.

## 3. A blog post about agents is not an agent policy

A1 first matched `/blog/what-agents-do-on-wordpress` and
`/products/agents.md`. Now the surface must be top-level
(agents / agent-policy / ai-policy / for-agents / governance) or a policy
section in llms.txt. Similarly U1 no longer counts a bare "audit" in a URL
(our own `/skills/s4-audit.html` matched), nor API route templates such as
`/api/ranker/releases/{version}/rules`.

## 4. llms.txt in the wild is not always markdown links

Our own llms.txt lists bare URLs; link extraction that only understood
`[label](url)` found no same-host links at all, which silently shrank the
corpus and made several checks read FAIL for the wrong reason. Both forms are
extracted now. Lesson worth keeping: a corpus bug looks exactly like a site
with nothing to say.

## 5. Transport errors are not all timeouts

The retry path first covered timeouts and URLError only. Real runs produced
`IncompleteRead` and `RemoteDisconnected` (an egress proxy in the middle).
One bounded retry now covers any transport error. What still fails after that
is NO_READ with the error named -- ietf.org's homepage did exactly that on
both attempts, so most of its checks are NO_READ at low coverage (21-29% across
runs, as the sitemap came and went too) rather than a failing grade. That is the discipline working, and it is also a reminder
that where you run an audit from changes what you can read.

## 6. Sites change under you

Between runs minutes apart, vertciti.com's sitemap read 196, then 30,
then 116, then 44 `<loc>` entries and its llms.txt revision stamp changed -- the site was
being published while we audited it. ietf.org's sitemap read 114 entries in
one run and 556 in another. This is why every check carries a fetch time and
a SHA-256 of the body read: a report is a statement about bytes at a moment,
not about a company.

## 7. Freshness metadata is often bulk-generated

One sitemap carries the same `<lastmod>` -- today -- on all 1,073 URLs. A
same-day stamp on every URL carries no discriminating information (a
whole-site rebuild that day would produce exactly this, truthfully), so
this file makes no claim about whether any individual date is accurate.
C3 grades presence only and prints the range, because grading the dates
would reward exactly this. If a future criteria version wants to say
more, it has to cross-check lastmod against something the site does not
control.

## 8. Log-only, and why

- **C1 llms.txt vs sitemap overlap.** Real readings: 0/83 (llms.txt points at
  `.md` mirrors the sitemap has never heard of), 18/56 (well-known documents
  and agent surfaces are in llms.txt only), and a small site whose overlap
  moved between runs because it was being published at the time. All three are defensible
  publishing choices. A threshold here would grade taste. It reports the
  fraction and the divergent URLs, no verdict.
- **C2 same key, different value.** Branding variants between og:site_name,
  JSON-LD name and canonical are common and usually innocent. Verbatim
  listing, no verdict.

## 9. Known residual false positives (not tuned away)

Statement checks detect words on the surfaces read. They do not yet
distinguish a site's own controls from a product it describes:

- In one run vertciti.com passed D7/D8/U2 on llms.txt lines describing a
  product's MCP server, REST API and per-verdict SHA-256 receipts -- a product
  whose demo the same file said was temporarily offline. (The site was
  republished during calibration and those lines moved; the class of error
  stands.) The declaration was real; whether it was *this site's* agent
  surface is a fair question the excerpt lets a reader answer.
- Cloudflare passes R2 on a privacy-rights appeal ("may appeal our
  decision"), which is a real appeal path but not one for agent actions.

Both are left in, named here, rather than patched with site-specific rules.
Criteria get tightened by class, never by site -- including ours.

## 10. What four sites cannot tell you

Four sites is a smoke test, not a calibration set. The pattern lists are
English-only (our own homepage is largely Chinese, and its governance words
would not match in Chinese), the corpus is capped at 8 discovered pages, and
no site in the set yet exercises a real mandate/revocation statement, so
A2/A3/R3 have fixture coverage and boilerplate coverage but no positive
real-world example. A 10-20 site set with at least a few sites that genuinely
publish agent controls is the next honest step, and until then the FAILs in
that layer should be read as "not found by these patterns on these surfaces".

## 11. Second calibration (2026-12-11, criteria 1.1.0): the false negatives

A site in the set published a real agent-governance page -- delegation scope,
action gates, revocation, responsibility, in plain English -- and the tool
graded five of those statements FAIL. Diagnosis, per check, because the
causes were different and only one was the obvious one:

**The body never arrived.** Behind an egress proxy, `urllib`'s
`read(amt)` returns a truncated body *silently* when the connection drops
mid-transfer: 12-37 KB of a declared 44,488-byte page, a different amount
every attempt, no exception. Navigation comes first in the markup, so what
arrived was menus and what was graded missing was the article. `curl` from
the same machine got the full body every time, which is how the truncation
was caught -- the revocation patterns matched the full text fine. Fix: a
read shorter than the declared `Content-Length` is a transport error
(`incomplete_read: N of M bytes`), retried up to twice, otherwise NO_READ;
and statement absence is never graded FAIL while an intended corpus surface
was unreadable, because the words may be exactly on the page that did not
read. Residual, named: chunked responses with no Content-Length can still
truncate undetectably, and from that egress the site in question now reads
mostly NO_READ at low coverage instead of confidently wrong. That is the
discipline working; where you run an audit from changes what you can read.

**`@graph` JSON-LD was not flattened.** The wrapper node has no `@type`; the
Organization is one level down. This is how Yoast/WordPress and many static
generators ship structured data, so D5 said "none parseable" and R4 found no
named organisation on a homepage carrying both. A tool bug, not a site gap.

**Pattern families were narrower than plain governance English.** "Every
payment requires Jane Doe's approval" missed because a named approver sat
between verb and noun. "Where a person must decide" and "made by the founder
personally" are human-in-the-loop statements with no "human review" in them.
The dispute surface was phrased as verification ("want to know whether it
was authorized, write to..."), and responsibility as "answer for what is
published". Fixes are synonym families with subjects and verbs, not looser
keywords, and the boilerplate regressions from section 1 still hold: on
re-run, the other two sites' governance FAILs stayed FAIL and the
self-disclaimed OIDC document stayed FAIL. Inline tags also split sentences
across extracted lines ("write to <a>us</a> with..."), so statement text is
whitespace-normalised; periods still bound every pattern.

**A route template is not a page.** Corpus discovery followed
`/api/agent-files/{domain}` from llms.txt, got a 400, and -- under the new
partial-corpus rule -- that one template turned six statement checks
NO_READ. Templated URLs are skipped at discovery.

What was *not* the cause, checked rather than assumed: navigation noise
(the full text extracts fine, patterns search all of it), the 8-page corpus
cap (the governance page was in the corpus), and the site's JSON-LD (present
and valid). Fixtures in `FalseNegativeRegressions` pin all of it with
synthetic pages; the code contains no site names.

Re-run under 1.1.0 (`results-r3/`): one site 15 PASS / 9 FAIL / 0 NO_READ
with the disclaimed discovery document still FAIL, one 16 / 8 / 0, and the
site behind the truncating egress 5 / 1 / 18 at 25% coverage -- with the
same pages fetched complete and run through the auditor offline, its five
governance statements and JSON-LD all PASS. Both readings are reported;
neither is averaged away.
