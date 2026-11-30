#!/usr/bin/env python3
"""Post Pulse helper.

Runs a small web server on your own computer (127.0.0.1 only) that:
  * serves PostPulse.html, and
  * reads the public text of an Instagram or Facebook post from its link,
    which a web page can't do on its own because those sites block it.

Uses only Python's standard library. Stop it with Ctrl+C.
"""
import html.parser
import http.server
import json
import os
import re
import socket
import sys
import threading
import urllib.parse
import urllib.request
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "PostPulse.html")
ALLOWED = ("instagram.com", "facebook.com", "fb.watch", "fb.com")
AGENTS = (
    "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
)


def host_ok(url):
    try:
        p = urllib.parse.urlparse(url)
    except ValueError:
        return False
    h = (p.hostname or "").lower()
    return p.scheme in ("http", "https") and any(h == d or h.endswith("." + d) for d in ALLOWED)


class MetaParser(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}

    def handle_starttag(self, tag, attrs):
        if tag != "meta":
            return
        a = dict(attrs)
        key = (a.get("property") or a.get("name") or "").lower()
        if key and a.get("content") and key not in self.meta:
            self.meta[key] = a["content"]


def clean_instagram(desc):
    """Instagram descriptions look like: '12 likes, 3 comments - user on May 1, 2025: "caption"'."""
    author = ""
    m = re.match(r'^.*?-\s*([A-Za-z0-9._]+)\s+on\s+[^:]+:\s*["“](.*)["”]\s*\.?\s*$', desc, re.S)
    if m:
        return m.group(2).strip(), m.group(1)
    m = re.search(r'["“](.*)["”]', desc, re.S)
    return (m.group(1).strip() if m else desc.strip()), author


def fetch_post(url):
    last = "No readable text found."
    for ua in AGENTS:
        req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept-Language": "en-US,en;q=0.9,es;q=0.8,fr;q=0.7"})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                if not host_ok(r.geturl()):
                    last = "The link redirected away from Instagram/Facebook."
                    continue
                body = r.read(3_000_000).decode("utf-8", "replace")
        except Exception as e:  # network errors, 4xx/5xx
            last = str(e)
            continue
        p = MetaParser()
        try:
            p.feed(body)
        except Exception:
            pass
        desc = p.meta.get("og:description") or p.meta.get("description") or p.meta.get("twitter:description") or ""
        title = p.meta.get("og:title") or ""
        if not desc:
            continue
        desc = html.unescape(desc)
        author = ""
        if "instagram.com" in url:
            desc, author = clean_instagram(desc)
        # Login walls return a generic description; treat those as failures.
        if re.search(r"(log in|sign up|inicia sesi|connecte).{0,60}(instagram|facebook)", desc, re.I) and len(desc) < 200:
            last = "The post needs a login to view."
            continue
        return {"ok": True, "text": desc, "title": html.unescape(title), "author": author}
    return {"ok": False, "error": last}


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_json(self, obj, code=200):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if u.path in ("/", "/index.html", "/PostPulse.html"):
            with open(PAGE, "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        elif u.path == "/api/ping":
            self.send_json({"ok": True})
        elif u.path == "/api/fetch":
            target = (urllib.parse.parse_qs(u.query).get("url") or [""])[0]
            if not host_ok(target):
                self.send_json({"ok": False, "error": "Only Instagram and Facebook links are supported."}, 400)
            else:
                self.send_json(fetch_post(target))
        else:
            self.send_error(404)


def free_port(start=8765):
    for port in range(start, start + 20):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    sys.exit("No free port found.")


if __name__ == "__main__":
    port = free_port()
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    link = f"http://127.0.0.1:{port}/"
    print(f"Post Pulse is running at {link}\nLeave this window open while you use it. Press Ctrl+C to stop.")
    threading.Timer(0.8, lambda: webbrowser.open(link)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
