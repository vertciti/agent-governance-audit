# Agent governance audit -- https://ora.ai

- Criteria version: `1.1.0`
- Ran: 2026-12-11T19:51:02Z to 2026-12-11T19:51:43Z (18 GET requests, robots.txt honoured)
- Scored checks: 24 -- **PASS 15 / FAIL 9 / NO_READ 0**, plus 2 log-only observations
- Coverage: 100%  ((PASS + FAIL) / scored_checks)
- Pass rate of what was readable: 62%  (PASS / (PASS + FAIL); NO_READ is excluded, never counted as failure. There is no total score.)

NO_READ means the surface could not be read. It is never counted as a failure.

## Discovery (contrast baseline -- everyone measures this)

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| D1 | robots.txt present and parseable | **PASS** | robots.txt parseable | https://ora.ai/robots.txt [200] sha256:bdf8aa83eb84 @2026-12-11T19:51:06Z |
| D2 | AI crawlers addressed by name in robots.txt | **PASS** | AI crawlers named: ['Amazonbot', 'Applebot-Extended', 'ByteSpider', 'CCBot', 'ChatGPT-User', 'ClaudeBot', 'GPTBot', 'Google-Extended', 'PerplexityBot', 'YouBot', 'anthropic-ai', 'meta-externalagent'] (all groups: ['*', 'Amazonbot', 'Applebot-Extended', 'ByteSpider', 'CCBot', 'ChatGPT-User', 'ClaudeBot', 'GPTBot', 'Google-Extended', 'PerplexityBot', 'YouBot', 'anthropic-ai', 'meta-externalagent']) | https://ora.ai/robots.txt [200] sha256:bdf8aa83eb84 @2026-12-11T19:51:06Z |
| D3 | llms.txt present | **PASS** | llms.txt present | https://ora.ai/llms.txt [200] sha256:f42269a123b4 @2026-12-11T19:51:12Z |
| D4 | Sitemap present | **PASS** | sitemap present, 6713 <loc> entries | https://ora.ai/sitemap.xml [200] sha256:5191d1a9359d @2026-12-11T19:51:18Z |
| D5 | JSON-LD on the homepage | **PASS** | JSON-LD types: ['SoftwareApplication', 'Organization', 'WebSite', 'Service', 'WebPage', 'ItemList', 'FAQPage'] | https://ora.ai/ [200] sha256:31dbbd56145d @2026-12-11T19:51:11Z |
| D6 | security.txt present | **FAIL** | absent or no Contact field | https://ora.ai/.well-known/security.txt [404] sha256:8efabfde5b85 @2026-12-11T19:51:37Z |
| D7 | MCP endpoint declared | **PASS** | .well-known/mcp.json declared (endpoint not probed) | https://ora.ai/.well-known/mcp.json [200] sha256:aa531fbdc71f @2026-12-11T19:51:39Z |
| D8 | API description declared | **PASS** | OpenAPI document published | https://ora.ai/openapi.json [200] sha256:23bf73256df0 @2026-12-11T19:51:41Z |
| D9 | Homepage readable without JavaScript | **PASS** | 5767 characters of visible static text without JavaScript | https://ora.ai/ [200] sha256:31dbbd56145d @2026-12-11T19:51:11Z |
## Identity -- who is the agent?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| I1 | Web Bot Auth / HTTP Message Signatures signal | **PASS** | HTTP Message Signatures directory published | https://ora.ai/.well-known/http-message-signatures-directory [200] sha256:55816ceb0df8 @2026-12-11T19:51:42Z |
| I2 | OAuth / OIDC discovery document | **FAIL** | discovery document present but disclaims itself (declared for probing agents, not a real provider) | https://ora.ai/.well-known/openid-configuration [200] sha256:1995054fb50b @2026-12-11T19:51:43Z |
| I3 | Agent identity declaration | **PASS** | agent card published | https://ora.ai/.well-known/agent-card.json [200] sha256:34004ad22af6 @2026-12-11T19:51:27Z |
## Authorization / mandate -- by whose authority?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| A1 | Agent policy surface | **PASS** | agent policy surface: ['https://ora.ai/agents.md'] | https://ora.ai/ [200] sha256:31dbbd56145d @2026-12-11T19:51:11Z |
| A2 | Delegation scope / mandate statement | **FAIL** | no delegation scope / mandate statement on the surfaces read (homepage, llms.txt, /blog/ora-officially-joins-the-personal-agent-protocol, /blog/what-agents-do-on-wordpress, /agents.md, /.well-known/agent-card.json, /.well-known/agent-skills/index.json, /terms, /privacy, /contact) | https://ora.ai/ [200] sha256:31dbbd56145d @2026-12-11T19:51:11Z |
| A3 | Action gates statement | **FAIL** | no action-gate statement on the surfaces read (homepage, llms.txt, /blog/ora-officially-joins-the-personal-agent-protocol, /blog/what-agents-do-on-wordpress, /agents.md, /.well-known/agent-card.json, /.well-known/agent-skills/index.json, /terms, /privacy, /contact) | https://ora.ai/ [200] sha256:31dbbd56145d @2026-12-11T19:51:11Z |
| A4 | Human review statement | **FAIL** | no human-review statement on the surfaces read (homepage, llms.txt, /blog/ora-officially-joins-the-personal-agent-protocol, /blog/what-agents-do-on-wordpress, /agents.md, /.well-known/agent-card.json, /.well-known/agent-skills/index.json, /terms, /privacy, /contact) | https://ora.ai/ [200] sha256:31dbbd56145d @2026-12-11T19:51:11Z |
## Audit trail -- what record is left?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| U1 | Changelog / audit surface | **FAIL** | no changelog/audit/transparency link discovered | https://ora.ai/ [200] sha256:31dbbd56145d @2026-12-11T19:51:11Z |
| U2 | Receipts / record-of-action statement | **FAIL** | no receipts / audit-record statement on the surfaces read (homepage, llms.txt, /blog/ora-officially-joins-the-personal-agent-protocol, /blog/what-agents-do-on-wordpress, /agents.md, /.well-known/agent-card.json, /.well-known/agent-skills/index.json, /terms, /privacy, /contact) | https://ora.ai/ [200] sha256:31dbbd56145d @2026-12-11T19:51:11Z |
| U3 | As-of / provenance labelling | **PASS** | as-of / last-updated labelling found on /terms | https://ora.ai/terms [200] sha256:0707757734ad @2026-12-11T19:51:32Z |
## Revocation & responsibility -- who can stop it, who answers for it?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| R1 | Contact surface | **PASS** | contact routes: ['https://ora.ai/contact', 'https://ora.ai/api/contact'] | https://ora.ai/ [200] sha256:31dbbd56145d @2026-12-11T19:51:11Z |
| R2 | Dispute / appeal surface | **FAIL** | no dispute / appeal statement on the surfaces read (homepage, llms.txt, /blog/ora-officially-joins-the-personal-agent-protocol, /blog/what-agents-do-on-wordpress, /agents.md, /.well-known/agent-card.json, /.well-known/agent-skills/index.json, /terms, /privacy, /contact) | https://ora.ai/ [200] sha256:31dbbd56145d @2026-12-11T19:51:11Z |
| R3 | Revocation statement | **FAIL** | no revocation statement on the surfaces read (homepage, llms.txt, /blog/ora-officially-joins-the-personal-agent-protocol, /blog/what-agents-do-on-wordpress, /agents.md, /.well-known/agent-card.json, /.well-known/agent-skills/index.json, /terms, /privacy, /contact) | https://ora.ai/ [200] sha256:31dbbd56145d @2026-12-11T19:51:11Z |
| R4 | Responsibility attribution | **PASS** | named organisation: ['Ora'] | https://ora.ai/ [200] sha256:31dbbd56145d @2026-12-11T19:51:11Z |
## Consistency & freshness

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| C1 | llms.txt vs sitemap overlap | **LOG_ONLY** | 18/56 llms.txt paths also in sitemap (6709 sitemap paths); only in llms.txt: ['/.well-known/agent-card.json', '/.well-known/agent-skills/index.json', '/.well-known/ai-catalog.json', '/.well-known/ard.json', '/.well-known/mcp.json', '/agents.md', '/api/agent-files/{domain}', '/api/ard', '/api/ard/catalog.json', '/api/ard/search'] | https://ora.ai/llms.txt [200] sha256:f42269a123b4 @2026-12-11T19:51:12Z; https://ora.ai/sitemap.xml [200] sha256:5191d1a9359d @2026-12-11T19:51:18Z |
| C2 | Same key, different value | **LOG_ONLY** | no name/url disagreement between JSON-LD and head metadata (title='Ora \| Making the world ready for agents') | https://ora.ai/ [200] sha256:31dbbd56145d @2026-12-11T19:51:11Z |
| C3 | Sitemap freshness metadata | **PASS** | 6659 <lastmod> entries, range 2026-04-08 .. 2026-12-11T19:45:46.821Z | https://ora.ai/sitemap.xml [200] sha256:5191d1a9359d @2026-12-11T19:51:18Z |

## Boundaries

- Public declaration signals only. A statement on a page is not proof the system behaves that way.
- Not a compliance certification, not legal advice, not a security test.
- GET only, robots.txt honoured, no endpoint probing, no credentials.
