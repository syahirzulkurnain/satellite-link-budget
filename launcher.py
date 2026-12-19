"""SatLink Lab portable launcher. The source-run app.py remains unchanged."""
from argparse import ArgumentParser
import errno
import json
import threading
from urllib.request import Request, build_opener, ProxyHandler
import webbrowser

from app import VERSION, make_server


def open_local_server(port=8000):
    """If the usual port is occupied, let the OS allocate a free loopback port."""
    try:
        return make_server(port)
    except OSError as exc:
        # Windows may report an occupied/exclusively held or unavailable port
        # as WSAEACCES (10013), rather than WSAEADDRINUSE (10048).
        # Retry only a requested nonzero local port, once; propagate any
        # failure on the OS-assigned port. Never change system permissions.
        windows_code = getattr(exc, "winerror", None)
        unavailable = (exc.errno == errno.EADDRINUSE
                       or windows_code in (10013, 10048)
                       or exc.errno in (10013, 10048))
        if port == 0 or not unavailable:
            raise
        return make_server(0)


def url_for(server):
    return f"http://127.0.0.1:{server.server_address[1]}"


def self_test():
    """Exercise the real packaged HTTP server and assets without opening a browser."""
    with make_server(0) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = url_for(server)
            opener = build_opener(ProxyHandler({}))

            def get(path):
                with opener.open(base + path, timeout=10) as r:
                    return r.read()

            def post(path, data):
                req = Request(base + path, data=json.dumps(data).encode(),
                              headers={"Content-Type": "application/json"})
                with opener.open(req, timeout=10) as r:
                    return json.load(r)

            health = json.loads(get("/api/health"))
            if health.get("version") != VERSION or health.get("product") != "SatLink Lab":
                raise RuntimeError("Health check version/product mismatch")
            if b"SatLink Lab" not in get("/"):
                raise RuntimeError("Main page missing product identity")
            if not get("/favicon.ico").startswith(b"\x00\x00\x01\x00"):
                raise RuntimeError("Favicon is not an ICO image")
            for path in ("/brand/mark.png", "/brand/banner.png"):
                if not get(path).startswith(b"\x89PNG\r\n\x1a\n"):
                    raise RuntimeError(f"Missing PNG asset: {path}")
            catalog = post("/api/calculators", {})
            if len(catalog) != 29:
                raise RuntimeError("Calculator catalogue size mismatch")
            for card in catalog:
                values = {f["key"]: f["default"] for f in card["fields"]}
                result = post("/api/calculator", {"id": card["id"], "inputs": values})
                if len(result["results"]) != len(card["outputs"]):
                    raise RuntimeError(f"Calculator output mismatch: {card['id']}")
            return {"product": "SatLink Lab", "version": VERSION,
                    "status": "PASS", "calculators": len(catalog), "local_assets": 3}
        finally:
            server.shutdown()
            thread.join(timeout=10)


def launch(port=8000, no_browser=False):
    with open_local_server(port) as server:
        url = url_for(server)
        print(f"SatLink Lab V{VERSION}\n{url}", flush=True)
        print("Local only. Keep this window open. Press Ctrl+C to stop.", flush=True)
        if not no_browser:
            # A browser can connect as soon as the server enters serve_forever.
            def show():
                try:
                    if not webbrowser.open(url):
                        print(f"Open this address manually: {url}", flush=True)
                except Exception:
                    print(f"Open this address manually: {url}", flush=True)
            threading.Thread(target=show, daemon=True).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("SatLink Lab stopped.", flush=True)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("Port must be between 0 and 65535")
    if args.self_test:
        print(json.dumps(self_test()), flush=True)
    else:
        launch(args.port, args.no_browser)


if __name__ == "__main__":
    main()
