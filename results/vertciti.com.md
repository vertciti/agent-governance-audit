# Agent governance audit -- https://vertciti.com

- Criteria version: `1.0.0`
- Ran: 2026-12-11T19:20:45Z to 2026-12-11T19:21:39Z (21 GET requests, robots.txt honoured)
- Scored checks: 24 -- **PASS 9 / FAIL 15 / NO_READ 0**, plus 2 log-only observations
- Coverage: 100%  ((PASS + FAIL) / scored_checks)
- Pass rate of what was readable: 38%  (PASS / (PASS + FAIL); NO_READ is excluded, never counted as failure. There is no total score.)

NO_READ means the surface could not be read. It is never counted as a failure.

## Discovery (contrast baseline -- everyone measures this)

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| D1 | robots.txt present and parseable | **PASS** | robots.txt parseable | https://vertciti.com/robots.txt [200] sha256:ea37219a9858 @2026-12-11T19:20:50Z |
| D2 | AI crawlers addressed by name in robots.txt | **FAIL** | AI crawlers named: none (all groups: ['*']) | https://vertciti.com/robots.txt [200] sha256:ea37219a9858 @2026-12-11T19:20:50Z |
| D3 | llms.txt present | **PASS** | llms.txt present | https://vertciti.com/llms.txt [200] sha256:e362447c1782 @2026-12-11T19:20:55Z |
| D4 | Sitemap present | **PASS** | sitemap present, 199 <loc> entries | https://vertciti.com/sitemap.xml [200] sha256:7ca4680330b8 @2026-12-11T19:20:58Z |
| D5 | JSON-LD on the homepage | **FAIL** | JSON-LD types: none parseable | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
| D6 | security.txt present | **PASS** | security.txt with Contact field | https://vertciti.com/.well-known/security.txt [200] sha256:df4249879958 @2026-12-11T19:21:22Z |
| D7 | MCP endpoint declared | **FAIL** | no MCP server/endpoint declaration on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
| D8 | API description declared | **FAIL** | no public API declaration on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
| D9 | Homepage readable without JavaScript | **PASS** | 1905 characters of visible static text without JavaScript | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
## Identity -- who is the agent?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| I1 | Web Bot Auth / HTTP Message Signatures signal | **FAIL** | no Web Bot Auth / message-signing signal on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
| I2 | OAuth / OIDC discovery document | **FAIL** | no OAuth/OIDC discovery document at either well-known path | https://vertciti.com/.well-known/oauth-authorization-server [404] sha256:160eb559497e @2026-12-11T19:21:34Z |
| I3 | Agent identity declaration | **FAIL** | no agent identity declaration on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
## Authorization / mandate -- by whose authority?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| A1 | Agent policy surface | **FAIL** | no agent/AI-policy page or llms.txt section discovered | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
| A2 | Delegation scope / mandate statement | **FAIL** | no delegation scope / mandate statement on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
| A3 | Action gates statement | **FAIL** | no action-gate statement on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
| A4 | Human review statement | **FAIL** | no human-review statement on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
## Audit trail -- what record is left?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| U1 | Changelog / audit surface | **PASS** | changelog/audit surface: ['https://vertciti.com/changelog.html', 'https://vertciti.com/changelog-en'] | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
| U2 | Receipts / record-of-action statement | **FAIL** | no receipts / audit-record statement on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
| U3 | As-of / provenance labelling | **PASS** | as-of / last-updated labelling found on llms.txt | https://vertciti.com/llms.txt [200] sha256:e362447c1782 @2026-12-11T19:20:55Z |
## Revocation & responsibility -- who can stop it, who answers for it?

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| R1 | Contact surface | **PASS** | contact routes: ['https://vertciti.com/contact/', 'security.txt Contact'] | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
| R2 | Dispute / appeal surface | **FAIL** | no dispute / appeal statement on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
| R3 | Revocation statement | **FAIL** | no revocation statement on the surfaces read (homepage, llms.txt, /terms/, /privacy/, /changelog.html, /changelog-en, /contact/, /trust/) | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
| R4 | Responsibility attribution | **FAIL** | no named organisation in JSON-LD and no responsibility statement | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
## Consistency & freshness

| ID | Check | Status | Detail | Evidence |
|---|---|---|---|---|
| C1 | llms.txt vs sitemap overlap | **LOG_ONLY** | 12/16 llms.txt paths also in sitemap (198 sitemap paths); only in llms.txt: ['/.well-known/ard.json', '/llms-full.txt', '/research/proof-of-mandate/', '/sitemap.xml'] | https://vertciti.com/llms.txt [200] sha256:e362447c1782 @2026-12-11T19:20:55Z; https://vertciti.com/sitemap.xml [200] sha256:7ca4680330b8 @2026-12-11T19:20:58Z |
| C2 | Same key, different value | **LOG_ONLY** | no name/url disagreement between JSON-LD and head metadata (title='vertciti — 一家公司，一个人生。') | https://vertciti.com/ [200] sha256:e2a3505d22e1 @2026-12-11T19:20:52Z |
| C3 | Sitemap freshness metadata | **PASS** | 198 <lastmod> entries, range 2026-09-27 .. 2026-12-11 | https://vertciti.com/sitemap.xml [200] sha256:7ca4680330b8 @2026-12-11T19:20:58Z |

## Boundaries

- Public declaration signals only. A statement on a page is not proof the system behaves that way.
- Not a compliance certification, not legal advice, not a security test.
- GET only, robots.txt honoured, no endpoint probing, no credentials.
