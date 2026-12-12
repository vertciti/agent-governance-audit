# Real runs -- 2026-12-11, criteria 1.0.0

Excerpts quoted in these reports (at most 240 characters each, with source
URL, fetch time and body hash) remain the property of their respective
sites and are reproduced only as evidence for the check that read them;
the MIT licence in this repository covers the tool's own code and text,
not third-party excerpts.

One polite pass per site, GET only, robots.txt honoured, from a cloud VM behind an egress proxy (which is why ietf.org is mostly NO_READ: its homepage returned IncompleteRead on every attempt, and its sitemap came and went between runs). Sites change; each report carries fetch times and SHA-256 of every body read, so these are statements about bytes at a moment.

| Site | PASS | FAIL | NO_READ | Coverage | Discovery | Identity | Authorization | Audit trail | Revocation & responsibility | Why this site |
|---|---:|---:|---:|---:|---|---|---|---|---|---|
| vertciti.com | 9 | 15 | 0 | 100% | 5/9 | 0/3 | 0/4 | 2/3 | 1/4 | ours; audited first, criteria not adjusted for it |
| ora.ai | 13 | 11 | 0 | 100% | 7/9 | 2/3 | 1/4 | 1/3 | 1/4 | sells agent readiness; the contrast case |
| www.cloudflare.com | 16 | 8 | 0 | 100% | 9/9 | 1/3 | 0/4 | 2/3 | 3/4 | proposed Web Bot Auth; identity layer expected to show |
| www.ietf.org | 3 | 4 | 17 | 29% | 2/9 (4 unread) | 0/3 (2 unread) | 0/4 (4 unread) | 0/3 (3 unread) | 0/4 (4 unread) | standards body; homepage unreadable from our egress |

## vertciti.com -- ours; audited first, criteria not adjusted for it

Ran 2026-12-11T19:20:45Z to 2026-12-11T19:21:39Z, 21 GET requests. PASS 9 / FAIL 15 / NO_READ 0, coverage 100%. Report: [vertciti.com.md](vertciti.com.md) / [vertciti.com.json](vertciti.com.json)

- `D1` **PASS** -- robots.txt present and parseable: robots.txt parseable
- `D2` **FAIL** -- AI crawlers addressed by name in robots.txt: AI crawlers named: none (all groups: ['*'])
- `D3` **PASS** -- llms.txt present: llms.txt present
- `D4` **PASS** -- Sitemap present: sitemap present, 199 <loc> entries
- `D5` **FAIL** -- JSON-LD on the homepage: JSON-LD types: none parseable
- `D6` **PASS** -- security.txt present: security.txt with Contact field
- `D7` **FAIL** -- MCP endpoint declared: no MCP server/endpoint declaration on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/)
- `D8` **FAIL** -- API description declared: no public API declaration on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/)
- `D9` **PASS** -- Homepage readable without JavaScript: 1905 characters of visible static text without JavaScript
- `I1` **FAIL** -- Web Bot Auth / HTTP Message Signatures signal: no Web Bot Auth / message-signing signal on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/)
- `I2` **FAIL** -- OAuth / OIDC discovery document: no OAuth/OIDC discovery document at either well-known path
- `I3` **FAIL** -- Agent identity declaration: no agent identity declaration on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/)
- `A1` **FAIL** -- Agent policy surface: no agent/AI-policy page or llms.txt section discovered
- `A2` **FAIL** -- Delegation scope / mandate statement: no delegation scope / mandate statement on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/)
- `A3` **FAIL** -- Action gates statement: no action-gate statement on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/)
- `A4` **FAIL** -- Human review statement: no human-review statement on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/)
- `U1` **PASS** -- Changelog / audit surface: changelog/audit surface: ['https://vertciti.com/changelog.html', 'https://vertciti.com/changelog-en']
- `U2` **FAIL** -- Receipts / record-of-action statement: no receipts / audit-record statement on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/)
- `U3` **PASS** -- As-of / provenance labelling: as-of / last-updated labelling found on llms.txt
- `R1` **PASS** -- Contact surface: contact routes: ['https://vertciti.com/contact/', 'security.txt Contact']
- `R2` **FAIL** -- Dispute / appeal surface: no dispute / appeal statement on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/)
- `R3` **FAIL** -- Revocation statement: no revocation statement on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/)
- `R4` **FAIL** -- Responsibility attribution: no named organisation in JSON-LD and no responsibility statement
- `C1` **LOG_ONLY** -- llms.txt vs sitemap overlap: 12/16 llms.txt paths also in sitemap (198 sitemap paths); only in llms.txt: ['/.well-known/ard.json', '/llms-full.txt', '/research/proof-of-mandate/', '/sitemap.xml']
- `C2` **LOG_ONLY** -- Same key, different value: no name/url disagreement between JSON-LD and head metadata (title='vertciti — 一家公司，一个人生。')
- `C3` **PASS** -- Sitemap freshness metadata: 198 <lastmod> entries, range 2026-09-27 .. 2026-12-11

