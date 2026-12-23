
import ipaddress
import socket
import requests

from html.parser import HTMLParser
from urllib.parse import urlparse, urljoin


class PageTextParser(HTMLParser):

    def __init__(self):
        super().__init__()
        self.text = []
        self.title = ""
        self.in_title = False
        self.hidden_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "svg"):
            self.hidden_depth += 1
        elif tag == "title":
            self.in_title = True

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg"):
            self.hidden_depth = max(0, self.hidden_depth - 1)
        elif tag == "title":
            self.in_title = False

    def handle_data(self, data):
        text = data.strip()

        if self.in_title and text:
            self.title += text
        elif not self.hidden_depth and text:
            self.text.append(text)


class AerialWebRetriever:

    def __init__(self, timeout=15):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "AERIAL-AI/0.1"
        })

    def validate_url(self, url):

        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            return False

        if not parsed.hostname or parsed.username or parsed.password:
            return False

        try:
            addresses = socket.getaddrinfo(
                parsed.hostname,
                parsed.port or (443 if parsed.scheme == "https" else 80),
                type=socket.SOCK_STREAM
            )

            for address in addresses:
                ip = ipaddress.ip_address(address[4][0])

                if not ip.is_global:
                    return False

            return bool(addresses)

        except (ValueError, OSError):
            return False

    def retrieve(self, url):

        if not self.validate_url(url):
            return {"error": "URL is invalid or points to a private or restricted address."}

        current_url = url

        try:
            for _ in range(6):

                response = self.session.get(
                    current_url,
                    timeout=self.timeout,
                    allow_redirects=False
                )

                if response.is_redirect or response.is_permanent_redirect:
                    location = response.headers.get("Location")

                    if not location:
                        return {"error": "Redirect has no destination."}

                    current_url = urljoin(current_url, location)

                    if not self.validate_url(current_url):
                        return {"error": "Redirect to a restricted address blocked."}

                    continue

                response.raise_for_status()

                content_type = response.headers.get(
                    "Content-Type", ""
                ).lower()

                if "text/html" not in content_type:
                    return {"error": "The requested page is not HTML."}

                parser = PageTextParser()
                parser.feed(response.text)

                return {
                    "url": response.url,
                    "title": parser.title,
                    "content": " ".join(parser.text)[:10000],
                    "status": response.status_code
                }

            return {"error": "Too many redirects."}

        except requests.RequestException as error:
            return {"error": str(error)}

    def close(self):
        self.session.close()

