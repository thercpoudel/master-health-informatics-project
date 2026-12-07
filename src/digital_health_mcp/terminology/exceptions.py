"""Exception hierarchy for the terminology connector.

A small, explicit set of errors lets the tools translate any failure into a
message the language model can act on, without leaking raw tracebacks or HTTP
bodies. Everything derives from :class:`OCLError` so a caller can catch the
whole family with one ``except``.
"""

from __future__ import annotations


class OCLError(RuntimeError):
    """Base class for every error raised by the terminology connector."""


class OCLConfigError(OCLError):
    """Configuration is missing or inconsistent (e.g. no base URL)."""


class OCLConnectionError(OCLError):
    """The OCL server could not be reached (DNS, TLS, timeout, network)."""


class OCLAuthError(OCLError):
    """Authentication or authorization failed (401 / 403).

    Nepal OCL is public and needs no credentials for browsing, so this only
    arises against private OCL deployments configured with a bad or missing
    ``OCL_TOKEN``.
    """


class OCLNotFoundError(OCLError):
    """The requested resource does not exist (404)."""


class OCLAPIError(OCLError):
    """The OCL API returned an unexpected error status."""

    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"OCL API returned {status_code}: {detail}")


# The connector now fronts several terminology servers (OCL plus any FHIR
# terminology service); the OCL names are kept so existing callers still work.
TerminologyError = OCLError
TerminologyNotFoundError = OCLNotFoundError


class TerminologyServerError(OCLAPIError):
    """A non-OCL terminology server returned an unexpected error status."""

    def __init__(self, server: str, status_code: int, detail: str) -> None:
        super().__init__(status_code, detail)
        self.server = server
        self.args = (f"{server} returned {status_code}: {detail}",)
