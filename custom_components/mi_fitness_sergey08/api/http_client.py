"""Stdlib HTTP client with the small surface the adapted mifit code needs.

Home Assistant should not gain a ``requests`` requirement for this
integration, so GET requests go through ``urllib`` with a cookie jar.
Redirects can be disabled per request (the renewal flow must not follow
them, so credentials are never carried to a redirect target).
"""

from __future__ import annotations

import http.cookiejar
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field


@dataclass
class HttpResponse:
    status_code: int
    text: str
    headers: dict = field(default_factory=dict)
    cookies: dict = field(default_factory=dict)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class UrllibHttpClient:
    """A tiny ``requests.Session`` lookalike: ``get`` plus a cookie jar."""

    def __init__(self) -> None:
        self._jar = http.cookiejar.CookieJar()
        # ProxyHandler() honours the environment; Home Assistant normally
        # has none set and connects directly.
        self._opener = urllib.request.build_opener(
            urllib.request.ProxyHandler(),
            urllib.request.HTTPCookieProcessor(self._jar),
        )
        self._no_redirect_opener = urllib.request.build_opener(
            urllib.request.ProxyHandler(),
            urllib.request.HTTPCookieProcessor(self._jar),
            _NoRedirect(),
        )

    def get(
        self,
        url: str,
        *,
        params: dict | None = None,
        headers: dict | None = None,
        timeout: float = 30.0,
        cookies: dict | None = None,
        allow_redirects: bool | None = None,
    ) -> HttpResponse:
        if params:
            sep = "&" if "?" in url else "?"
            url = url + sep + urllib.parse.urlencode(params)
        request = urllib.request.Request(url, method="GET")
        for name, value in (headers or {}).items():
            request.add_header(name, value)
        if cookies:
            request.add_header(
                "Cookie", "; ".join(f"{k}={v}" for k, v in cookies.items())
            )
        opener = self._no_redirect_opener if allow_redirects is False else self._opener
        try:
            with opener.open(request, timeout=timeout) as response:
                body = response.read().decode("utf-8", "replace")
                return HttpResponse(
                    status_code=response.status,
                    text=body,
                    headers=dict(response.headers.items()),
                    cookies={c.name: c.value for c in self._jar},
                )
        except urllib.error.HTTPError as err:
            # A non-2xx status is a response, not a network failure: the
            # adapted code classifies statuses itself (401 renewal, 403...).
            body = err.read().decode("utf-8", "replace") if err.fp else ""
            return HttpResponse(
                status_code=err.code,
                text=body,
                headers=dict(err.headers.items()) if err.headers else {},
                cookies={c.name: c.value for c in self._jar},
            )
        except (urllib.error.URLError, TimeoutError, ConnectionError) as err:
            # Normalize to OSError with no URL in the message: login URLs
            # carry one-time tickets that must not reach logs.
            raise OSError("network request failed") from None
