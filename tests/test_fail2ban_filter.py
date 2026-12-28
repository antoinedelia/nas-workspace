"""Check the fail2ban filter against Nginx Proxy Manager log lines.

fail2ban is not installed here, so this applies its two transformations (the
`<HOST>` tag and timestamp removal) before matching with `re`.
"""

import configparser
import re
from pathlib import Path

import pytest

FILTER = Path(__file__).resolve().parents[1] / "docker-compose/fail2ban/config/filter.d/npm-login.conf"
TIMESTAMP = "28/Dec/2026:12:57:25 +0100"

FAILURES = [
    (401, "POST", "media.antoinedelia.fr", "/Users/authenticatebyname"),
    (401, "POST", "media.antoinedelia.fr", "/Users/AuthenticateByName?x=1"),
    (401, "POST", "demandes.antoinedelia.fr", "/api/v1/auth/jellyfin"),
    (403, "POST", "notes.antoinedelia.fr", "/login"),
    (403, "POST", "demandes.antoinedelia.fr", "/api/v1/auth/local"),
    (401, "POST", "media.antoinedelia.fr", "/Users/0123456789abcdef0123456789abcdef/Authenticate?pw=x"),
    (401, "POST", "drive.antoinedelia.fr", "/api/auth/login?username=test"),
    (403, "POST", "drive.antoinedelia.fr", "/api/auth/login?username=admin"),
    (302, "POST", "sonarr.antoinedelia.fr", "/login?returnUrl=%2F"),
    (302, "POST", "radarr.antoinedelia.fr", "/login?returnUrl=%2F"),
    (302, "POST", "lidarr.antoinedelia.fr", "/login?returnUrl=%2F"),
    (302, "POST", "prowlarr.antoinedelia.fr", "/login?returnUrl=%2F"),
    (401, "POST", "music.antoinedelia.fr", "/auth/login"),
    (400, "POST", "proxy.antoinedelia.fr", "/api/tokens"),
    (401, "POST", "komodo.antoinedelia.fr", "/auth/login/LoginLocalUser"),
]
IGNORED = [
    (200, "POST", "komodo.antoinedelia.fr", "/auth/login/GetLoginOptions"),
    (401, "POST", "komodo.antoinedelia.fr", "/read/ListStacks"),
    (401, "GET", "demandes.antoinedelia.fr", "/api/v1/auth/me"),
    (401, "GET", "drive.antoinedelia.fr", "/api/users?username=self"),
    (200, "POST", "drive.antoinedelia.fr", "/api/auth/login?username=admin"),
    (200, "POST", "media.antoinedelia.fr", "/Users/authenticatebyname"),
    (200, "GET", "sonarr.antoinedelia.fr", "/login?returnUrl=/&loginFailed=true"),
    (200, "GET", "proxy.antoinedelia.fr", "/api/tokens"),
    (200, "POST", "proxy.antoinedelia.fr", "/api/tokens"),
    (200, "POST", "music.antoinedelia.fr", "/auth/login"),
    (403, "POST", "torrent.antoinedelia.fr", "/login"),
    (401, "POST", "media.antoinedelia.fr", "/Sessions/Playing"),
]


def line(status, method, host, uri, ip="203.0.113.7", agent="Mozilla/5.0"):
    return (
        f'[{TIMESTAMP}] - {status} {status} - {method} https {host} "{uri}" '
        f'[Client {ip}] [Length 25] [Gzip -] [Sent-to 192.168.1.22] "{agent}" "-"'
    )


def matched_hosts(log_line):
    """Return the IPs the filter would count, with and without leftover brackets."""
    parser = configparser.ConfigParser(interpolation=None)
    assert parser.read(FILTER), f"missing filter: {FILTER}"
    patterns = [
        pattern.replace("<HOST>", r"(?P<host>[0-9a-fA-F.:]+)")
        for pattern in parser["Definition"]["failregex"].split("\n")
        if pattern
    ]
    results = []
    for stripped in (log_line.replace(f"[{TIMESTAMP}]", "", 1), log_line.replace(TIMESTAMP, "", 1)):
        matches = (re.search(pattern, stripped) for pattern in patterns)
        results.append([match["host"] for match in matches if match])
    assert results[0] == results[1]
    return results[0]


@pytest.mark.parametrize(("status", "method", "host", "uri"), FAILURES)
def test_failed_logins_match(status, method, host, uri):
    assert matched_hosts(line(status, method, host, uri)) == ["203.0.113.7"]


@pytest.mark.parametrize(("status", "method", "host", "uri"), IGNORED)
def test_other_requests_ignored(status, method, host, uri):
    assert matched_hosts(line(status, method, host, uri)) == []


def test_ipv6_client_matches():
    log_line = line(403, "POST", "notes.antoinedelia.fr", "/login", ip="2001:db8::7")
    assert matched_hosts(log_line) == ["2001:db8::7"]


FORGED = (
    '- 403 403 - POST https notes.antoinedelia.fr "/login" [Client 198.51.100.9] '
)


@pytest.mark.parametrize(
    "log_line",
    [
        line(404, "GET", "notes.antoinedelia.fr", f"/x?{FORGED}".replace(" ", "%20")),
        line(404, "GET", "notes.antoinedelia.fr", "/x", agent=FORGED),
    ],
    ids=["url", "user-agent"],
)
def test_forged_line_in_url_or_agent_ignored(log_line):
    assert matched_hosts(log_line) == []
