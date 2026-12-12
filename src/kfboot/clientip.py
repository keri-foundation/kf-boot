"""Client IP resolution behind trusted reverse proxies."""
from __future__ import annotations

import ipaddress


def parseTrustedProxies(value: str) -> frozenset[str]:
    """Parse a comma-separated list of proxy IPs; raise ValueError on any invalid entry."""
    proxies = set()
    for part in (value or "").split(","):
        part = part.strip()
        if part:
            proxies.add(str(ipaddress.ip_address(part)))
    return frozenset(proxies)


def _validIp(value) -> str | None:
    if isinstance(value, tuple):
        value = value[0] if value else None
    if not isinstance(value, str):
        return None
    try:
        return str(ipaddress.ip_address(value.strip()))
    except ValueError:
        return None


def _legacyString(remote_addr) -> str:
    if isinstance(remote_addr, tuple):
        return str(remote_addr[0] or "") if remote_addr else ""
    return str(remote_addr or "")


def resolveClientIp(remote_addr, forwarded_for: str | None, trusted: frozenset[str]) -> str:
    """Return the client IP used for per-IP limits.

    Only X-Forwarded-For is consulted, and only when the socket peer is a
    configured trusted proxy. The rightmost entry is the one that proxy
    appended; anything to its left is client-supplied and ignored.
    """
    peer = _validIp(remote_addr)
    if peer is None:
        return _legacyString(remote_addr)
    if peer not in trusted or not forwarded_for:
        return peer
    client = _validIp(forwarded_for.split(",")[-1])
    return client if client is not None else peer
