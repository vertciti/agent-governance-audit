"""Offline tests. No network: every site below is a fixture dict."""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent_governance_audit.audit import audit, normalize_target
from agent_governance_audit.fetch import FixtureFetcher, Response
from agent_governance_audit.mcp_server import TOOLS, call_tool, handle
from agent_governance_audit.registry import CHECKS
from agent_governance_audit.report import to_markdown

O = "https://example.com"

HOME = """<!DOCTYPE html><html><head><title>Example</title>
<link rel="canonical" href="https://example.com/">
<meta property="og:site_name" content="Example">
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"Organization","name":"Example",
 "url":"https://example.com","dateModified":"2026-12-01"}
</script></head><body>
<h1>Example</h1>
<p>We publish a public API and an MCP server for agents. Last updated 2026-12-01.
Agents must identify themselves; we verify HTTP Message Signatures on signed
requests. This paragraph exists so the static-text check has something real to
read without executing any JavaScript at all, which is rather the point.</p>
<a href="/agent-policy">Agent policy</a> <a href="/changelog">Changelog</a>
<a href="/contact">Contact</a> <a href="mailto:hello@example.com">mail</a>
</body></html>"""

POLICY = """<html><body><h1>Agent policy</h1>
<p>An agent acts under a mandate with a defined scope of authority. Spending
requires human approval, and nothing is sent without your confirmation before
it happens. A human reviews every consequential action (human-in-the-loop).
Every action is recorded in a tamper-evident audit log, with receipts for each
step. You can revoke agent access at any time, and you may dispute or appeal
any automated outcome. Example Inc is responsible for the service and liable
as set out here. Operated by Example Inc.</p></body></html>"""

GOOD = {
    O + "/robots.txt": ("User-agent: GPTBot\nAllow: /\n\nUser-agent: ClaudeBot\n"
                        "Allow: /\n\nUser-agent: *\nAllow: /\n"
                        "Sitemap: https://example.com/sitemap.xml\n"),
    O + "/": HOME,
    O + "/llms.txt": ("# Example\n\n> Agents welcome.\n\n## Agent policy\n"
                      "- [Agent policy](https://example.com/agent-policy)\n"
                      "- [Changelog](https://example.com/changelog)\n"),
    O + "/sitemap.xml": ("<?xml version='1.0'?><urlset>"
                         "<url><loc>https://example.com/</loc><lastmod>2026-12-01</lastmod></url>"
                         "<url><loc>https://example.com/agent-policy</loc><lastmod>2026-12-02</lastmod></url>"
                         "</urlset>"),
    O + "/.well-known/security.txt": "Contact: mailto:security@example.com\nExpires: 2027-01-01T00:00:00Z\n",
    O + "/.well-known/openid-configuration": json.dumps({"issuer": O}),
    O + "/.well-known/agent-card.json": json.dumps({"name": "example-agent"}),
    O + "/openapi.json": json.dumps({"openapi": "3.1.0", "paths": {}}),
    O + "/agent-policy": POLICY,
    O + "/changelog": "<html><body><h1>Changelog</h1><p>2026-12-01 first.</p></body></html>",
    O + "/contact": "<html><body><p>hello@example.com</p></body></html>",
}


def by_id(report):
    return {c["id"]: c for c in report["checks"]}


class GoodSite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fetcher = FixtureFetcher(dict(GOOD))
        cls.report = audit(O, fetcher=cls.fetcher)
        cls.c = by_id(cls.report)

    def test_every_registered_check_reported_once(self):
        self.assertEqual([c["id"] for c in self.report["checks"]],
                         [c["id"] for c in CHECKS])

    def test_governance_layer_passes(self):
        for cid in ("I1", "I2", "I3", "A1", "A2", "A3", "A4",
                    "U1", "U2", "U3", "R1", "R2", "R3", "R4"):
            self.assertEqual(self.c[cid]["status"], "PASS", (cid, self.c[cid]["detail"]))

    def test_discovery_baseline_passes(self):
        for cid in ("D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8", "D9", "C3"):
            self.assertEqual(self.c[cid]["status"], "PASS", (cid, self.c[cid]["detail"]))

    def test_log_only_carries_no_verdict(self):
        self.assertEqual(self.c["C1"]["status"], "LOG_ONLY")
        self.assertEqual(self.c["C2"]["status"], "LOG_ONLY")
        self.assertIn("1/2", self.c["C1"]["detail"])  # changelog not in sitemap

    def test_evidence_pointers(self):
        for check in self.report["checks"]:
            self.assertTrue(check["evidence"], check["id"])
            ev = check["evidence"][0]
            self.assertTrue(ev["url"].startswith(O))
            self.assertEqual(len(ev["body_sha256"]), 64)
            self.assertTrue(ev["fetched_at"].endswith("Z"))

    def test_no_total_score_and_formulas_published(self):
        s = self.report["summary"]
        self.assertNotIn("score", {k for k in s if "formula" not in k})
        self.assertIn("no total score", s["pass_rate_formula"])
        self.assertEqual(s["coverage"], 1.0)
        self.assertEqual(self.report["criteria_version"], "1.1.0")

    def test_mcp_endpoint_never_probed(self):
        self.assertFalse([u for u in self.fetcher.requested
                          if u.rstrip("/").endswith("/mcp")])

    def test_markdown_renders(self):
        md = to_markdown(self.report)
        self.assertIn("NO_READ means", md)
        self.assertIn("by whose authority", md)


