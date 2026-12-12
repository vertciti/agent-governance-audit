# Agent governance audit -- https://www.ietf.org

- Criteria version: `1.0.0`
- Ran: 2026-12-11T19:23:24Z to 2026-12-11T19:23:50Z (15 GET requests, robots.txt honoured)
- Scored checks: 24 -- **PASS 3 / FAIL 4 / NO_READ 17**, plus 2 log-only observations
- Coverage: 29%  ((PASS + FAIL) / scored_checks)
- Pass rate of what was readable: 43%  (PASS / (PASS + FAIL); NO_READ is excluded, never counted as failure. There is no total score.)

NO_READ means the surface could not be read. It is never counted as a failure.

## Discovery (contrast baseline -- everyone measures this)

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| D1 | robots.txt present and parseable | **PASS** | robots.txt parseable | https://www.ietf.org/robots.txt [200] sha256:ab0325f3171f @2026-12-11T19:23:26Z |
| D2 | AI crawlers addressed by name in robots.txt | **FAIL** | AI crawlers named: none (all groups: ['*']) | https://www.ietf.org/robots.txt [200] sha256:ab0325f3171f @2026-12-11T19:23:26Z |
| D3 | llms.txt present | **FAIL** | absent | https://www.ietf.org/llms.txt [404] sha256:e3b0c44298fc @2026-12-11T19:23:31Z |
| D4 | Sitemap present | **PASS** | sitemap present, 425 <loc> entries | https://www.ietf.org/sitemap.xml [200] sha256:ce4aa3ac542e @2026-12-11T19:23:33Z |
| D5 | JSON-LD on the homepage | **NO_READ** | not read: IncompleteRead: IncompleteRead(0 bytes read) | https://www.ietf.org/ [IncompleteRead: IncompleteRead(0 bytes read)] sha256:e3b0c44298fc @2026-12-11T19:23:29Z |
| D6 | security.txt present | **FAIL** | absent or no Contact field | https://www.ietf.org/.well-known/security.txt [404] sha256:e3b0c44298fc @2026-12-11T19:23:36Z |
| D7 | MCP endpoint declared | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| D8 | API description declared | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| D9 | Homepage readable without JavaScript | **NO_READ** | not read: IncompleteRead: IncompleteRead(0 bytes read) | https://www.ietf.org/ [IncompleteRead: IncompleteRead(0 bytes read)] sha256:e3b0c44298fc @2026-12-11T19:23:29Z |
## Identity -- who is the agent?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| I1 | Web Bot Auth / HTTP Message Signatures signal | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| I2 | OAuth / OIDC discovery document | **FAIL** | no OAuth/OIDC discovery document at either well-known path | https://www.ietf.org/.well-known/oauth-authorization-server [404] sha256:e3b0c44298fc @2026-12-11T19:23:47Z |
| I3 | Agent identity declaration | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
## Authorization / mandate -- by whose authority?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| A1 | Agent policy surface | **NO_READ** | not read: homepage and llms.txt both unreadable | https://www.ietf.org/ [IncompleteRead: IncompleteRead(0 bytes read)] sha256:e3b0c44298fc @2026-12-11T19:23:29Z |
| A2 | Delegation scope / mandate statement | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| A3 | Action gates statement | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| A4 | Human review statement | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
## Audit trail -- what record is left?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| U1 | Changelog / audit surface | **NO_READ** | not read: homepage and llms.txt both unreadable | https://www.ietf.org/ [IncompleteRead: IncompleteRead(0 bytes read)] sha256:e3b0c44298fc @2026-12-11T19:23:29Z |
| U2 | Receipts / record-of-action statement | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| U3 | As-of / provenance labelling | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
## Revocation & responsibility -- who can stop it, who answers for it?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| R1 | Contact surface | **NO_READ** | not read: no readable surface | https://www.ietf.org/ [IncompleteRead: IncompleteRead(0 bytes read)] sha256:e3b0c44298fc @2026-12-11T19:23:29Z |
| R2 | Dispute / appeal surface | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| R3 | Revocation statement | **NO_READ** | not read: no readable corpus (homepage, llms.txt and discovered pages all unreadable) | - |
| R4 | Responsibility attribution | **NO_READ** | not read: no readable surface | https://www.ietf.org/ [IncompleteRead: IncompleteRead(0 bytes read)] sha256:e3b0c44298fc @2026-12-11T19:23:29Z |
## Consistency & freshness

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| C1 | llms.txt vs sitemap overlap | **LOG_ONLY** | not comparable: llms.txt missing/unreadable, sitemap ok | https://www.ietf.org/llms.txt [404] sha256:e3b0c44298fc @2026-12-11T19:23:31Z; https://www.ietf.org/sitemap.xml [200] sha256:ce4aa3ac542e @2026-12-11T19:23:33Z |
| C2 | Same key, different value | **LOG_ONLY** | homepage not read: IncompleteRead: IncompleteRead(0 bytes read) | https://www.ietf.org/ [IncompleteRead: IncompleteRead(0 bytes read)] sha256:e3b0c44298fc @2026-12-11T19:23:29Z |
| C3 | Sitemap freshness metadata | **PASS** | 424 <lastmod> entries, range 2016-02-01 .. 2026-12-04 | https://www.ietf.org/sitemap.xml [200] sha256:ce4aa3ac542e @2026-12-11T19:23:33Z |

## Boundaries

- Public declaration signals only. A statement on a page is not proof the system behaves that way.
- Not a compliance certification, not legal advice, not a security test.
- GET only, robots.txt honoured, no endpoint probing, no credentials.
