import ipaddress
import urllib.error
import urllib.parse
import urllib.request


def validate_provider_url(url):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme not in ("https", "http") or not parsed.hostname:
        raise ValueError("Provider URL must be absolute HTTPS or loopback HTTP.")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("Provider URL must not contain credentials, query parameters, or fragments.")
    if parsed.scheme == "http":
        host = parsed.hostname.lower()
        try:
            is_loopback = ipaddress.ip_address(host).is_loopback
        except ValueError:
            is_loopback = host == "localhost"
        if not is_loopback:
            raise ValueError("Unencrypted HTTP is allowed only for loopback provider URLs.")
    return url


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(
            req.full_url, code, "Provider redirects are disabled for authenticated requests.", headers, fp
        )


def open_provider_request(request, timeout):
    validate_provider_url(request.full_url)
    opener = urllib.request.build_opener(_NoRedirectHandler())
    return opener.open(request, timeout=timeout)
