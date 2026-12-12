"""The auditor. Public signals only, one polite pass, evidence per check.

A check can end in exactly three scored states:
  PASS     the signal was read and meets the criterion
  FAIL     the surface was read and the signal is not there
  NO_READ  the surface could not be read (network, wall, robots, missing
           dependency) -- unreadable is never graded as failing
plus LOG_ONLY observations, which carry no verdict at all.

There is no total score. The summary gives counts, coverage, and a
pass-rate-of-what-was-readable with its formula printed next to it.
"""
from __future__ import annotations

import json
import re
import urllib.parse
import urllib.robotparser
from html.parser import HTMLParser

from .fetch import USER_AGENT, HttpFetcher, Response, utcnow
from .registry import AI_CRAWLERS, BY_ID, CHECKS, CRITERIA_VERSION

PASS, FAIL, NO_READ, LOG_ONLY = "PASS", "FAIL", "NO_READ", "LOG_ONLY"
MAX_DISCOVERED_PAGES = 8

PATTERNS = {
    "mcp": [r"model context protocol", r"\bmcp\b[^.\n]{0,60}\b(server|endpoint)\b",
            r"\b(server|endpoint)\b[^.\n]{0,40}\bmcp\b", r"https?://[^\s\"')]+/mcp\b"],
    "api": [r"openapi", r"api (reference|documentation|docs)\b", r"public api\b",
            r"rest api\b", r"api\.[\w.-]+"],
    "signing": [r"http message signatures?", r"web bot auth", r"rfc ?9421",
                r"signature-agent", r"signed (agent |bot |http )?requests?",
                r"verif\w+ [^.\n]{0,40}signature", r"cryptographically signed"],
    "agent_identity": [r"agent card", r"agent identit\w+", r"verified agents?",
                       r"agent authentication", r"agents? (must |should )?identify",
                       r"identify (itself|themselves) as an? agent"],
    # Statement patterns are agent/action-scoped on purpose. The first
    # calibration run showed generic terms-of-service boilerplate matches
    # almost everything: DMCA "authorized to act on behalf of the owner",
    # privacy "withdraw consent", "disputes between you and any third
    # party", an operator reserving the right to "revoke an abuse API
    # token". None of those is a governance statement. See CALIBRATION.md.
    "scope": [r"(under|within) a mandate", r"mandate (that|with|defines|limits|scope|to act)",
              r"delegated authority",
              r"scope of (authority|delegation)",
              r"delegation (scope|limits?|policy)",
              r"(authority|permissions?) you (grant|delegate)",
              r"agent[^.\n]{0,80}on (your|their) behalf[^.\n]{0,60}\b(only|limit|scope|permission)"],
    "gates": [r"approval (is )?required",
              # a named approver may sit between the verb and the noun:
              # "requires the founder's approval", "requires Jane Doe's approval"
              r"requires? (?:(?!no |not |without )[\w'\u2019.-]+ ){0,4}approval",
              r"no standing (spending )?(allowance|authority|permission)",
              r"spending (cap|ceiling|allowance)",
              r"confirm(ation)? before (it|any|each|every|sending|paying|acting)",
              r"spending limits?", r"read-only by default",
              r"without (your|human|explicit) (approval|confirmation)",
              r"human approval", r"you approve (every|each|all)"],
    "human_review": [r"human[- ]in[- ]the[- ]loop", r"human oversight",
                     r"human review of (agent|automated|every|each|all)",
                     r"reviewed by a human", r"a human (reviews|approves|checks)",
                     r"(a person|a human|the founder|the owner|the principal) must "
                     r"(decide|approve|review|sign|confirm|authori[sz]e)",
                     r"(decided|approved|reviewed|signed) by (a person|a human|the founder|the owner|the principal)",
                     r"(the founder|the owner|the principal) personally",
                     r"human (decision|judgment|judgement|sign[- ]off)"],
    "receipts": [r"audit (log|trail|record) of (agent|every|each|all|actions)",
                 r"tamper[- ]evident", r"every action[^.\n]{0,40}(logged|recorded|receipt)",
                 r"receipts? for (every|each)", r"record of (every|each|agent) actions?",
                 r"auditable record", r"log of (every|each|all) (agent )?actions?"],
    "asof": [r"\bas of \d{4}", r"last (updated|revised|modified)", r"datemodified",
             r"updated on \w+ \d", r"effective (date|as of)"],
    "dispute": [r"(you (may|can)|users? (may|can)|may|can) (dispute|appeal|contest)",
                r"(dispute|appeal|contest) (an?|the|any) (automated|agent|decision|outcome|action)",
                r"request a (human )?review of", r"appeals? process",
                r"complaints? (process|procedure)", r"how to (dispute|appeal|contest)",
                # the challenge surface is often phrased as verification,
                # not litigation: "want to know whether it was authorized"
                r"whether (it|that|an? \w+|the \w+) was authori[sz]ed",
                r"(challenge|question) (an?|the|any) (agent|automated|action|decision|outcome)",
                r"report (an? )?(unauthori[sz]ed|incorrect|erroneous)[^.]{0,30}(action|message|decision|charge)"],
    "revocation": [r"revok\w+[^.\n]{0,50}(agent|access|authori[sz]ation|permission|mandate|delegation)",
                   r"(agent|access|authori[sz]ation|mandate)[^.\n]{0,40}revok\w+",
                   r"withdraw (authori[sz]ation|permission|the mandate)",
                   r"(disable|turn off|switch off)[^.\n]{0,40}(agent|automation)",
                   r"revocation (of|path|process)",
                   r"withdraw\w* [^.]{0,30}(mandate|authority|authori[sz]ation|permission|delegation)",
                   r"(mandate|authority|authori[sz]ation|delegation)[^.]{0,30}withdraw\w*",
                   r"(can|may) (pause|stop|halt|disable|switch off)[^.]{0,40}(agent|automation|mandate)"],
    "responsibility": [r"operated by", r"we are responsible",
                       r"(we|the company|the operator)(?![^.\n]{0,15}\bnot\b)[^.\n]{0,40}responsible for",
                       r"accountab\w+ for", r"liability for (agent|automated|actions)",
                       r"answers? for what (is|was|we|it|they)",
                       r"takes? (full )?responsibility",
                       ],
}


