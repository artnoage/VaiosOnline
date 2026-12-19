#!/usr/bin/env python3
import http.server
from urllib.parse import unquote

PORT = 9001


def private(path: str) -> bool:
    """Repo internals are never served: dot paths, _folders, server code, notes (*.py, *.md)."""
    parts = [p for p in unquote(path.split("?", 1)[0].split("#", 1)[0]).replace("\\", "/").split("/") if p]
    return any(p.startswith((".", "_")) for p in parts) or bool(parts and parts[-1].endswith((".py", ".md")))


class Handler(http.server.SimpleHTTPRequestHandler):
    timeout = 60  # drop idle or stalled connections instead of holding a thread forever

    def send_head(self):
        if private(self.path):
            self.send_error(404)
            return None
        return super().send_head()

    def list_directory(self, path):
        # Folders without index.html are not browsable (no file listings).
        self.send_error(404)
        return None


# One daemon thread per request; ThreadingHTTPServer also rebinds at once after a restart.
with http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler) as httpd:
    print(f"Serving at port {PORT}")
    httpd.serve_forever()
