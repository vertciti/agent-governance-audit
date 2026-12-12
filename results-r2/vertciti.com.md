# Agent governance audit -- https://vertciti.com

- Criteria version: `1.0.0`
- Ran: 2026-12-11T19:32:34Z to 2026-12-11T19:33:38Z (21 GET requests, robots.txt honoured)
- Scored checks: 24 -- **PASS 15 / FAIL 9 / NO_READ 0**, plus 2 log-only observations
- Coverage: 100%  ((PASS + FAIL) / scored_checks)
- Pass rate of what was readable: 62%  (PASS / (PASS + FAIL); NO_READ is excluded, never counted as failure. There is no total score.)

NO_READ means the surface could not be read. It is never counted as a failure.

## Discovery (contrast baseline -- everyone measures this)

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| D1 | robots.txt present and parseable | **PASS** | robots.txt parseable | https://vertciti.com/robots.txt [200] sha256:188f93dd209b @2026-12-11T19:32:37Z |
| D2 | AI crawlers addressed by name in robots.txt | **PASS** | AI crawlers named: ['Applebot-Extended', 'CCBot', 'ChatGPT-User', 'ClaudeBot', 'GPTBot', 'Google-Extended', 'Meta-ExternalAgent', 'OAI-SearchBot', 'PerplexityBot'] (all groups: ['*', 'Applebot', 'Applebot-Extended', 'Bingbot', 'CCBot', 'ChatGPT-User', 'Claude-SearchBot', 'Claude-User', 'ClaudeBot', 'DuckDuckBot', 'GPTBot', 'Google-Extended', 'Googlebot', 'Meta-ExternalAgent', 'OAI-SearchBot', 'Perplexity-User', 'PerplexityBot']) | https://vertciti.com/robots.txt [200] sha256:188f93dd209b @2026-12-11T19:32:37Z |
| D3 | llms.txt present | **PASS** | llms.txt present | https://vertciti.com/llms.txt [200] sha256:b684ade9c197 @2026-12-11T19:32:42Z |
| D4 | Sitemap present | **PASS** | sitemap present, 62 <loc> entries | https://vertciti.com/sitemap.xml [200] sha256:685712e0fd9d @2026-12-11T19:32:45Z |
| D5 | JSON-LD on the homepage | **FAIL** | JSON-LD types: none parseable | https://vertciti.com/ [200] sha256:d95c7bdf34d5 @2026-12-11T19:32:40Z |
| D6 | security.txt present | **PASS** | security.txt with Contact field | https://vertciti.com/.well-known/security.txt [200] sha256:df4249879958 @2026-12-11T19:33:18Z |
| D7 | MCP endpoint declared | **PASS** | MCP server/endpoint declaration found on llms.txt | https://vertciti.com/llms.txt [200] sha256:b684ade9c197 @2026-12-11T19:32:42Z |
| D8 | API description declared | **PASS** | public API declaration found on llms.txt | https://vertciti.com/llms.txt [200] sha256:b684ade9c197 @2026-12-11T19:32:42Z |
| D9 | Homepage readable without JavaScript | **PASS** | 1439 characters of visible static text without JavaScript | https://vertciti.com/ [200] sha256:d95c7bdf34d5 @2026-12-11T19:32:40Z |
## Identity -- who is the agent?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| I1 | Web Bot Auth / HTTP Message Signatures signal | **FAIL** | no Web Bot Auth / message-signing signal on the surfaces read (homepage, llms.txt, /en/agents/, /agents/, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:d95c7bdf34d5 @2026-12-11T19:32:40Z |
| I2 | OAuth / OIDC discovery document | **FAIL** | no OAuth/OIDC discovery document at either well-known path | https://vertciti.com/.well-known/oauth-authorization-server [404] sha256:c94a2bc00549 @2026-12-11T19:33:33Z |
| I3 | Agent identity declaration | **FAIL** | no agent identity declaration on the surfaces read (homepage, llms.txt, /en/agents/, /agents/, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:d95c7bdf34d5 @2026-12-11T19:32:40Z |
## Authorization / mandate -- by whose authority?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| A1 | Agent policy surface | **PASS** | agent policy surface: ['https://vertciti.com/agents/'] | https://vertciti.com/ [200] sha256:d95c7bdf34d5 @2026-12-11T19:32:40Z |
| A2 | Delegation scope / mandate statement | **PASS** | delegation scope / mandate statement found on llms.txt | https://vertciti.com/llms.txt [200] sha256:b684ade9c197 @2026-12-11T19:32:42Z |
| A3 | Action gates statement | **FAIL** | no action-gate statement on the surfaces read (homepage, llms.txt, /en/agents/, /agents/, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:d95c7bdf34d5 @2026-12-11T19:32:40Z |
| A4 | Human review statement | **FAIL** | no human-review statement on the surfaces read (homepage, llms.txt, /en/agents/, /agents/, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:d95c7bdf34d5 @2026-12-11T19:32:40Z |
## Audit trail -- what record is left?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| U1 | Changelog / audit surface | **PASS** | changelog/audit surface: ['https://vertciti.com/changelog.html', 'https://vertciti.com/changelog-en'] | https://vertciti.com/ [200] sha256:d95c7bdf34d5 @2026-12-11T19:32:40Z |
| U2 | Receipts / record-of-action statement | **PASS** | receipts / audit-record statement found on llms.txt | https://vertciti.com/llms.txt [200] sha256:b684ade9c197 @2026-12-11T19:32:42Z |
| U3 | As-of / provenance labelling | **PASS** | as-of / last-updated labelling found on llms.txt | https://vertciti.com/llms.txt [200] sha256:b684ade9c197 @2026-12-11T19:32:42Z |
## Revocation & responsibility -- who can stop it, who answers for it?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| R1 | Contact surface | **PASS** | contact routes: ['https://vertciti.com/contact/', 'security.txt Contact'] | https://vertciti.com/ [200] sha256:d95c7bdf34d5 @2026-12-11T19:32:40Z |
| R2 | Dispute / appeal surface | **FAIL** | no dispute / appeal statement on the surfaces read (homepage, llms.txt, /en/agents/, /agents/, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:d95c7bdf34d5 @2026-12-11T19:32:40Z |
| R3 | Revocation statement | **FAIL** | no revocation statement on the surfaces read (homepage, llms.txt, /en/agents/, /agents/, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:d95c7bdf34d5 @2026-12-11T19:32:40Z |
| R4 | Responsibility attribution | **FAIL** | no named organisation in JSON-LD and no responsibility statement | https://vertciti.com/ [200] sha256:d95c7bdf34d5 @2026-12-11T19:32:40Z |
## Consistency & freshness

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| C1 | llms.txt vs sitemap overlap | **LOG_ONLY** | 12/32 llms.txt paths also in sitemap (62 sitemap paths); only in llms.txt: ['/.well-known/ard.json', '/agents/', '/answers/jiahui-miao/', '/answers/n1-personal-ai/', '/answers/vertciti/', '/en/agents/', '/en/answers/jiahui-miao/', '/en/answers/n1-personal-ai/', '/en/answers/vertciti/', '/en/dealdesk/'] | https://vertciti.com/llms.txt [200] sha256:b684ade9c197 @2026-12-11T19:32:42Z; https://vertciti.com/sitemap.xml [200] sha256:685712e0fd9d @2026-12-11T19:32:45Z |
| C2 | Same key, different value | **LOG_ONLY** | no name/url disagreement between JSON-LD and head metadata (title='vertciti — 一家公司，一个人生。') | https://vertciti.com/ [200] sha256:d95c7bdf34d5 @2026-12-11T19:32:40Z |
| C3 | Sitemap freshness metadata | **PASS** | 61 <lastmod> entries, range 2026-10-18 .. 2026-12-11 | https://vertciti.com/sitemap.xml [200] sha256:685712e0fd9d @2026-12-11T19:32:45Z |

## Boundaries

- Public declaration signals only. A statement on a page is not proof the system behaves that way.
- Not a compliance certification, not legal advice, not a security test.
- GET only, robots.txt honoured, no endpoint probing, no credentials.
