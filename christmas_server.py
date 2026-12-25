"""Serve the card and personalize wishes. Run: python christmas_server.py"""

from functools import partial
from html import escape
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
import argparse
import webbrowser
from christmas_quiz import countdown_content, quiz_content, replace_section

ROOT = Path(__file__).resolve().parent
MARKER = "<!-- WISH_RESULT -->"


class ChristmasHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path in ("/", "/index.html"):
            self.send_response(302)
            self.send_header("Location", "countdown.html")
            self.end_headers()
            return
        if url.path not in ("/christmas-night.html", "/countdown.html", "/quiz.html"):
            return super().do_GET()

        try:
            values = parse_qs(url.query, max_num_fields=10)
        except ValueError:
            self.send_error(400, "Invalid query")
            return
        if url.path == "/countdown.html":
            page = (ROOT / "countdown.html").read_text(encoding="utf-8")
            self.send_page(replace_section(page, "COUNTDOWN", countdown_content()))
            return
        if url.path == "/quiz.html":
            page = (ROOT / "quiz.html").read_text(encoding="utf-8")
            self.send_page(replace_section(page, "QUIZ", quiz_content(values)))
            return
        name = " ".join(values.get("name", [""])[0].split())[:60]
        name = "".join(c for c in name if c.isprintable()).strip()
        page = (ROOT / "christmas-night.html").read_text(encoding="utf-8")
        if name:
            safe_name = escape(name, quote=True)
            wish = (f'<p id="wish-result" role="status"><strong>'
                    f'Merry Christmas {safe_name}!</strong> '
                    'May your Christmas be filled with happiness and magic!</p>')
            page = page.replace('type="text" placeholder=',
                                f'type="text" value="{safe_name}" placeholder=', 1)
        elif "name" in values:
            wish = '<p id="wish-result" role="status">Please enter your name.</p>'
        else:
            wish = MARKER
        self.send_page(page.replace(MARKER, wish, 1))

    def send_page(self, page):
        data = page.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)


def main():
    parser = argparse.ArgumentParser(description="Open the Christmas Night card.")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    handler = partial(ChristmasHandler, directory=str(ROOT))
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
        address = f"http://127.0.0.1:{server.server_port}/"
        print(f"Christmas Night is running at {address}", flush=True)
        print("Press Ctrl+C to stop.", flush=True)
        if not args.no_browser:
            webbrowser.open(address)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
