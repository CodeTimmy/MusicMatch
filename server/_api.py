from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
import json
from _spotify_load import spotify_load

def start_api():
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            print(f"▶ {self.client_address[0]} send reqest {self.path}", flush=True)
            # self.path == "/download?id=abc123&source=spotify"
            if not self.path.startswith("/api"):
                self.send_response(301)                 # 302 = temporär, 301 = permanent
                self.send_header("Location", "https://codetimmy.github.io/MusicMatch")
                self.end_headers()
                return
                
            parsed = urlparse(self.path)
            params = parse_qs(parsed.query)   # {"id": ["abc123"], "source": ["spotify"]}

            if self.path.startswith("/api/download"):
                # Einzelnen Wert holen (mit Default, falls nicht vorhanden)
                playlist_id = params.get("id", [None])[0]
                source = params.get("source", [None])[0]

                # Optional: fehlenden Parameter abfangen
                if (playlist_id is None) or (source is None):
                    self.send_response(400)
                    self.send_header("Content-Type", "text/plain; charset=utf-8")
                    self.end_headers()
                    self.wfile.write(b"Missing parameters")
                else:
                    if source == "spotify":
                        spotify_load(playlist_id, self)
                    elif source == "youtube":
                        self.send_response(400)
                        self.send_header("Content-Type", "text/plain; charset=utf-8")
                        self.end_headers()
                        self.wfile.write(b"Youtube not implemented (yet...)")
                    else:
                        self.send_response(400)
                        self.send_header("Content-Type", "text/plain; charset=utf-8")
                        self.end_headers()
                        self.wfile.write(f"Unknown source: {source}".encode())

        def log_message(self, format, *args):
            pass
    
    server = ThreadingHTTPServer(("0.0.0.0", 27021), Handler)

    print("✔ Webserver started", flush=True)
    
    server.serve_forever()
