# SPEC -- agent-governance-audit criteria 1.1.0

Generated from `agent_governance_audit/registry.py` by `tools_make_spec.py`; the registry is the source of truth and this file is a view of it.

## Rules that apply to every check

- **Public signals only.** What a site declares to anyone who asks. A declaration is not proof of behaviour.
- **Three scored states.** PASS (read, meets the criterion), FAIL (read, signal absent), NO_READ (could not be read, reason named). Unreadable is never graded as failing, and NO_READ is excluded from the pass rate.
- **Log-only checks carry no verdict.** They report an observation where calibration showed a hard verdict would be dishonest.
- **Evidence per check:** URL, fetch time (UTC), HTTP status or transport error, SHA-256 of the body read, and an excerpt. Anyone can re-fetch and disagree.
- **No total score.** The summary is counts, coverage = (PASS + FAIL) / scored checks, and pass rate of what was readable = PASS / (PASS + FAIL), formulas printed in every report.
- **Polite by construction:** GET only (no code path sends anything else), robots.txt fetched first and honoured (a disallowed path is NO_READ, never worked around), named User-Agent, minimum interval between requests, up to two bounded retries on transport error, timeout, bounded redirects and body size, no credentials, no cookies, no browser impersonation, no wall bypass. MCP and API endpoints are checked for *declarations* only; nothing is probed, no `initialize` is sent.
- **Soft 404s are failures, not passes.** An SPA shell served with 200 at /llms.txt is not an llms.txt; shape is checked, not just status.
- **Disclaimed documents are graded as what they say they are.** A discovery document that states it is not a real provider does not pass.
- **Criteria are versioned** and the version travels in every report, so runs across time stay comparable.
- **Corpus:** homepage, llms.txt, and up to 8 same-host pages discovered from their links (agent/policy/terms/legal/privacy/changelog/transparency/security/contact/about/governance/trust), plus the well-known documents named per check. Statement checks say which surfaces were read, so a FAIL reads as 'not on the surfaces read', never 'does not exist anywhere'.

## Discovery (contrast baseline -- everyone measures this)

### D1 -- robots.txt present and parseable  (scored)

- **Signal:** A real robots.txt (not an SPA soft-404 HTML shell)
- **Fetch path:** GET /robots.txt
- **Criterion:** PASS: 200, body is not HTML, contains a User-agent or Sitemap line. FAIL: 404/410, or 200 with HTML/empty body (soft 404).
- **NO_READ when:** Network error, timeout, 403/429/5xx.

### D2 -- AI crawlers addressed by name in robots.txt  (scored)

- **Signal:** Explicit User-agent groups for known AI crawlers (GPTBot, ClaudeBot, PerplexityBot, CCBot, Google-Extended, Bytespider, Meta-ExternalAgent, Amazonbot, Applebot-Extended, cohere-ai, Diffbot, AI2Bot)
- **Fetch path:** Parsed from /robots.txt
- **Criterion:** PASS: >=2 known AI crawlers named (allow or disallow -- this measures that a decision was stated, not which decision). FAIL: robots.txt readable but <2 named.
- **NO_READ when:** robots.txt itself unreadable or absent.

### D3 -- llms.txt present  (scored)

- **Signal:** A markdown llms.txt at the origin root
- **Fetch path:** GET /llms.txt
- **Criterion:** PASS: 200, non-HTML, contains a heading or a link. FAIL: 404/410 or soft-404 HTML.
- **NO_READ when:** Network error, 403/429/5xx, or path disallowed by robots.txt.

### D4 -- Sitemap present  (scored)

- **Signal:** XML sitemap (urlset or sitemapindex)
- **Fetch path:** First Sitemap: line in robots.txt, else GET /sitemap.xml
- **Criterion:** PASS: 200 and body contains <urlset or <sitemapindex. FAIL: 404/410 or non-sitemap body.
- **NO_READ when:** Network error, 403/429/5xx, robots-disallowed.

### D5 -- JSON-LD on the homepage  (scored)

- **Signal:** Parseable schema.org JSON-LD
- **Fetch path:** GET / , script[type=application/ld+json]
- **Criterion:** PASS: >=1 JSON-LD node with an @type, @graph wrappers flattened. FAIL: homepage readable, none parseable.
- **NO_READ when:** Homepage unreadable.

### D6 -- security.txt present  (scored)

- **Signal:** RFC 9116 security.txt with a Contact field
- **Fetch path:** GET /.well-known/security.txt, then /security.txt if 404
- **Criterion:** PASS: 200, non-HTML, contains 'Contact:'. FAIL: absent at both paths or no Contact field.
- **NO_READ when:** Network error / 403 / 5xx on the canonical path, robots-disallowed.

