import ipaddress
import re
import socket
from html import escape
from http.server import BaseHTTPRequestHandler
from urllib import error, parse
from urllib import request as urlrequest

MAX_BYTES = 6_000_000
MAX_HOPS = 5
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")


class ProxyError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


# --- те же guard'ы, что в summarize.py: только https и публичные хосты ---

def check_public_host(host):
    try:
        infos = socket.getaddrinfo(host, None)
    except socket.gaierror:
        raise ProxyError("Не удалось найти такой сайт.", 502)
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if (ip.is_private or ip.is_loopback or ip.is_link_local
                or ip.is_reserved or ip.is_multicast or ip.is_unspecified):
            raise ProxyError("Эта ссылка недоступна.", 403)


class NoRedirect(urlrequest.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def fetch_html(url):
    """Качает страницу (https, публичный хост); возвращает (финальный_url, html)."""
    opener = urlrequest.build_opener(NoRedirect)
    for _ in range(MAX_HOPS):
        parsed = parse.urlparse(url)
        if parsed.scheme != "https" or not parsed.hostname:
            raise ProxyError("Нужна ссылка, которая начинается с https://")
        check_public_host(parsed.hostname)
        req = urlrequest.Request(url, headers={
            "User-Agent": UA,
            "Accept": "text/html,text/plain;q=0.9",
        })
        try:
            resp = opener.open(req, timeout=12)
        except error.HTTPError as exc:
            if exc.code in (301, 302, 303, 307, 308) and exc.headers.get("Location"):
                url = parse.urljoin(url, exc.headers["Location"])
                continue
            raise ProxyError(f"Сайт ответил ошибкой {exc.code}.", 502)
        except Exception:
            raise ProxyError("Не удалось открыть сайт.", 502)
        ctype = resp.headers.get("Content-Type", "")
        if "text/html" not in ctype and "text/plain" not in ctype:
            raise ProxyError("Это не веб-страница с текстом.", 415)
        raw = resp.read(MAX_BYTES)
        charset = resp.headers.get_content_charset() or "utf-8"
        return url, raw.decode(charset, errors="replace")
    raise ProxyError("Слишком много перенаправлений.", 502)


# --- правка HTML: страница будет жить в iframe на нашем домене ---

# Типичные проверки «меня засосали в iframe» в инлайн-скриптах
ANTIFRAME_SUBS = [
    ("window.top", "window.self"),
    ("window.parent", "window.self"),
    ("parent.location", "self.location"),
    ("top.location", "self.location"),
    ("top!==self", "false"),
    ("top!=self", "false"),
    ("top===self", "true"),
    ("top==self", "true"),
    ("parent!==top", "false"),
    ("parent!=top", "false"),
]

META_CSP_RE = re.compile(
    r"<meta[^>]+http-equiv\s*=\s*['\"]?content-security-policy['\"]?[^>]*>", re.I)
A_HREF_RE = re.compile(r"(<a\b[^>]*?\bhref\s*=\s*)(['\"])(.*?)\2", re.I)
HEAD_RE = re.compile(r"(<head\b[^>]*>)", re.I)


def rewrite_html(html, page_url, origin):
    for a, b in ANTIFRAME_SUBS:
        html = html.replace(a, b)
    html = META_CSP_RE.sub("", html)

    def nav_to_proxy(m):
        val = m.group(3).strip().replace("&amp;", "&")
        if (not val or val.startswith(("#", "data:", "javascript:", "mailto:", "tel:", "about:"))
                or "api/proxy" in val):
            return m.group(0)
        absu = parse.urljoin(page_url, val)
        if parse.urlparse(absu).scheme != "https":
            return m.group(0)
        return f"{m.group(1)}{m.group(2)}{origin}/api/proxy?u={parse.quote(absu, safe='')}{m.group(2)}"

    html = A_HREF_RE.sub(nav_to_proxy, html)

    # base возвращает относительные css/js/картинки на исходный сайт
    base_tag = f'<base href="{escape(page_url)}">'
    if HEAD_RE.search(html):
        html = HEAD_RE.sub(r"\1" + base_tag, html, count=1)
    else:
        html = base_tag + html
    return html


def process(url, origin):
    final_url, html = fetch_html(url)
    if html.lstrip().startswith("<"):
        return final_url, rewrite_html(html, final_url, origin)
    return final_url, f"<pre>{escape(html)}</pre>"


class handler(BaseHTTPRequestHandler):
    def _send(self, status, body):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _origin(self):
        host = self.headers.get("X-Forwarded-Host") or self.headers.get("Host") or "localhost:3000"
        proto = self.headers.get("X-Forwarded-Proto") or "https"
        return f"{proto}://{host}"

    def do_GET(self):
        try:
            q = parse.parse_qs(parse.urlparse(self.path).query)
            url = (q.get("u") or [""])[0].strip()[:2000]
            if not url:
                raise ProxyError("Укажи параметр ?u=https://...")
            final_url, html = process(url, self._origin())
            self._send(200, html.encode("utf-8"))
        except ProxyError as exc:
            self._send(exc.status, f"<h3>{escape(exc.message)}</h3>".encode("utf-8"))
        except Exception as exc:
            print("proxy error:", repr(exc))
            self._send(500, "<h3>Внутренняя ошибка прокси.</h3>".encode("utf-8"))
