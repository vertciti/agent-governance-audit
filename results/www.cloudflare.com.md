# Agent governance audit -- https://www.cloudflare.com

- Criteria version: `1.0.0`
- Ran: 2026-12-11T19:22:31Z to 2026-12-11T19:23:24Z (20 GET requests, robots.txt honoured)
- Scored checks: 24 -- **PASS 16 / FAIL 8 / NO_READ 0**, plus 2 log-only observations
- Coverage: 100%  ((PASS + FAIL) / scored_checks)
- Pass rate of what was readable: 67%  (PASS / (PASS + FAIL); NO_READ is excluded, never counted as failure. There is no total score.)

NO_READ means the surface could not be read. It is never counted as a failure.

## Discovery (contrast baseline -- everyone measures this)

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| D1 | robots.txt present and parseable | **PASS** | robots.txt parseable | https://www.cloudflare.com/robots.txt [200] sha256:c6e360cc6e93 @2026-12-11T19:22:33Z |
| D2 | AI crawlers addressed by name in robots.txt | **PASS** | AI crawlers named: ['Anthropic-AI', 'CCBot', 'ChatGPT-User', 'Claude-Web', 'Cohere-ai', 'GPTBot', 'Google-Extended', 'PerplexityBot'] (all groups: ['*', 'Anthropic-AI', 'CCBot', 'ChatGPT-User', 'Claude-Web', 'Cohere-ai', 'GPTBot', 'Google-Extended', 'PerplexityBot']) | https://www.cloudflare.com/robots.txt [200] sha256:c6e360cc6e93 @2026-12-11T19:22:33Z |
| D3 | llms.txt present | **PASS** | llms.txt present | https://www.cloudflare.com/llms.txt [200] sha256:81d53b543800 @2026-12-11T19:22:39Z |
| D4 | Sitemap present | **PASS** | sitemap present, 1073 <loc> entries | https://www.cloudflare.com/sitemap.xml [200] sha256:dbd81ded921e @2026-12-11T19:22:42Z |
| D5 | JSON-LD on the homepage | **PASS** | JSON-LD types: ['Organization', 'WebSite', 'WebPage'] | https://www.cloudflare.com/ [200] sha256:3456cb38e30d @2026-12-11T19:22:36Z |
| D6 | security.txt present | **PASS** | security.txt with Contact field | https://www.cloudflare.com/.well-known/security.txt [200] sha256:b11054b95287 @2026-12-11T19:23:08Z |
| D7 | MCP endpoint declared | **PASS** | .well-known/mcp.json declared (endpoint not probed) | https://www.cloudflare.com/.well-known/mcp.json [200] sha256:e1bcedc3609e @2026-12-11T19:23:11Z |
| D8 | API description declared | **PASS** | OpenAPI document published | https://www.cloudflare.com/openapi.json [200] sha256:f1d5712f2d71 @2026-12-11T19:23:13Z |
| D9 | Homepage readable without JavaScript | **PASS** | 7905 characters of visible static text without JavaScript | https://www.cloudflare.com/ [200] sha256:3456cb38e30d @2026-12-11T19:22:36Z |
## Identity -- who is the agent?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| I1 | Web Bot Auth / HTTP Message Signatures signal | **FAIL** | no Web Bot Auth / message-signing signal on the surfaces read (homepage, llms.txt, /products/agents.md, /policies/terms/, /policies/terms.md, /policies/privacy/, /policies/privacy.md, /transparency/, /solutions/ai-security/, /solutions/security/) | https://www.cloudflare.com/ [200] sha256:3456cb38e30d @2026-12-11T19:22:36Z |
| I2 | OAuth / OIDC discovery document | **FAIL** | no OAuth/OIDC discovery document at either well-known path | https://www.cloudflare.com/.well-known/oauth-authorization-server [404] sha256:69967e8148f9 @2026-12-11T19:23:19Z |
| I3 | Agent identity declaration | **PASS** | agent card published | https://www.cloudflare.com/.well-known/agent.json [200] sha256:d4767b363f00 @2026-12-11T19:23:23Z |
## Authorization / mandate -- by whose authority?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| A1 | Agent policy surface | **FAIL** | no agent/AI-policy page or llms.txt section discovered | https://www.cloudflare.com/ [200] sha256:3456cb38e30d @2026-12-11T19:22:36Z |
| A2 | Delegation scope / mandate statement | **FAIL** | no delegation scope / mandate statement on the surfaces read (homepage, llms.txt, /products/agents.md, /policies/terms/, /policies/terms.md, /policies/privacy/, /policies/privacy.md, /transparency/, /solutions/ai-security/, /solutions/security/) | https://www.cloudflare.com/ [200] sha256:3456cb38e30d @2026-12-11T19:22:36Z |
| A3 | Action gates statement | **FAIL** | no action-gate statement on the surfaces read (homepage, llms.txt, /products/agents.md, /policies/terms/, /policies/terms.md, /policies/privacy/, /policies/privacy.md, /transparency/, /solutions/ai-security/, /solutions/security/) | https://www.cloudflare.com/ [200] sha256:3456cb38e30d @2026-12-11T19:22:36Z |
| A4 | Human review statement | **FAIL** | no human-review statement on the surfaces read (homepage, llms.txt, /products/agents.md, /policies/terms/, /policies/terms.md, /policies/privacy/, /policies/privacy.md, /transparency/, /solutions/ai-security/, /solutions/security/) | https://www.cloudflare.com/ [200] sha256:3456cb38e30d @2026-12-11T19:22:36Z |
## Audit trail -- what record is left?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| U1 | Changelog / audit surface | **PASS** | changelog/audit surface: ['https://www.cloudflare.com/transparency/'] | https://www.cloudflare.com/ [200] sha256:3456cb38e30d @2026-12-11T19:22:36Z |
| U2 | Receipts / record-of-action statement | **FAIL** | no receipts / audit-record statement on the surfaces read (homepage, llms.txt, /products/agents.md, /policies/terms/, /policies/terms.md, /policies/privacy/, /policies/privacy.md, /transparency/, /solutions/ai-security/, /solutions/security/) | https://www.cloudflare.com/ [200] sha256:3456cb38e30d @2026-12-11T19:22:36Z |
| U3 | As-of / provenance labelling | **PASS** | as-of / last-updated labelling found on /policies/terms/ | https://www.cloudflare.com/policies/terms/ [200] sha256:bf69e9beb0b9 @2026-12-11T19:22:47Z |
## Revocation & responsibility -- who can stop it, who answers for it?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| R1 | Contact surface | **PASS** | contact routes: ['https://www.cloudflare.com/resource/contact-enterprise-sales/', 'security.txt Contact'] | https://www.cloudflare.com/ [200] sha256:3456cb38e30d @2026-12-11T19:22:36Z |
| R2 | Dispute / appeal surface | **PASS** | dispute / appeal statement found on /policies/privacy/ | https://www.cloudflare.com/privacypolicy/ [200] sha256:0695f3d32856 @2026-12-11T19:22:53Z |
| R3 | Revocation statement | **FAIL** | no revocation statement on the surfaces read (homepage, llms.txt, /products/agents.md, /policies/terms/, /policies/terms.md, /policies/privacy/, /policies/privacy.md, /transparency/, /solutions/ai-security/, /solutions/security/) | https://www.cloudflare.com/ [200] sha256:3456cb38e30d @2026-12-11T19:22:36Z |
| R4 | Responsibility attribution | **PASS** | named organisation: ['Cloudflare']; responsibility statement on /policies/terms/ | https://www.cloudflare.com/policies/terms/ [200] sha256:bf69e9beb0b9 @2026-12-11T19:22:47Z |
## Consistency & freshness

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| C1 | llms.txt vs sitemap overlap | **LOG_ONLY** | 0/83 llms.txt paths also in sitemap (1073 sitemap paths); only in llms.txt: ['/llms-full.txt', '/plans.md', '/plans/network-cdn.md', '/plans/sase-zero-trust.md', '/policies/privacy.md', '/policies/terms.md', '/products/access.md', '/products/advanced-certificate-manager.md', '/products/agents.md', '/products/ai-gateway.md'] | https://www.cloudflare.com/llms.txt [200] sha256:81d53b543800 @2026-12-11T19:22:39Z; https://www.cloudflare.com/sitemap.xml [200] sha256:dbd81ded921e @2026-12-11T19:22:42Z |
| C2 | Same key, different value | **LOG_ONLY** | no name/url disagreement between JSON-LD and head metadata (title='Cloudflare: Build for the agent era') | https://www.cloudflare.com/ [200] sha256:3456cb38e30d @2026-12-11T19:22:36Z |
| C3 | Sitemap freshness metadata | **PASS** | 1073 <lastmod> entries, range 2026-12-11 .. 2026-12-11 | https://www.cloudflare.com/sitemap.xml [200] sha256:dbd81ded921e @2026-12-11T19:22:42Z |

## Boundaries

- Public declaration signals only. A statement on a page is not proof the system behaves that way.
- Not a compliance certification, not legal advice, not a security test.
- GET only, robots.txt honoured, no endpoint probing, no credentials.