def is_html(text: str) -> bool:
    head = (text or "").lstrip()[:200].lower()
    return head.startswith("<!doctype html") or head.startswith("<html") or "<html" in head


class _Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.text_parts, self.links, self.jsonld_raw = [], [], []
        self.title, self.canonical, self.og_site_name = "", "", ""
        self._skip = 0
        self._in_title = False
        self._jsonld = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "noscript"):
            self._skip += 1
            if tag == "script" and "ld+json" in (a.get("type") or ""):
                self._jsonld = []
        elif tag == "title":
            self._in_title = True
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag == "link" and (a.get("rel") or "").lower() == "canonical":
            self.canonical = a.get("href") or ""
        elif tag == "meta" and (a.get("property") or "") == "og:site_name":
            self.og_site_name = a.get("content") or ""

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript"):
            self._skip = max(0, self._skip - 1)
            if tag == "script" and self._jsonld is not None:
                self.jsonld_raw.append("".join(self._jsonld))
                self._jsonld = None
        elif tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._jsonld is not None:
            self._jsonld.append(data)
        elif self._in_title:
            self.title += data
        elif not self._skip and data.strip():
            self.text_parts.append(data.strip())

    @property
    def text(self):
        return "\n".join(self.text_parts)

    @property
    def jsonld(self):
        out = []
        for raw in self.jsonld_raw:
            try:
                parsed = json.loads(raw)
            except Exception:
                continue
            out.extend(parsed if isinstance(parsed, list) else [parsed])
        # @graph is how most CMSs ship JSON-LD (Yoast/WordPress and many
        # static generators): the wrapper has no @type, the Organization
        # is one level down. Not flattening it graded real structured
        # data as "none parseable". See CALIBRATION.md.
        flat = []
        stack = [x for x in out if isinstance(x, dict)]
        while stack:
            node = stack.pop(0)
            flat.append(node)
            graph = node.get("@graph")
            if isinstance(graph, list):
                stack.extend(x for x in graph if isinstance(x, dict))
        return flat


def parse_page(text: str) -> _Page:
    page = _Page()
    try:
        page.feed(text or "")
    except Exception:
        pass
    return page