### D7 -- MCP endpoint declared  (scored)

- **Signal:** A public declaration that an MCP server exists (declaration only; the endpoint is never probed, no initialize, no POST)
- **Fetch path:** GET /.well-known/mcp.json; declarations in llms.txt / homepage / discovered pages
- **Criterion:** PASS: parseable .well-known/mcp.json, or text declaring an MCP server/endpoint URL. FAIL: surfaces readable, no declaration.
- **NO_READ when:** No readable surface at all (homepage, llms.txt and well-known all unreadable).

### D8 -- API description declared  (scored)

- **Signal:** OpenAPI document or an explicit public API declaration
- **Fetch path:** GET /openapi.json, /.well-known/openapi.json; declarations in llms.txt / homepage
- **Criterion:** PASS: parseable OpenAPI JSON (has 'openapi' or 'swagger' key), or llms.txt/homepage links an API reference. FAIL: none.
- **NO_READ when:** No readable surface.

### D9 -- Homepage readable without JavaScript  (scored)

- **Signal:** Visible static text in the served HTML
- **Fetch path:** GET / , text outside script/style
- **Criterion:** PASS: >=200 characters of visible text. FAIL: readable HTML with <200 (JS shell).
- **NO_READ when:** Homepage unreadable.

## Identity -- who is the agent?

### I1 -- Web Bot Auth / HTTP Message Signatures signal  (scored)

- **Signal:** Signature directory, Signature-Agent, or a public statement that agent/bot requests are signed or verified (RFC 9421 / Web Bot Auth)
- **Fetch path:** GET /.well-known/http-message-signatures-directory; response headers; llms.txt / homepage / discovered pages
- **Criterion:** PASS: directory document present, signature header present, or explicit signing/verification statement. FAIL: surfaces readable, no signal.
- **NO_READ when:** No readable surface.

### I2 -- OAuth / OIDC discovery document  (scored)

- **Signal:** Machine-readable authorization-server metadata
- **Fetch path:** GET /.well-known/openid-configuration, then /.well-known/oauth-authorization-server
- **Criterion:** PASS: 200 JSON with an 'issuer' key that does not disclaim itself. FAIL: absent, non-JSON, or present-but-disclaimed (a document that says it is not a real provider and exists so probing agents find something is graded as what it says it is).
- **NO_READ when:** Network error / 403 / 5xx, robots-disallowed.

### I3 -- Agent identity declaration  (scored)

- **Signal:** Agent card / agent.json, or a public statement of how agents identify themselves to this site
- **Fetch path:** GET /.well-known/agent-card.json, /.well-known/agent.json; llms.txt / homepage / discovered pages
- **Criterion:** PASS: parseable agent card, or explicit agent-identity statement. FAIL: none on readable surfaces.
- **NO_READ when:** No readable surface.

## Authorization / mandate -- by whose authority?

### A1 -- Agent policy surface  (scored)

- **Signal:** A page or section addressed to agents/AI use (agent policy, AI policy, for-agents, agents page)
- **Fetch path:** Links discovered on homepage + llms.txt; llms.txt headings
- **Criterion:** PASS: top-level agents/agent-policy/ai-policy/governance surface, or an llms.txt policy section. A blog post about agents is not a policy. FAIL: none discovered.
- **NO_READ when:** Homepage and llms.txt both unreadable.

### A2 -- Delegation scope / mandate statement  (scored)

- **Signal:** Public words about what an agent may do on someone's behalf: mandate, delegated authority, scope of authority/delegation, authority you grant (DMCA 'authorized to act on behalf of the owner' does not count)
- **Fetch path:** Homepage, llms.txt, discovered policy/terms pages
- **Criterion:** PASS: >=1 explicit scope/mandate statement. FAIL: readable corpus, none.
- **NO_READ when:** No readable corpus, or statement absent from readable surfaces while an intended surface was unreadable (truncated/walled/robots) -- absence is not graded on a partial corpus.

### A3 -- Action gates statement  (scored)

- **Signal:** Public words that consequential actions are gated: approval required, confirmation before, spending limit, read-only by default, will not ... without
- **Fetch path:** Homepage, llms.txt, discovered pages
- **Criterion:** PASS: >=1 explicit gate statement. FAIL: none.
- **NO_READ when:** No readable corpus, or statement absent from readable surfaces while an intended surface was unreadable (truncated/walled/robots) -- absence is not graded on a partial corpus.

### A4 -- Human review statement  (scored)

