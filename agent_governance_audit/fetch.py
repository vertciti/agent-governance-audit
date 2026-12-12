"""Polite, read-only fetching.

Rules baked in, not configurable away:
- GET only. This module has no code path that sends POST/PUT/DELETE.
- Named User-Agent. No browser impersonation.
- robots.txt is honoured by the caller before any other path is fetched;
  a disallowed path becomes NO_READ, never a workaround.
- Bounded redirects, bounded body size, timeout, and a minimum interval
  between requests to the same host.
- No credentials, no cookies, no wall bypass. A 403 is reported as a 403.
"""
from __future__ import annotations

import hashlib
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone

USER_AGENT = (
    "agent-governance-audit/0.1.0 "
    "(read-only public-signal audit; GET only; honours robots.txt; "
    "https://github.com/vertciti/agent-governance-audit)"
)

# This cell's egress resolves public names to a synthetic benchmarking
# range (198.18.0.0/15); it is a proxy artefact, not a target address,
# so the SSRF guard below does not treat that range as private.
_PROXY_SYNTHETIC = None  # set after ipaddress import in guard section
MAX_BODY_BYTES = 2_000_000
MAX_REDIRECTS = 5
DEFAULT_TIMEOUT = 10.0
MIN_INTERVAL_SECONDS = 0.4


def utcnow() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass
class Response:
    url: str
    final_url: str = ""
    status: int | None = None
    text: str = ""
    headers: dict = field(default_factory=dict)
    error: str | None = None
    fetched_at: str = ""

    def __post_init__(self):
        if not self.final_url:
            self.final_url = self.url
        if not self.fetched_at:
            self.fetched_at = utcnow()

    @property
    def ok(self) -> bool:
        return self.error is None and self.status is not None and 200 <= self.status < 300

    @property
    def absent(self) -> bool:
        """The server was read successfully and said the thing is not there."""
        return self.error is None and self.status in (404, 410)

    @property
    def unreadable_reason(self) -> str | None:
        """Why this response cannot support a PASS/FAIL judgement, if so."""
        if self.error:
            return self.error
        if self.status is None:
            return "no_status"
        if self.ok or self.absent:
            return None
        return f"http_{self.status}"

    def evidence(self, excerpt: str = "") -> dict:
        body = self.text or ""
        if not excerpt:
            excerpt = " ".join(body.split())[:240]
        return {
            "url": self.final_url,
            "fetched_at": self.fetched_at,
            "status": self.status,
            "error": self.error,
            "body_sha256": hashlib.sha256(body.encode("utf-8", "replace")).hexdigest(),
            "excerpt": " ".join(str(excerpt).split())[:240],
        }


class _BoundedRedirects(urllib.request.HTTPRedirectHandler):
    """Redirects stay on the original host over http/https. A redirect
    anywhere else (other host, private address, downgraded scheme) is
    refused here; the auditor also re-checks the final URL's host, and a
    refused or off-host landing reads as NO_READ, never as content."""

    max_redirections = MAX_REDIRECTS

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parts = urllib.parse.urlsplit(newurl)
        origin = urllib.parse.urlsplit(req.full_url)
        if parts.scheme not in ("http", "https") or parts.netloc != origin.netloc:
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


import ipaddress
import socket
import urllib.parse

_PROXY_SYNTHETIC = ipaddress.ip_network("198.18.0.0/15")


def _address_blocked(host: str) -> str | None:
    """SSRF guard: refuse a target whose addresses are not public.

    Literal IPs are checked directly; hostnames are resolved and every
    answer is checked. Loopback, private, link-local (cloud metadata),
    multicast, reserved and unspecified addresses are refused. A DNS
    failure is not a block (the fetch itself will report it)."""
    def bad(ip) -> bool:
        if ip in _PROXY_SYNTHETIC:
            return False
        return (ip.is_loopback or ip.is_private or ip.is_link_local
                or ip.is_multicast or ip.is_reserved or ip.is_unspecified)
    try:
        literal = ipaddress.ip_address(host)
        return f"blocked_address: {host} is not a public address" if bad(literal) else None
    except ValueError:
        pass
    try:
        infos = socket.getaddrinfo(host, None, proto=socket.IPPROTO_TCP)
    except Exception:
        return None
    for info in infos:
        try:
            ip = ipaddress.ip_address(info[4][0])
        except ValueError:
            continue
        if bad(ip):
            return f"blocked_address: {host} resolves to non-public {ip}"
    return None