class BareSite(unittest.TestCase):
    def test_readable_but_silent_is_fail_not_no_read(self):
        pages = {O + "/": "<html><body><p>" + "We sell widgets. " * 30 + "</p></body></html>"}
        report = audit(O, fetcher=FixtureFetcher(pages))
        c = by_id(report)
        self.assertEqual(c["D1"]["status"], "FAIL")       # 404 was read
        self.assertEqual(c["D2"]["status"], "NO_READ")    # dependency absent
        self.assertEqual(c["A2"]["status"], "FAIL")
        self.assertEqual(c["I2"]["status"], "FAIL")
        self.assertEqual(c["C3"]["status"], "NO_READ")
        self.assertLess(report["summary"]["coverage"], 1.0)


class WalledSite(unittest.TestCase):
    def test_403_is_no_read_everywhere_it_matters(self):
        class Wall(FixtureFetcher):
            def get(self, url):
                self.request_count += 1
                return Response(url=url, status=403, text="blocked")
        report = audit(O, fetcher=Wall({}))
        s = report["summary"]
        self.assertEqual(s["FAIL"], 0)          # a wall is not a failing grade
        self.assertEqual(s["NO_READ"], s["scored_checks"])
        self.assertIsNone(s["pass_rate_of_read"])

    def test_network_error_named(self):
        class Down(FixtureFetcher):
            def get(self, url):
                self.request_count += 1
                return Response(url=url, error="network_error: refused")
        c = by_id(audit(O, fetcher=Down({})))
        self.assertIn("network_error", c["D1"]["detail"])


class RobotsAndSoft404(unittest.TestCase):
    def test_robots_disallow_is_no_read_and_never_fetched(self):
        pages = dict(GOOD)
        pages[O + "/robots.txt"] = "User-agent: *\nDisallow: /llms.txt\nDisallow: /agent-policy\n"
        fetcher = FixtureFetcher(pages)
        c = by_id(audit(O, fetcher=fetcher))
        self.assertEqual(c["D3"]["status"], "NO_READ")
        self.assertIn("robots_disallowed", c["D3"]["detail"])
        self.assertNotIn(O + "/llms.txt", fetcher.requested)
        self.assertNotIn(O + "/agent-policy", fetcher.requested)

    def test_spa_shell_is_not_llms_txt(self):
        shell = "<!DOCTYPE html><html><body><div id=app></div></body></html>"
        pages = {O + "/": shell, O + "/llms.txt": shell, O + "/robots.txt": shell,
                 O + "/sitemap.xml": shell,
                 O + "/.well-known/openid-configuration": shell}
        c = by_id(audit(O, fetcher=FixtureFetcher(pages)))
        self.assertEqual(c["D3"]["status"], "FAIL")
        self.assertIn("soft 404", c["D3"]["detail"])
        self.assertEqual(c["D1"]["status"], "FAIL")
        self.assertEqual(c["D9"]["status"], "FAIL")   # JS shell, no static text
        self.assertEqual(c["I2"]["status"], "FAIL")


