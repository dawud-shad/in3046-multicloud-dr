"""Fake /info server for rehearsing failover measurements locally.

Answers GET /info with a fixed provider, so a provider switch can be simulated
on one laptop: start it as "aws", stop it mid-test, then start it as "gcp".

Usage:
    python3 scripts/load/fake_info_server.py aws
    python3 scripts/load/fake_info_server.py gcp --port 5173
"""
import argparse
import json
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REGIONS = {"aws": "eu-west-2", "gcp": "europe-west2"}


def make_handler(provider):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path.split("?")[0] != "/info":
                self.send_error(404)
                return
            body = json.dumps({
                "status": "ok",
                "provider": provider,
                "region": REGIONS[provider],
                "db": "connected",
                "version": "fake",
                "uptime_seconds": 0,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass  # keep the terminal quiet

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("provider", choices=sorted(REGIONS))
    parser.add_argument("--port", type=int, default=5173)
    args = parser.parse_args()

    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(args.provider))
    print(f"Fake /info answering as '{args.provider}' on http://localhost:{args.port}/info (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
