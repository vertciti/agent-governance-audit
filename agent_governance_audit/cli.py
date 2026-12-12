"""Command line: audit / checks / mcp."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .audit import audit
from .mcp_server import serve
from .registry import CHECKS, CRITERIA_VERSION
from .report import to_markdown


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="agent-governance-audit",
        description="Audit a site's public agent-governance signals: identity, "
                    "authorization, audit trail, revocation, responsibility. "
                    "Read-only, GET only, robots.txt honoured, no total score.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_audit = sub.add_parser("audit", help="audit one site")
    p_audit.add_argument("url", help="site origin, e.g. https://example.com")
    p_audit.add_argument("--format", choices=("markdown", "json"), default="markdown")
    p_audit.add_argument("--out-dir", help="also write <host>.json and <host>.md here")
    p_audit.add_argument("--fail-on-fail", action="store_true",
                         help="exit 1 if any scored check FAILs (NO_READ never fails the run)")
    p_audit.add_argument("--allow-private", action="store_true",
                         help="allow loopback/private target addresses (local testing only; "
                              "the MCP server never allows this)")

    p_checks = sub.add_parser("checks", help="list the check registry")
    p_checks.add_argument("--format", choices=("markdown", "json"), default="markdown")

    sub.add_parser("mcp", help="serve the read-only MCP tools over stdio")
    args = parser.parse_args(argv)

    if args.command == "mcp":
        return serve()

    if args.command == "checks":
        if args.format == "json":
            print(json.dumps({"criteria_version": CRITERIA_VERSION, "checks": CHECKS}, indent=2))
        else:
            print(f"Criteria version {CRITERIA_VERSION} -- {len(CHECKS)} checks "
                  f"({sum(c['mode'] == 'scored' for c in CHECKS)} scored, "
                  f"{sum(c['mode'] == 'log_only' for c in CHECKS)} log-only)\n")
            for c in CHECKS:
                print(f"{c['id']:4} [{c['category']}] ({c['mode']}) {c['title']}")
        return 0

    if args.allow_private:
        from .fetch import HttpFetcher
        report = audit(args.url, fetcher=HttpFetcher(allow_private=True))
    else:
        report = audit(args.url)
    if args.out_dir:
        out = Path(args.out_dir)
        out.mkdir(parents=True, exist_ok=True)
        host = report["target"].split("://", 1)[1].replace(":", "_")
        (out / f"{host}.json").write_text(json.dumps(report, indent=2) + "\n")
        (out / f"{host}.md").write_text(to_markdown(report))
        print(f"wrote {out / (host + '.json')} and {out / (host + '.md')}", file=sys.stderr)
    print(json.dumps(report, indent=2) if args.format == "json" else to_markdown(report))
    if args.fail_on_fail and report["summary"]["FAIL"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