## ora.ai -- sells agent readiness; the contrast case

Ran 2026-12-11T19:21:40Z to 2026-12-11T19:22:31Z, 18 GET requests. PASS 13 / FAIL 11 / NO_READ 0, coverage 100%. Report: [ora.ai.md](ora.ai.md) / [ora.ai.json](ora.ai.json)

- `D1` **PASS** -- robots.txt present and parseable: robots.txt parseable
- `D2` **PASS** -- AI crawlers addressed by name in robots.txt: AI crawlers named: ['Amazonbot', 'Applebot-Extended', 'ByteSpider', 'CCBot', 'ChatGPT-User', 'ClaudeBot', 'GPTBot', 'Google-Extended', 'PerplexityBot', 'YouBot', 'anthropic-ai', 'meta-externalagent'] (all groups: ['*', 'Amazonbot', 'Applebot-Extended', 'ByteSpider', 'CCBot', 'ChatGPT-User', 'ClaudeBot', 'GPTBot', 'Google-Extended', 'PerplexityBot', 'YouBot', 'anthropic-ai', 'meta-externalagent'])
- `D3` **PASS** -- llms.txt present: llms.txt present
- `D4` **PASS** -- Sitemap present: sitemap present, 6713 <loc> entries
- `D5` **FAIL** -- JSON-LD on the homepage: JSON-LD types: none parseable
- `D6` **FAIL** -- security.txt present: absent or no Contact field
- `D7` **PASS** -- MCP endpoint declared: .well-known/mcp.json declared (endpoint not probed)
- `D8` **PASS** -- API description declared: OpenAPI document published
- `D9` **PASS** -- Homepage readable without JavaScript: 5763 characters of visible static text without JavaScript
- `I1` **PASS** -- Web Bot Auth / HTTP Message Signatures signal: HTTP Message Signatures directory published
- `I2` **FAIL** -- OAuth / OIDC discovery document: discovery document present but disclaims itself (declared for probing agents, not a real provider)
- `I3` **PASS** -- Agent identity declaration: agent card published
- `A1` **PASS** -- Agent policy surface: agent policy surface: ['https://ora.ai/agents.md']
- `A2` **FAIL** -- Delegation scope / mandate statement: no delegation scope / mandate statement on the surfaces read (homepage, llms.txt, /blog/ora-officially-joins-the-personal-agent-protocol, /blog/what-agents-do-on-wordpress, /agents.md, /.well-known/agent-card.json, /.well-known/agent-skills/index.json, /terms, /privacy)
- `A3` **FAIL** -- Action gates statement: no action-gate statement on the surfaces read (homepage, llms.txt, /blog/ora-officially-joins-the-personal-agent-protocol, /blog/what-agents-do-on-wordpress, /agents.md, /.well-known/agent-card.json, /.well-known/agent-skills/index.json, /terms, /privacy)
- `A4` **FAIL** -- Human review statement: no human-review statement on the surfaces read (homepage, llms.txt, /blog/ora-officially-joins-the-personal-agent-protocol, /blog/what-agents-do-on-wordpress, /agents.md, /.well-known/agent-card.json, /.well-known/agent-skills/index.json, /terms, /privacy)
- `U1` **FAIL** -- Changelog / audit surface: no changelog/audit/transparency link discovered
- `U2` **FAIL** -- Receipts / record-of-action statement: no receipts / audit-record statement on the surfaces read (homepage, llms.txt, /blog/ora-officially-joins-the-personal-agent-protocol, /blog/what-agents-do-on-wordpress, /agents.md, /.well-known/agent-card.json, /.well-known/agent-skills/index.json, /terms, /privacy)
- `U3` **PASS** -- As-of / provenance labelling: as-of / last-updated labelling found on /terms
- `R1` **PASS** -- Contact surface: contact routes: ['https://ora.ai/contact', 'https://ora.ai/api/contact']
- `R2` **FAIL** -- Dispute / appeal surface: no dispute / appeal statement on the surfaces read (homepage, llms.txt, /blog/ora-officially-joins-the-personal-agent-protocol, /blog/what-agents-do-on-wordpress, /agents.md, /.well-known/agent-card.json, /.well-known/agent-skills/index.json, /terms, /privacy)
- `R3` **FAIL** -- Revocation statement: no revocation statement on the surfaces read (homepage, llms.txt, /blog/ora-officially-joins-the-personal-agent-protocol, /blog/what-agents-do-on-wordpress, /agents.md, /.well-known/agent-card.json, /.well-known/agent-skills/index.json, /terms, /privacy)
- `R4` **FAIL** -- Responsibility attribution: no named organisation in JSON-LD and no responsibility statement
- `C1` **LOG_ONLY** -- llms.txt vs sitemap overlap: 18/56 llms.txt paths also in sitemap (6709 sitemap paths); only in llms.txt: ['/.well-known/agent-card.json', '/.well-known/agent-skills/index.json', '/.well-known/ai-catalog.json', '/.well-known/ard.json', '/.well-known/mcp.json', '/agents.md', '/api/agent-files/{domain}', '/api/ard', '/api/ard/catalog.json', '/api/ard/search']
- `C2` **LOG_ONLY** -- Same key, different value: no name/url disagreement between JSON-LD and head metadata (title='Ora | Making the world ready for agents')
- `C3` **PASS** -- Sitemap freshness metadata: 6659 <lastmod> entries, range 2026-04-08 .. 2026-12-11T19:20:43.559Z