class McpWrapper(unittest.TestCase):
    def test_only_read_only_tools_exist(self):
        self.assertEqual([t["name"] for t in TOOLS], ["audit_url", "list_checks"])

    def test_initialize_list_call(self):
        self.assertEqual(handle({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                                 "params": {}})["result"]["serverInfo"]["name"],
                         "agent-governance-audit")
        tools = handle({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        self.assertEqual(len(tools["result"]["tools"]), 2)
        called = handle({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                         "params": {"name": "audit_url", "arguments": {"url": O}}},
                        fetcher=FixtureFetcher(dict(GOOD)))
        payload = json.loads(called["result"]["content"][0]["text"])
        self.assertEqual(payload["target"], O)

    def test_unknown_tool_and_notification(self):
        self.assertIsNone(handle({"jsonrpc": "2.0", "method": "notifications/initialized"}))
        with self.assertRaises(ValueError):
            call_tool("post_something", {})


class Target(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(normalize_target("example.com/path?x=1"), O)
        with self.assertRaises(ValueError):
            normalize_target("ftp://example.com")


if __name__ == "__main__":
    unittest.main(verbosity=2)


class CalibrationRegressions(unittest.TestCase):
    """False positives from the first real run (2026-12-11), pinned forever.
    Phrases below are the shape of generic terms boilerplate that matched."""

    def test_terms_boilerplate_is_not_governance(self):
        terms = ("<html><body><p>The signature of a person authorized to act on "
                 "behalf of the owner of the copyright. Including using human "
                 "review as appropriate before sharing results. We collect "
                 "statistical data, device generated reports and audit logs. "
                 "We are not a party to any dispute between you and any third "
                 "party. You may withdraw consent at any time. We may suspend "
                 "or revoke an abuse API token in our reasonable discretion, "
                 "Proof of Mandate (whitepaper v0.9). We are not a party to any "
                 "transaction or dispute arising from an Agent Action. The "
                 "Administrator is solely responsible for the access granted. "
                 "We are not responsible for the internal management. Ten "
                 "protocols graded against five elements of a verifiable mandate. "
                 "If you are entering into these Terms on behalf of a company or "
                 "another legal entity, you represent that you have authority. "
                 "at any time without notice or liability.</p></body></html>")
        pages = {
            O + "/": ("<html><body><p>" + "Agents agents agents. " * 20 + "</p>"
                      "<a href='/terms'>Terms</a>"
                      "<a href='/blog/what-agents-do'>blog</a></body></html>"),
            O + "/terms": terms,
            O + "/.well-known/openid-configuration": json.dumps(
                {"_comment": "Agent discovery signal only - not a real OIDC provider.",
                 "issuer": O}),
        }
        c = by_id(audit(O, fetcher=FixtureFetcher(pages)))
        for cid in ("A1", "A2", "A4", "U2", "R2", "R3", "R4", "I2"):
            self.assertEqual(c[cid]["status"], "FAIL", (cid, c[cid]["detail"]))
        self.assertIn("disclaims itself", c["I2"]["detail"])

    def test_transport_error_retried_once(self):
        class Flaky(FixtureFetcher):
            def __init__(self, pages):
                super().__init__(pages)
                self.seen = set()

            def get(self, url):
                if url not in self.seen:
                    self.seen.add(url)
                    self.request_count += 1
                    return Response(url=url, error="IncompleteRead: 6241 bytes read")
                return super().get(url)
        c = by_id(audit(O, fetcher=Flaky(dict(GOOD))))
        self.assertEqual(c["D1"]["status"], "PASS")


class FalseNegativeRegressions(unittest.TestCase):
    """2026-12-11 second calibration: a real governance page read FAIL five
    ways. Root causes pinned here with synthetic pages (see CALIBRATION.md):
    truncated bodies graded as whole pages, @graph JSON-LD not flattened,
    and pattern families too narrow for plain governance English."""

    NAV = "".join(f"<li><a href='/s{i}'>Section {i} overview</a></li>"
                  for i in range(120))
    PAGE = ("<html><body><nav><ul>" + NAV + "</ul></nav><main>"
            "<h1>Agent governance</h1>"
            "<p>Example Ltd is operated with software agents working under "
            "mandates from its founder. This page states what those agents "
            "may do, where a person must decide, how authority is withdrawn, "
            "and who answers for the result.</p>"
            "<h2>Action gates</h2><p>Every payment, of any amount, requires "
            "Jane Doe's approval at the moment of the action. There is no "
            "standing spending allowance. Sworn statements are made by the "
            "founder personally.</p>"
            "<h2>Revocation</h2><p>The founder can pause a task, narrow a "
            "mandate, or withdraw it altogether at any time; the access that "
            "supported the mandate is revoked or rotated. If you saw an "
            "action in our name and want to know whether it was authorized, "
            "write to <a href='mailto:hello@example.com'>hello@example.com</a> "
            "with a link and we will check it against our records.</p>"
            "<h2>Responsibility</h2><p>Example Ltd and Jane Doe answer for "
            "what is published and sent in their names.</p>"
            "</main></body></html>")
    GRAPH_HOME = ("<!DOCTYPE html><html><head><title>Example</title>"
                  "<script type='application/ld+json'>"
                  + json.dumps({"@context": "https://schema.org", "@graph": [
                      {"@type": "BreadcrumbList", "itemListElement": []},
                      {"@type": "Organization", "name": "Example Ltd",
                       "url": O + "/"},
                      {"@type": "WebSite", "name": "Example"}]})
                  + "</script></head><body><p>" + "Static words here. " * 20
                  + "</p><a href='/agents/'>Agent governance</a></body></html>")

    def test_governance_page_under_navigation_noise(self):
        pages = {O + "/": self.GRAPH_HOME, O + "/agents/": self.PAGE}
        c = by_id(audit(O, fetcher=FixtureFetcher(pages)))
        for cid in ("D5", "A1", "A3", "A4", "R2", "R3", "R4"):
            self.assertEqual(c[cid]["status"], "PASS", (cid, c[cid]["detail"]))
        self.assertIn("Organization", c["D5"]["detail"])
        self.assertIn("Example Ltd", c["R4"]["detail"])

    def test_truncated_policy_page_is_no_read_not_fail(self):
        class Truncating(FixtureFetcher):
            def get(self, url):
                if url.endswith("/agents/"):
                    self.request_count += 1
                    return Response(url=url, status=200,
                                    text="<html><body><nav>navigation only",
                                    error="incomplete_read: 12350 of 44488 bytes")
                return super().get(url)
        pages = {O + "/": self.GRAPH_HOME, O + "/agents/": self.PAGE}
        c = by_id(audit(O, fetcher=Truncating(pages)))
        for cid in ("A3", "A4", "R2", "R3"):
            self.assertEqual(c[cid]["status"], "NO_READ", (cid, c[cid]["detail"]))
            self.assertIn("incomplete_read", c[cid]["detail"])
        self.assertEqual(c["R4"]["status"], "PASS")  # @graph org still read

    def test_short_read_against_content_length_is_transport_error(self):
        # Drive the real HttpFetcher with a stub opener whose body drops
        # mid-transfer: declared 44,488 bytes, delivered 12,350.
        from email.message import Message
        from agent_governance_audit.fetch import HttpFetcher

        class Dropped:
            status = 200
            headers = Message()
            headers["Content-Length"] = "44488"
            headers["Content-Type"] = "text/html; charset=utf-8"

            def read(self, amt=None):
                return b"<html><body>navigation" + b"x" * 12300

            def geturl(self):
                return O + "/agents/"

            def __enter__(self):
                return self

            def __exit__(self, *a):
                return False

        fetcher = HttpFetcher(min_interval=0)
        fetcher._opener = type("Op", (), {"open": lambda self, req, timeout=None: Dropped()})()
        resp = fetcher.get(O + "/agents/")
        self.assertFalse(resp.ok)
        self.assertIn("incomplete_read", resp.unreadable_reason)
        self.assertIn("44488", resp.unreadable_reason)


class PublishGateRegressions(unittest.TestCase):
    """2026-12-11 publish gates: robots unreadable means the whole site is
    NO_READ (RFC 9309), and non-public addresses are refused by default."""

    def test_robots_5xx_blocks_whole_site(self):
        pages = dict(GOOD)
        pages[O + "/robots.txt"] = Response(url=O + "/robots.txt", status=503, text="")
        fetcher = FixtureFetcher(pages)
        # FixtureFetcher returns the Response as-is; robots 503 -> blocked.
        report = audit(O, fetcher=fetcher)
        c = by_id(report)
        self.assertEqual(c["D1"]["status"], "NO_READ")
        self.assertEqual(report["summary"]["FAIL"], 0)
        self.assertNotIn(O + "/", fetcher.requested)

    def test_robots_network_error_blocks_whole_site(self):
        pages = dict(GOOD)
        pages[O + "/robots.txt"] = Response(url=O + "/robots.txt",
                                            error="network_error: refused")
        report = audit(O, fetcher=FixtureFetcher(pages))
        self.assertEqual(by_id(report)["D1"]["status"], "NO_READ")
        self.assertEqual(report["summary"]["FAIL"], 0)

    def test_literal_private_address_refused_by_default(self):
        from agent_governance_audit.fetch import HttpFetcher
        resp = HttpFetcher(min_interval=0).get("http://127.0.0.1:8080/")
        self.assertIsNotNone(resp.error)
        self.assertIn("blocked_address", resp.error)
        resp2 = HttpFetcher(min_interval=0).get("http://169.254.169.254/latest/meta-data/")
        self.assertIn("blocked_address", resp2.error)

    def test_loopback_target_reads_no_read_not_fail(self):
        report = audit("http://127.0.0.1:9")
        s = report["summary"]
        self.assertEqual(s["FAIL"], 0)
        self.assertEqual(s["PASS"], 0)
