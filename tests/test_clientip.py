from __future__ import annotations

import pytest

from kfboot.clientip import parseTrustedProxies, resolveClientIp

RELAY = frozenset({"10.0.0.1"})


def test_no_trusted_proxies_uses_socket_peer():
    assert resolveClientIp("10.0.0.1", "203.0.113.7", frozenset()) == "10.0.0.1"


def test_tuple_remote_addr_is_supported():
    assert resolveClientIp(("198.51.100.4", 5555), None, frozenset()) == "198.51.100.4"


def test_trusted_peer_uses_rightmost_forwarded_for_entry():
    assert resolveClientIp("10.0.0.1", "1.2.3.4, 203.0.113.7", RELAY) == "203.0.113.7"


def test_trusted_peer_single_forwarded_for_entry():
    assert resolveClientIp("10.0.0.1", "203.0.113.7", RELAY) == "203.0.113.7"


def test_untrusted_peer_ignores_forwarded_for():
    assert resolveClientIp("198.51.100.4", "203.0.113.7", RELAY) == "198.51.100.4"


@pytest.mark.parametrize("header", [None, "", "   ", "not-an-ip", "203.0.113.7, garbage"])
def test_trusted_peer_with_unusable_header_falls_back_to_peer(header):
    assert resolveClientIp("10.0.0.1", header, RELAY) == "10.0.0.1"


def test_ipv6_entries_are_normalized():
    assert resolveClientIp("10.0.0.1", "2001:DB8::1", RELAY) == "2001:db8::1"


def test_unparseable_remote_addr_keeps_legacy_string_form():
    assert resolveClientIp("", None, RELAY) == ""
    assert resolveClientIp(None, "203.0.113.7", RELAY) == ""


def test_parse_trusted_proxies():
    assert parseTrustedProxies("") == frozenset()
    assert parseTrustedProxies(" 10.0.0.1 , ::1 ") == frozenset({"10.0.0.1", "::1"})
    with pytest.raises(ValueError):
        parseTrustedProxies("10.0.0.1,nope")