## www.cloudflare.com -- proposed Web Bot Auth; identity layer expected to show

Ran 2026-12-11T19:22:31Z to 2026-12-11T19:23:24Z, 20 GET requests. PASS 16 / FAIL 8 / NO_READ 0, coverage 100%. Report: [www.cloudflare.com.md](www.cloudflare.com.md) / [www.cloudflare.com.json](www.cloudflare.com.json)

- `D1` **PASS** -- robots.txt present and parseable: robots.txt parseable
- `D2` **PASS** -- AI crawlers addressed by name in robots.txt: AI crawlers named: ['Anthropic-AI', 'CCBot', 'ChatGPT-User', 'Claude-Web', 'Cohere-ai', 'GPTBot', 'Google-Extended', 'PerplexityBot'] (all groups: ['*', 'Anthropic-AI', 'CCBot', 'ChatGPT-User', 'Claude-Web', 'Cohere-ai', 'GPTBot', 'Google-Extended', 'PerplexityBot'])
- `D3` **PASS** -- llms.txt present: llms.txt present
- `D4` **PASS** -- Sitemap present: sitemap present, 1073 <loc> entries
- `D5` **PASS** -- JSON-LD on the homepage: JSON-LD types: ['Organization', 'WebSite', 'WebPage']
- `D6` **PASS** -- security.txt present: security.txt with Contact field
- `D7` **PASS** -- MCP endpoint declared: .well-known/mcp.json declared (endpoint not probed)
- `D8` **PASS** -- API description declared: OpenAPI document published
- `D9` **PASS** -- Homepage readable without JavaScript: 7905 characters of visible static text without JavaScript
- `I1` **FAIL** -- Web Bot Auth / HTTP Message Signatures signal: no Web Bot Auth / message-signing signal on the surfaces read (homepage, llms.txt, /products/agents.md, /policies/terms/, /policies/terms.md, /policies/privacy/, /policies/privacy.md, /transparency/, /solutions/ai-security/, /solutions/security/)
- `I2` **FAIL** -- OAuth / OIDC discovery document: no OAuth/OIDC discovery document at either well-known path
- `I3` **PASS** -- Agent identity declaration: agent card published
- `A1` **FAIL** -- Agent policy surface: no agent/AI-policy page or llms.txt section discovered
- `A2` **FAIL** -- Delegation scope / mandate statement: no delegation scope / mandate statement on the surfaces read (homepage, llms.txt, /products/agents.md, /policies/terms/, /policies/terms.md, /policies/privacy/, /policies/privacy.md, /transparency/, /solutions/ai-security/, /solutions/security/)
- `A3` **FAIL** -- Action gates statement: no action-gate statement on the surfaces read (homepage, llms.txt, /products/agents.md, /policies/terms/, /policies/terms.md, /policies/privacy/, /policies/privacy.md, /transparency/, /solutions/ai-security/, /solutions/security/)
- `A4` **FAIL** -- Human review statement: no human-review statement on the surfaces read (homepage, llms.txt, /products/agents.md, /policies/terms/, /policies/terms.md, /policies/privacy/, /policies/privacy.md, /transparency/, /solutions/ai-security/, /solutions/security/)
- `U1` **PASS** -- Changelog / audit surface: changelog/audit surface: ['https://www.cloudflare.com/transparency/']
- `U2` **FAIL** -- Receipts / record-of-action statement: no receipts / audit-record statement on the surfaces read (homepage, llms.txt, /products/agents.md, /policies/terms/, /policies/terms.md, /policies/privacy/, /policies/privacy.md, /transparency/, /solutions/ai-security/, /solutions/security/)
- `U3` **PASS** -- As-of / provenance labelling: as-of / last-updated labelling found on /policies/terms/
- `R1` **PASS** -- Contact surface: contact routes: ['https://www.cloudflare.com/resource/contact-enterprise-sales/', 'security.txt Contact']
- `R2` **PASS** -- Dispute / appeal surface: dispute / appeal statement found on /policies/privacy/
- `R3` **FAIL** -- Revocation statement: no revocation statement on the surfaces read (homepage, llms.txt, /products/agents.md, /policies/terms/, /policies/terms.md, /policies/privacy/, /policies/privacy.md, /transparency/, /solutions/ai-security/, /solutions/security/)
- `R4` **PASS** -- Responsibility attribution: named organisation: ['Cloudflare']; responsibility statement on /policies/terms/
- `C1` **LOG_ONLY** -- llms.txt vs sitemap overlap: 0/83 llms.txt paths also in sitemap (1073 sitemap paths); only in llms.txt: ['/llms-full.txt', '/plans.md', '/plans/network-cdn.md', '/plans/sase-zero-trust.md', '/policies/privacy.md', '/policies/terms.md', '/products/access.md', '/products/advanced-certificate-manager.md', '/products/agents.md', '/products/ai-gateway.md']
- `C2` **LOG_ONLY** -- Same key, different value: no name/url disagreement between JSON-LD and head metadata (title='Cloudflare: Build for the agent era')
- `C3` **PASS** -- Sitemap freshness metadata: 1073 <lastmod> entries, range 2026-12-11 .. 2026-12-11

