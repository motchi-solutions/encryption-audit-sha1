"""Values that look like secrets or insecure addresses but are public by design. Used by `scan` and `staged-secret-check`.

Python 3.7+ standard library only. No network.
"""
import re

# Cloudflare Turnstile documented test keys (source: https://developers.cloudflare.com/turnstile/troubleshooting/testing/,
# checked 2026-12-04). Site keys: 1x..AA, 2x..AB, 1x..BB, 2x..BB, 3x..FF. Secret keys: 1x, 2x, 3x followed by 31 zeros and AA.
# They are published so tests can pass or fail on purpose. Only these exact shapes are exempt, never "anything with an x".
TURNSTILE_TEST = re.compile(r"^(?:1x0{20}AA|2x0{20}AB|1x0{20}BB|2x0{20}BB|3x0{20}FF|[123]x0{31}AA)$")
# A value that is one character repeated cannot be a real key (for example 0000000000000000 or xxxxxxxxxxxxxxxx).
REPEATED = re.compile(r"^(.)\1{15,}$")

# Hosts that are reserved, local or documentation-only. A URL to one of these is not a real third party or a real exposure.
RESERVED_HOST = re.compile(r"(?i)(^|\.)(w3\.org|xmlsoap\.org|schemas\.\w+\.\w+|apache\.org|json-schema\.org|purl\.org|ietf\.org|"
                           r"cyclonedx\.org|openxmlformats\.org|sun\.com|gnu\.org|localhost|example\.(com|org|net|invalid)|"
                           r"[a-z0-9-]+\.(local|internal|localhost|example|invalid)|npmjs\.org|pypi\.org|pythonhosted\.org|"
                           r"golang\.org|crates\.io|rubygems\.org|maven\.org|yarnpkg\.com)$")


def is_public_test_value(val):
    """True for a documented public test key or an obviously fake repeated-character value."""
    return bool(TURNSTILE_TEST.match(val) or REPEATED.match(val))


def is_reserved_host(host):
    return bool(RESERVED_HOST.search(host.lower().rstrip(".")))