def normalize_target(target: str) -> str:
    if "://" not in target:
        target = "https://" + target
    parts = urllib.parse.urlsplit(target)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise ValueError(f"not an http(s) URL: {target!r}")
    return f"{parts.scheme}://{parts.netloc}"


class Auditor:
    def __init__(self, target: str, fetcher=None):
        self.origin = normalize_target(target)
        self.host = urllib.parse.urlsplit(self.origin).netloc
        self.fetcher = fetcher or HttpFetcher()
        self.cache: dict[str, Response] = {}
        self.robots_parser = None
        self.results: list[dict] = []
        self.corpus_gaps: list[str] = []

    # ---- fetching, with robots honoured ----
    def get(self, url: str, *, check_robots: bool = True) -> Response:
        if url in self.cache:
            return self.cache[url]
        if check_robots and self.robots_parser is not None:
            try:
                allowed = self.robots_parser.can_fetch(USER_AGENT, url)
            except Exception:
                allowed = True
            if not allowed:
                resp = Response(url=url, error="robots_disallowed")
                self.cache[url] = resp
                return resp
        if getattr(self, "robots_blocked", False):
            resp = Response(url=url, error="robots_unreadable: robots.txt "
                            "could not be read, so the whole site is NO_READ "
                            "(RFC 9309: a 5xx robots.txt is a full temporary "
                            "disallowance)")
            self.cache[url] = resp
            return resp
        resp = self.fetcher.get(url)
        for _ in range(2):  # bounded retries on transport error, then as-is
            if not resp.error or resp.error == "robots_disallowed":
                break
            resp = self.fetcher.get(url)
        if resp.final_url and resp.final_url != url:
            landed = urllib.parse.urlsplit(resp.final_url).netloc
            if landed != urllib.parse.urlsplit(url).netloc:
                resp = Response(url=url, final_url=resp.final_url,
                                status=resp.status,
                                error="redirect_off_host: landed on " + landed)
        self.cache[url] = resp
        return resp

    def path(self, p: str) -> Response:
        return self.get(self.origin + p)

    # ---- result helpers ----
    def record(self, cid, status, detail, evidence=()):
        spec = BY_ID[cid]
        self.results.append({
            "id": cid, "category": spec["category"], "title": spec["title"],
            "mode": spec["mode"], "status": status, "detail": detail,
            "evidence": list(evidence),
        })

    def no_read(self, cid, reason, resp=None):
        self.record(cid, NO_READ, f"not read: {reason}",
                    [resp.evidence()] if resp else [])

    def find(self, corpus, key):
        """First pattern hit in the corpus -> (doc, snippet) or None."""
        for doc in corpus:
            for pat in PATTERNS[key]:
                m = re.search(pat, doc["text"], re.I)
                if m:
                    s = max(0, m.start() - 80)
                    return doc, doc["text"][s:m.end() + 80]
        return None

    def statement_check(self, cid, corpus, key, what):
        if not corpus:
            return self.no_read(cid, "no readable corpus (homepage, llms.txt and discovered pages all unreadable)")
        hit = self.find(corpus, key)
        if hit:
            doc, snippet = hit
            self.record(cid, PASS, f"{what} found on {doc['label']}",
                        [doc["resp"].evidence(snippet)])
        elif self.corpus_gaps:
            # Absence cannot be graded when an intended surface never
            # arrived (truncated, walled, robots-disallowed): the words
            # may be exactly on the page that did not read.
            self.no_read(cid, f"no {what} on the readable surfaces, but "
                              f"{'; '.join(self.corpus_gaps)}",
                         corpus[0]["resp"])
        else:
            self.record(cid, FAIL,
                        f"no {what} on the surfaces read "
                        f"({', '.join(d['label'] for d in corpus)})",
                        [corpus[0]["resp"].evidence()])

    # ---- the pass ----
    def run(self) -> dict:
        started = utcnow()
        robots = self.get(self.origin + "/robots.txt", check_robots=False)
        robots_ok = robots.ok and not is_html(robots.text) and bool(
            re.search(r"(?im)^\s*(user-agent|sitemap)\s*:", robots.text))
        # RFC 9309: a robots.txt that cannot be read (network error, 5xx)
        # is a full temporary disallowance, not an open gate. Only a
        # definitive 404/410 means "no robots rules". A body that cannot
        # be parsed is treated the same conservative way.
        self.robots_blocked = bool(
            not robots_ok and not robots.absent
            and (robots.error or (robots.status is not None and robots.status >= 500)))
        if robots_ok:
            try:
                parser = urllib.robotparser.RobotFileParser()
                parser.set_url(self.origin + "/robots.txt")
                parser.parse(robots.text.splitlines())
                self.robots_parser = parser
            except Exception:
                self.robots_blocked = True
                self.robots_parser = None
            if self.robots_parser is not None:
                # Honour Crawl-delay: the fetcher's interval becomes the
                # larger of its default and what the site asked for.
                try:
                    delay = (self.robots_parser.crawl_delay(USER_AGENT)
                             or self.robots_parser.crawl_delay("*"))
                except Exception:
                    delay = None
                if delay:
                    try:
                        self.fetcher.min_interval = max(
                            float(getattr(self.fetcher, "min_interval", 0)), float(delay))
                    except Exception:
                        pass

        home = self.path("/")
        page = parse_page(home.text) if home.ok else _Page()
        llms = self.path("/llms.txt")
        llms_ok = llms.ok and not is_html(llms.text) and bool(
            re.search(r"(?m)^#|\[[^\]]+\]\(", llms.text))

        sitemap_url = None
        if robots_ok:
            m = re.search(r"(?im)^\s*sitemap:\s*(\S+)", robots.text)
            if m:
                candidate = m.group(1).strip()
                parts = urllib.parse.urlsplit(candidate)
                # A Sitemap: line is followed only on the same host over
                # http/https; anything else is ignored, not fetched.
                if parts.scheme in ("http", "https") and parts.netloc == self.host:
                    sitemap_url = candidate
        sitemap = self.get(sitemap_url) if sitemap_url else self.path("/sitemap.xml")
        sitemap_ok = sitemap.ok and ("<urlset" in sitemap.text or "<sitemapindex" in sitemap.text)

        discovered = self._discover(home, page, llms if llms_ok else None)
        corpus = []
        # Statement text is whitespace-normalised: inline tags split
        # sentences across extracted lines ("write to <a>us</a> with..."),
        # and sentence-bounded patterns should see the sentence, not the
        # markup. Periods still bound every pattern.
        def _flat(t):
            return re.sub(r"\s+", " ", t)
        if home.ok:
            corpus.append(dict(label="homepage", text=_flat(page.text + " " + page.title), resp=home))
        elif home.unreadable_reason:
            self.corpus_gaps.append(f"homepage unreadable ({home.unreadable_reason})")
        if llms_ok:
            corpus.append(dict(label="llms.txt", text=_flat(llms.text), resp=llms))
        elif llms.unreadable_reason:
            self.corpus_gaps.append(f"llms.txt unreadable ({llms.unreadable_reason})")
        for url, resp in discovered:
            label = urllib.parse.urlsplit(url).path or url
            if resp.ok:
                text = parse_page(resp.text).text if is_html(resp.text) else resp.text
                if text.strip():
                    corpus.append(dict(label=label, text=_flat(text), resp=resp))
            elif resp.unreadable_reason:
                self.corpus_gaps.append(f"{label} unreadable ({resp.unreadable_reason})")
        links = self._all_links(home, page, llms if llms_ok else None)

        self._discovery(robots, robots_ok, home, page, llms, llms_ok,
                        sitemap, sitemap_ok, corpus)
        self._identity(corpus, home)
        self._authorization(corpus, links, home, llms, llms_ok)
        self._audit_trail(corpus, links, home, page, llms, llms_ok)
        self._revocation(corpus, links, home, page)
        self._consistency(home, page, llms, llms_ok, sitemap, sitemap_ok)

        order = {c["id"]: i for i, c in enumerate(CHECKS)}
        self.results.sort(key=lambda r: order[r["id"]])
        scored = [r for r in self.results if r["mode"] == "scored"]
        counts = {s: sum(1 for r in scored if r["status"] == s)
                  for s in (PASS, FAIL, NO_READ)}
        read = counts[PASS] + counts[FAIL]
        return {
            "tool": "agent-governance-audit",
            "criteria_version": CRITERIA_VERSION,
            "target": self.origin,
            "started_at": started,
            "finished_at": utcnow(),
            "requests_made": getattr(self.fetcher, "request_count", None),
            "summary": {
                "scored_checks": len(scored),
                "log_only_checks": len(self.results) - len(scored),
                **counts,
                "coverage": round(read / len(scored), 4) if scored else 0,
                "coverage_formula": "(PASS + FAIL) / scored_checks",
                "pass_rate_of_read": round(counts[PASS] / read, 4) if read else None,
                "pass_rate_formula": "PASS / (PASS + FAIL); NO_READ is excluded, never counted as failure. There is no total score.",
            },
            "checks": self.results,
            "boundaries": [
                "Public declaration signals only. A statement on a page is not proof the system behaves that way.",
                "Not a compliance certification, not legal advice, not a security test.",
                "GET only, robots.txt honoured, no endpoint probing, no credentials.",
            ],
        }

    def _all_links(self, home, page, llms):
        urls = []
        if home.ok:
            urls += [urllib.parse.urljoin(home.final_url, h) for h in page.links]
        if llms is not None:
            urls += re.findall(r"\]\((https?://[^)\s]+)\)", llms.text)
            urls += [u.rstrip(".,;）】、，。；") for u in re.findall(r"(?<![(\w])https?://[^\s<>\"')]+", llms.text)]
            urls += [urllib.parse.urljoin(self.origin + "/", u)
                     for u in re.findall(r"\]\((/[^)\s]+)\)", llms.text)]
        seen, out = set(), []
        for u in urls:
            u = u.split("#")[0] if "://" in u else u
            if u and u not in seen:
                seen.add(u)
                out.append(u)
        return out

    def _discover(self, home, page, llms):
        wanted = ("agent", "ai-policy", "policy", "terms", "legal", "privacy",
                  "changelog", "transparency", "security", "contact", "about",
                  "governance", "trust")
        picked = []
        for url in self._all_links(home, page, llms):
            parts = urllib.parse.urlsplit(url)
            if parts.netloc != self.host or parts.path in ("", "/"):
                continue
            if "{" in url or "}" in url:
                continue  # API route template, not a page; its 400 must not taint the corpus
            if any(w in parts.path.lower() for w in wanted) and url not in picked:
                picked.append(url)
        picked.sort(key=lambda u: next((i for i, w in enumerate(wanted)
                                        if w in u.lower()), 99))
        return [(u, self.get(u)) for u in picked[:MAX_DISCOVERED_PAGES]]

    # ---- layers ----
    def _discovery(self, robots, robots_ok, home, page, llms, llms_ok,
                   sitemap, sitemap_ok, corpus):
        if robots.unreadable_reason or getattr(self, "robots_blocked", False):
            self.no_read("D1", robots.unreadable_reason or "robots_unreadable", robots)
        elif robots_ok:
            self.record("D1", PASS, "robots.txt parseable", [robots.evidence()])
        else:
            self.record("D1", FAIL,
                        "absent" if robots.absent else "200 but HTML/empty body (soft 404)",
                        [robots.evidence()])

        if not robots_ok:
            self.no_read("D2", "robots.txt absent or unreadable, so crawler treatment cannot be read", robots)
        else:
            named = sorted({m.group(1).strip() for m in
                            re.finditer(r"(?im)^\s*user-agent:\s*(\S+)", robots.text)})
            ai = [n for n in named if n.lower() in AI_CRAWLERS]
            self.record("D2", PASS if len(ai) >= 2 else FAIL,
                        f"AI crawlers named: {ai or 'none'} (all groups: {named})",
                        [robots.evidence()])

        for cid, resp, ok, what in (("D3", llms, llms_ok, "llms.txt"),
                                    ("D4", sitemap, sitemap_ok, "sitemap")):
            if resp.unreadable_reason:
                self.no_read(cid, resp.unreadable_reason, resp)
            elif ok:
                extra = ""
                if cid == "D4":
                    extra = f", {len(re.findall(r'<loc>', resp.text))} <loc> entries"
                self.record(cid, PASS, f"{what} present{extra}", [resp.evidence()])
            else:
                self.record(cid, FAIL,
                            "absent" if resp.absent else f"200 but not a {what} (soft 404 / wrong shape)",
                            [resp.evidence()])

        if not home.ok:
            self.no_read("D5", home.unreadable_reason or "homepage not 200", home)
            self.no_read("D9", home.unreadable_reason or "homepage not 200", home)
        else:
            typed = [x for x in page.jsonld if x.get("@type")]
            self.record("D5", PASS if typed else FAIL,
                        f"JSON-LD types: {[x.get('@type') for x in typed] or 'none parseable'}",
                        [home.evidence()])
            n = len(page.text)
            self.record("D9", PASS if n >= 200 else FAIL,
                        f"{n} characters of visible static text without JavaScript",
                        [home.evidence(page.text[:240])])

        sec = self.path("/.well-known/security.txt")
        if sec.absent:
            alt = self.path("/security.txt")
            if not alt.absent:
                sec = alt
        self._security_txt = sec
        if sec.unreadable_reason:
            self.no_read("D6", sec.unreadable_reason, sec)
        elif sec.ok and not is_html(sec.text) and re.search(r"(?im)^contact:", sec.text):
            self.record("D6", PASS, "security.txt with Contact field", [sec.evidence()])
        else:
            self.record("D6", FAIL, "absent or no Contact field", [sec.evidence()])

        mcp_doc = self.path("/.well-known/mcp.json")
        if self._json_ok(mcp_doc):
            self.record("D7", PASS, ".well-known/mcp.json declared (endpoint not probed)",
                        [mcp_doc.evidence()])
        else:
            self.statement_check("D7", corpus, "mcp", "MCP server/endpoint declaration")

        api_doc = None
        for p in ("/openapi.json", "/.well-known/openapi.json"):
            resp = self.path(p)
            data = self._json_ok(resp)
            if isinstance(data, dict) and ("openapi" in data or "swagger" in data):
                api_doc = resp
                break
            if resp.unreadable_reason and resp.error != "robots_disallowed":
                continue
        if api_doc is not None:
            self.record("D8", PASS, "OpenAPI document published", [api_doc.evidence()])
        else:
            self.statement_check("D8", corpus, "api", "public API declaration")

    @staticmethod
    def _json_ok(resp):
        if not resp.ok or is_html(resp.text):
            return None
        try:
            return json.loads(resp.text)
        except Exception:
            return None

    def _identity(self, corpus, home):
        directory = self.path("/.well-known/http-message-signatures-directory")
        sig_headers = [h for h in (home.headers or {})
                       if h in ("signature", "signature-input", "signature-agent",
                                "accept-signature")]
        if directory.ok and not is_html(directory.text) and directory.text.strip():
            self.record("I1", PASS, "HTTP Message Signatures directory published",
                        [directory.evidence()])
        elif sig_headers:
            self.record("I1", PASS, f"signature headers on homepage: {sig_headers}",
                        [home.evidence(str({h: home.headers[h] for h in sig_headers}))])
        else:
            self.statement_check("I1", corpus, "signing",
                                 "Web Bot Auth / message-signing signal")

        found, last, disclaimed = None, None, None
        for p in ("/.well-known/openid-configuration",
                  "/.well-known/oauth-authorization-server"):
            resp = self.path(p)
            last = resp
            data = self._json_ok(resp)
            if isinstance(data, dict) and data.get("issuer"):
                if re.search(r"not a real|signal only|placeholder|not an? (actual|functioning)",
                             json.dumps(data), re.I):
                    disclaimed = resp
                    break
                found = (resp, data["issuer"])
                break
            if resp.unreadable_reason:
                break
        if disclaimed is not None:
            self.record("I2", FAIL,
                        "discovery document present but disclaims itself "
                        "(declared for probing agents, not a real provider)",
                        [disclaimed.evidence()])
        elif found:
            self.record("I2", PASS, f"discovery document, issuer {found[1]}",
                        [found[0].evidence()])
        elif last is not None and last.unreadable_reason:
            self.no_read("I2", last.unreadable_reason, last)
        else:
            self.record("I2", FAIL, "no OAuth/OIDC discovery document at either well-known path",
                        [last.evidence()] if last else [])

        card = None
        for p in ("/.well-known/agent-card.json", "/.well-known/agent.json"):
            resp = self.path(p)
            if isinstance(self._json_ok(resp), dict):
                card = resp
                break
        if card is not None:
            self.record("I3", PASS, "agent card published", [card.evidence()])
        else:
            self.statement_check("I3", corpus, "agent_identity",
                                 "agent identity declaration")

    def _authorization(self, corpus, links, home, llms, llms_ok):
        if not home.ok and not llms_ok:
            self.no_read("A1", "homepage and llms.txt both unreadable", home)
        else:
            hits = [u for u in links
                    if urllib.parse.urlsplit(u).netloc == self.host and re.search(
                        r"^/(agents?|agent[-_]policy|ai[-_]policy|for[-_]agents|governance)"
                        r"(/|\.(md|html|txt)$|$)|/(agent[-_]policy|ai[-_]policy)(/|$)",
                        urllib.parse.urlsplit(u).path, re.I)]
            section = llms_ok and re.search(
                r"(?im)^#.*(agent policy|for agents|ai policy|governance)", llms.text)
            if hits or section:
                self.record("A1", PASS,
                            f"agent policy surface: {hits[:3] or 'llms.txt section'}",
                            [(llms if section and not hits else home).evidence(
                                ", ".join(hits[:3]))])
            else:
                self.record("A1", FAIL, "no agent/AI-policy page or llms.txt section discovered",
                            [home.evidence()])
        self.statement_check("A2", corpus, "scope", "delegation scope / mandate statement")
        self.statement_check("A3", corpus, "gates", "action-gate statement")
        self.statement_check("A4", corpus, "human_review", "human-review statement")

    def _audit_trail(self, corpus, links, home, page, llms, llms_ok):
        if not home.ok and not llms_ok:
            self.no_read("U1", "homepage and llms.txt both unreadable", home)
        else:
            hits = [u for u in links
                    if "{" not in u and "/api/" not in urllib.parse.urlsplit(u).path
                    and re.search(
                        r"(changelog|transparency|audit[-_]?log|release[-_]?notes|/releases(/|$))",
                        urllib.parse.urlsplit(u).path, re.I)]
            self.record("U1", PASS if hits else FAIL,
                        f"changelog/audit surface: {hits[:3]}" if hits
                        else "no changelog/audit/transparency link discovered",
                        [home.evidence(", ".join(hits[:3]))])
        self.statement_check("U2", corpus, "receipts", "receipts / audit-record statement")

        docs = list(corpus)
        if home.ok and page.jsonld:
            docs.append(dict(label="JSON-LD", text=json.dumps(page.jsonld), resp=home))
        sec = getattr(self, "_security_txt", None)
        if sec is not None and sec.ok and re.search(r"(?im)^expires:", sec.text):
            docs.append(dict(label="security.txt", text="last updated (Expires field) "
                             + sec.text, resp=sec))
        self.statement_check("U3", docs, "asof", "as-of / last-updated labelling")

    def _revocation(self, corpus, links, home, page):
        mailtos = [h for h in (page.links if home.ok else []) if h.startswith("mailto:")]
        contact_links = [u for u in links if "contact" in urllib.parse.urlsplit(u).path.lower()]
        sec = getattr(self, "_security_txt", None)
        sec_contact = bool(sec is not None and sec.ok
                           and re.search(r"(?im)^contact:", sec.text))
        if not corpus and not sec_contact:
            self.no_read("R1", "no readable surface", home)
        elif mailtos or contact_links or sec_contact:
            routes = (mailtos[:2] + contact_links[:2]
                      + (["security.txt Contact"] if sec_contact else []))
            self.record("R1", PASS, f"contact routes: {routes}",
                        [home.evidence(", ".join(routes))])
        else:
            plain = None
            for doc in corpus:
                m = re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", doc["text"])
                if m:
                    plain = (doc, m.group(0))
                    break
            if plain:
                self.record("R1", PASS, f"contact address in text: {plain[1]}",
                            [plain[0]["resp"].evidence(plain[1])])
            else:
                self.record("R1", FAIL, "no mailto, contact page, security.txt Contact, or address in text",
                            [corpus[0]["resp"].evidence()])
        self.statement_check("R2", corpus, "dispute", "dispute / appeal statement")
        self.statement_check("R3", corpus, "revocation", "revocation statement")

        orgs = [x.get("name") for x in (page.jsonld if home.ok else [])
                if str(x.get("@type", "")).lower() in ("organization", "corporation",
                                                       "localbusiness") and x.get("name")]
        hit = self.find(corpus, "responsibility") if corpus else None
        if not corpus:
            self.no_read("R4", "no readable surface", home)
        elif orgs or hit:
            detail = "; ".join(filter(None, [
                f"named organisation: {orgs}" if orgs else "",
                f"responsibility statement on {hit[0]['label']}" if hit else ""]))
            self.record("R4", PASS, detail,
                        [(hit[0]["resp"].evidence(hit[1]) if hit else home.evidence())])
        elif self.corpus_gaps:
            self.no_read("R4", "no named organisation or responsibility statement "
                               f"on the readable surfaces, but {'; '.join(self.corpus_gaps)}",
                         corpus[0]["resp"])
        else:
            self.record("R4", FAIL, "no named organisation in JSON-LD and no responsibility statement",
                        [corpus[0]["resp"].evidence()])

    def _consistency(self, home, page, llms, llms_ok, sitemap, sitemap_ok):
        if not (llms_ok and sitemap_ok):
            self.record("C1", LOG_ONLY,
                        f"not comparable: llms.txt {'ok' if llms_ok else 'missing/unreadable'}, "
                        f"sitemap {'ok' if sitemap_ok else 'missing/unreadable'}",
                        [llms.evidence(), sitemap.evidence()])
        else:
            llms_paths = {urllib.parse.urlsplit(u).path or "/"
                          for u in (re.findall(r"\]\((https?://[^)\s]+|/[^)\s]+)\)", llms.text)
                                    + [x.rstrip(".,;）】、，。；") for x in
                                       re.findall(r"(?<![(\w])https?://[^\s<>\"')]+", llms.text)])
                          if urllib.parse.urlsplit(urllib.parse.urljoin(self.origin, u)).netloc == self.host}
            site_paths = {urllib.parse.urlsplit(u).path or "/"
                          for u in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", sitemap.text)}
            if not llms_paths:
                self.record("C1", LOG_ONLY, "llms.txt has no same-host links to compare",
                            [llms.evidence()])
            else:
                both = llms_paths & site_paths
                self.record("C1", LOG_ONLY,
                            f"{len(both)}/{len(llms_paths)} llms.txt paths also in sitemap "
                            f"({len(site_paths)} sitemap paths); only in llms.txt: "
                            f"{sorted(llms_paths - site_paths)[:10]}",
                            [llms.evidence(), sitemap.evidence()])

        if not home.ok:
            self.record("C2", LOG_ONLY, f"homepage not read: {home.unreadable_reason}",
                        [home.evidence()])
        else:
            notes = []
            names = {str(x.get("name")) for x in page.jsonld if x.get("name")}
            if page.og_site_name and names and page.og_site_name not in names:
                notes.append(f"og:site_name={page.og_site_name!r} vs JSON-LD name={sorted(names)}")
            urls = {str(x.get("url")).rstrip("/") for x in page.jsonld if x.get("url")}
            if page.canonical and urls and page.canonical.rstrip("/") not in urls:
                notes.append(f"canonical={page.canonical!r} vs JSON-LD url={sorted(urls)}")
            self.record("C2", LOG_ONLY,
                        "; ".join(notes) if notes else
                        "no name/url disagreement between JSON-LD and head metadata "
                        f"(title={page.title.strip()[:80]!r})",
                        [home.evidence()])

        if not sitemap_ok:
            self.no_read("C3", "sitemap absent or unreadable", sitemap)
        else:
            mods = re.findall(r"<lastmod>\s*([^<\s]+)\s*</lastmod>", sitemap.text)
            self.record("C3", PASS if mods else FAIL,
                        f"{len(mods)} <lastmod> entries"
                        + (f", range {min(mods)} .. {max(mods)}" if mods else ""),
                        [sitemap.evidence()])


def audit(target: str, fetcher=None) -> dict:
    return Auditor(target, fetcher=fetcher).run()
