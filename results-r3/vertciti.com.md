# Agent governance audit -- https://vertciti.com

- Criteria version: `1.1.0`
- Ran: 2026-12-11T19:40:12Z to 2026-12-11T19:41:43Z (19 GET requests, robots.txt honoured)
- Scored checks: 24 -- **PASS 5 / FAIL 1 / NO_READ 18**, plus 2 log-only observations
- Coverage: 25%  ((PASS + FAIL) / scored_checks)
- Pass rate of what was readable: 83%  (PASS / (PASS + FAIL); NO_READ is excluded, never counted as failure. There is no total score.)

NO_READ means the surface could not be read. It is never counted as a failure.

## Discovery (contrast baseline -- everyone measures this)

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| D1 | robots.txt present and parseable | **PASS** | robots.txt parseable | https://vertciti.com/robots.txt [200] sha256:188f93dd209b @2026-12-11T19:40:16Z |
| D2 | AI crawlers addressed by name in robots.txt | **PASS** | AI crawlers named: ['Applebot-Extended', 'CCBot', 'ChatGPT-User', 'ClaudeBot', 'GPTBot', 'Google-Extended', 'Meta-ExternalAgent', 'OAI-SearchBot', 'PerplexityBot'] (all groups: ['*', 'Applebot', 'Applebot-Extended', 'Bingbot', 'CCBot', 'ChatGPT-User', 'Claude-SearchBot', 'Claude-User', 'ClaudeBot', 'DuckDuckBot', 'GPTBot', 'Google-Extended', 'Googlebot', 'Meta-ExternalAgent', 'OAI-SearchBot', 'Perplexity-User', 'PerplexityBot']) | https://vertciti.com/robots.txt [200] sha256:188f93dd209b @2026-12-11T19:40:16Z |
| D3 | llms.txt present | **NO_READ** | not read: incomplete_read: 12299 of 23061 bytes | https://vertciti.com/llms.txt [200] sha256:38170f7b14f5 @2026-12-11T19:40:50Z |
| D4 | Sitemap present | **NO_READ** | not read: incomplete_read: 12091 of 28609 bytes | https://vertciti.com/sitemap.xml [200] sha256:6b1cbd685291 @2026-12-11T19:41:09Z |
| D5 | JSON-LD on the homepage | **NO_READ** | not read: incomplete_read: 44932 of 54111 bytes | https://vertciti.com/ [200] sha256:397ab10fe75c @2026-12-11T19:40:31Z |
| D6 | security.txt present | **PASS** | security.txt with Contact field | https://vertciti.com/.well-known/security.txt [200] sha256:df4249879958 @2026-12-11T19:41:13Z |
| D7 | MCP endpoint declared | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| D8 | API description declared | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| D9 | Homepage readable without JavaScript | **NO_READ** | not read: incomplete_read: 44932 of 54111 bytes | https://vertciti.com/ [200] sha256:397ab10fe75c @2026-12-11T19:40:31Z |
## Identity -- who is the agent?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| I1 | Web Bot Auth / HTTP Message Signatures signal | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| I2 | OAuth / OIDC discovery document | **FAIL** | no OAuth/OIDC discovery document at either well-known path | https://vertciti.com/.well-known/oauth-authorization-server [404] sha256:16512ca1d418 @2026-12-11T19:41:38Z |
| I3 | Agent identity declaration | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
## Authorization / mandate -- by whose authority?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| A1 | Agent policy surface | **NO_READ** | not read: homepage and llms.txt both unreadable | https://vertciti.com/ [200] sha256:397ab10fe75c @2026-12-11T19:40:31Z |
| A2 | Delegation scope / mandate statement | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| A3 | Action gates statement | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| A4 | Human review statement | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
## Audit trail -- what record is left?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| U1 | Changelog / audit surface | **NO_READ** | not read: homepage and llms.txt both unreadable | https://vertciti.com/ [200] sha256:397ab10fe75c @2026-12-11T19:40:31Z |
| U2 | Receipts / record-of-action statement | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| U3 | As-of / provenance labelling | **PASS** | as-of / last-updated labelling found on security.txt | https://vertciti.com/.well-known/security.txt [200] sha256:df4249879958 @2026-12-11T19:41:13Z |
## Revocation & responsibility -- who can stop it, who answers for it?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| R1 | Contact surface | **PASS** | contact routes: ['security.txt Contact'] | https://vertciti.com/ [200] sha256:397ab10fe75c @2026-12-11T19:40:31Z |
| R2 | Dispute / appeal surface | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| R3 | Revocation statement | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| R4 | Responsibility attribution | **NO_READ** | not read: no readable surface | https://vertciti.com/ [200] sha256:397ab10fe75c @2026-12-11T19:40:31Z |
## Consistency & freshness

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| C1 | llms.txt vs sitemap overlap | **LOG_ONLY** | not comparable: llms.txt missing/unreadable, sitemap missing/unreadable | https://vertciti.com/llms.txt [200] sha256:38170f7b14f5 @2026-12-11T19:40:50Z; https://vertciti.com/sitemap.xml [200] sha256:6b1cbd685291 @2026-12-11T19:41:09Z |
| C2 | Same key, different value | **LOG_ONLY** | homepage not read: incomplete_read: 44932 of 54111 bytes | https://vertciti.com/ [200] sha256:397ab10fe75c @2026-12-11T19:40:31Z |
| C3 | Sitemap freshness metadata | **NO_READ** | not read: sitemap absent or unreadable | https://vertciti.com/sitemap.xml [200] sha256:6b1cbd685291 @2026-12-11T19:41:09Z |

## Boundaries

- Public declaration signals only. A statement on a page is not proof the system behaves that way.
- Not a compliance certification, not legal advice, not a security test.
- GET only, robots.txt honoured, no endpoint probing, no credentials.