class HttpFetcher:
    """Real network fetcher. One GET per call; retries are the caller's
    explicit, bounded choice (the auditor retries a timeout once)."""

    def __init__(self, timeout: float = DEFAULT_TIMEOUT,
                 min_interval: float = MIN_INTERVAL_SECONDS,
                 allow_private: bool = False):
        self.timeout = timeout
        self.min_interval = min_interval
        # Explicit local-testing opt-in (CLI only). The MCP server never
        # sets this: an agent-driven caller must not be able to aim the
        # fetcher at loopback or private addresses.
        self.allow_private = allow_private
        self._last_request_at = 0.0
        self._opener = urllib.request.build_opener(_BoundedRedirects())
        self.request_count = 0

    def get(self, url: str) -> Response:
        if not self.allow_private:
            host = urllib.parse.urlsplit(url).hostname or ""
            blocked = _address_blocked(host)
            if blocked:
                return Response(url=url, error=blocked)
        wait = self.min_interval - (time.monotonic() - self._last_request_at)
        if wait > 0:
            time.sleep(wait)
        self._last_request_at = time.monotonic()
        self.request_count += 1
        req = urllib.request.Request(url, method="GET", headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/json,text/plain,application/xml;q=0.9,*/*;q=0.5",
        })
        try:
            with self._opener.open(req, timeout=self.timeout) as resp:
                raw = resp.read(MAX_BODY_BYTES + 1)[:MAX_BODY_BYTES]
                charset = resp.headers.get_content_charset() or "utf-8"
                # read(amt) returns a truncated body silently when the
                # connection drops mid-transfer (observed behind an egress
                # proxy: 12-37 KB of a declared 44,488, navigation first,
                # governance text never arrived). A partial body graded as
                # a whole page manufactures FAILs, so a short read against
                # a declared Content-Length is a transport error, retried
                # by the caller and otherwise NO_READ. See CALIBRATION.md.
                error = None
                declared = resp.headers.get("Content-Length")
                if declared and declared.isdigit():
                    expected = int(declared)
                    if expected <= MAX_BODY_BYTES and len(raw) < expected:
                        error = f"incomplete_read: {len(raw)} of {expected} bytes"
                return Response(
                    url=url, final_url=resp.geturl(), status=resp.status,
                    text=raw.decode(charset, "replace"), error=error,
                    headers={k.lower(): v for k, v in resp.headers.items()},
                )
        except urllib.error.HTTPError as exc:
            # HTTP errors are returned, not retried -- including 429,
            # whose Retry-After the caller honours by not re-asking.
            try:
                raw = exc.read(MAX_BODY_BYTES) or b""
            except Exception:
                raw = b""
            return Response(url=url, final_url=exc.geturl() or url,
                            status=exc.code, text=raw.decode("utf-8", "replace"),
                            headers={k.lower(): v for k, v in (exc.headers or {}).items()})
        except urllib.error.URLError as exc:
            return Response(url=url, error=f"network_error: {exc.reason}")
        except TimeoutError:
            return Response(url=url, error="timeout")
        except Exception as exc:  # ssl, redirect loop, malformed, ...
            return Response(url=url, error=f"{type(exc).__name__}: {exc}")


class FixtureFetcher:
    """Offline fetcher for tests: exact-URL map, everything else 404.

    Values may be a string (200 body), an int (status), or a Response.
    """

    def __init__(self, pages: dict):
        self.pages = pages
        self.request_count = 0
        self.requested: list[str] = []

    def get(self, url: str) -> Response:
        self.request_count += 1
        self.requested.append(url)
        value = self.pages.get(url, 404)
        if isinstance(value, Response):
            return value
        if isinstance(value, int):
            return Response(url=url, status=value, text="")
        return Response(url=url, status=200, text=str(value))