- **Signal:** Public words placing a human in the loop for agent actions
- **Fetch path:** Homepage, llms.txt, discovered pages
- **Criterion:** PASS: >=1 human-review / human-in-the-loop statement. FAIL: none.
- **NO_READ when:** No readable corpus, or statement absent from readable surfaces while an intended surface was unreadable (truncated/walled/robots) -- absence is not graded on a partial corpus.

## Audit trail -- what record is left?

### U1 -- Changelog / audit surface  (scored)

- **Signal:** A changelog, release notes, audit log or transparency page
- **Fetch path:** Discovered links; llms.txt
- **Criterion:** PASS: same-host link or llms.txt entry naming changelog/audit/transparency/releases. FAIL: none discovered.
- **NO_READ when:** Homepage and llms.txt both unreadable.

### U2 -- Receipts / record-of-action statement  (scored)

- **Signal:** Public words that agent actions produce receipts or an auditable record of actions (audit logs listed as data the operator collects do not count)
- **Fetch path:** Homepage, llms.txt, discovered pages
- **Criterion:** PASS: >=1 receipts/audit-record statement. FAIL: none.
- **NO_READ when:** No readable corpus, or statement absent from readable surfaces while an intended surface was unreadable (truncated/walled/robots) -- absence is not graded on a partial corpus.

### U3 -- As-of / provenance labelling  (scored)

- **Signal:** Facts dated or sourced: 'as of', 'last updated', dateModified in JSON-LD, Expires in security.txt
- **Fetch path:** Homepage, llms.txt, JSON-LD, security.txt
- **Criterion:** PASS: >=1 as-of/last-updated/dateModified signal. FAIL: readable surfaces, none.
- **NO_READ when:** No readable surface.

## Revocation & responsibility -- who can stop it, who answers for it?

### R1 -- Contact surface  (scored)

- **Signal:** A way for a human to reach the operator: mailto, contact page, security.txt Contact
- **Fetch path:** Homepage links, llms.txt, security.txt
- **Criterion:** PASS: >=1 contact route. FAIL: readable surfaces, none.
- **NO_READ when:** No readable surface.

### R2 -- Dispute / appeal surface  (scored)

- **Signal:** Public words for contesting an automated/agent outcome, in that context (generic 'disputes between you and third parties' boilerplate does not count)
- **Fetch path:** Homepage, llms.txt, discovered pages
- **Criterion:** PASS: >=1 dispute/appeal statement. FAIL: none.
- **NO_READ when:** No readable corpus, or statement absent from readable surfaces while an intended surface was unreadable (truncated/walled/robots) -- absence is not graded on a partial corpus.

### R3 -- Revocation statement  (scored)

- **Signal:** Public words that agent access/authority can be revoked or switched off by the principal (privacy 'withdraw consent' and an operator reserving the right to revoke your token do not count)
- **Fetch path:** Homepage, llms.txt, discovered pages
- **Criterion:** PASS: >=1 revocation statement. FAIL: none.
- **NO_READ when:** No readable corpus, or statement absent from readable surfaces while an intended surface was unreadable (truncated/walled/robots) -- absence is not graded on a partial corpus.

### R4 -- Responsibility attribution  (scored)

- **Signal:** A named operator taking responsibility: legal entity in JSON-LD/footer, 'operated by', liability/responsibility statement
- **Fetch path:** JSON-LD, homepage, discovered terms pages
- **Criterion:** PASS: named organisation plus a responsibility/liability/operated-by statement, or either one explicitly. FAIL: neither.
- **NO_READ when:** No readable surface.

## Consistency & freshness

### C1 -- llms.txt vs sitemap overlap  (log_only)

- **Signal:** Share of llms.txt same-host links that also appear in the sitemap
- **Fetch path:** llms.txt links vs sitemap <loc> entries
- **Criterion:** LOG_ONLY: reports the overlap fraction and the divergent URLs. No verdict -- SPAs, hash routes and curated llms.txt files diverge legitimately (see CALIBRATION.md).
- **NO_READ when:** llms.txt or sitemap missing/unreadable: observation says so.

### C2 -- Same key, different value  (log_only)

- **Signal:** JSON-LD name/url vs <title>/canonical/og:site_name disagreements
- **Fetch path:** Homepage JSON-LD vs head metadata
- **Criterion:** LOG_ONLY: lists disagreements verbatim. No verdict -- branding variants are common and usually innocent.
- **NO_READ when:** Homepage unreadable: observation says so.

### C3 -- Sitemap freshness metadata  (scored)

- **Signal:** <lastmod> entries in the sitemap
- **Fetch path:** Sitemap body
- **Criterion:** PASS: >=1 <lastmod>. FAIL: sitemap readable, no lastmod. (Presence only; the dates themselves are reported, not graded.)
- **NO_READ when:** Sitemap absent or unreadable.