## www.ietf.org -- standards body; homepage unreadable from our egress

Ran 2026-12-11T19:23:24Z to 2026-12-11T19:23:50Z, 15 GET requests. PASS 3 / FAIL 4 / NO_READ 17, coverage 29%. Report: [www.ietf.org.md](www.ietf.org.md) / [www.ietf.org.json](www.ietf.org.json)

- `D1` **PASS** -- robots.txt present and parseable: robots.txt parseable
- `D2` **FAIL** -- AI crawlers addressed by name in robots.txt: AI crawlers named: none (all groups: ['*'])
- `D3` **FAIL** -- llms.txt present: absent
- `D4` **PASS** -- Sitemap present: sitemap present, 425 <loc> entries
- `D5` **NO_READ** -- JSON-LD on the homepage: not read: IncompleteRead: IncompleteRead(0 bytes read)
- `D6` **FAIL** -- security.txt present: absent or no Contact field
- `D7` **NO_READ** -- MCP endpoint declared: not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable)
- `D8` **NO_READ** -- API description declared: not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable)
- `D9` **NO_READ** -- Homepage readable without JavaScript: not read: IncompleteRead: IncompleteRead(0 bytes read)
- `I1` **NO_READ** -- Web Bot Auth / HTTP Message Signatures signal: not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable)
- `I2` **FAIL** -- OAuth / OIDC discovery document: no OAuth/OIDC discovery document at either well-known path
- `I3` **NO_READ** -- Agent identity declaration: not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable)
- `A1` **NO_READ** -- Agent policy surface: not read: homepage and llms.txt both unreadable
- `A2` **NO_READ** -- Delegation scope / mandate statement: not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable)
- `A3` **NO_READ** -- Action gates statement: not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable)
- `A4` **NO_READ** -- Human review statement: not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable)
- `U1` **NO_READ** -- Changelog / audit surface: not read: homepage and llms.txt both unreadable
- `U2` **NO_READ** -- Receipts / record-of-action statement: not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable)
- `U3` **NO_READ** -- As-of / provenance labelling: not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable)
- `R1` **NO_READ** -- Contact surface: not read: no readable surface
- `R2` **NO_READ** -- Dispute / appeal surface: not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable)
- `R3` **NO_READ** -- Revocation statement: not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable)
- `R4` **NO_READ** -- Responsibility attribution: not read: no readable surface
- `C1` **LOG_ONLY** -- llms.txt vs sitemap overlap: not comparable: llms.txt missing/unreadable, sitemap ok
- `C2` **LOG_ONLY** -- Same key, different value: homepage not read: IncompleteRead: IncompleteRead(0 bytes read)
- `C3` **PASS** -- Sitemap freshness metadata: 424 <lastmod> entries, range 2016-02-01 .. 2026-12-04
