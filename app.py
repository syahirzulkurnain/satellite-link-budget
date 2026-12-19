"""Local, loopback-only engineering lab. Run: python app.py"""
from argparse import ArgumentParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
from src.application import link_payload, geometry_payload, orbit_payload
from src.calculators import catalog_payload, calculator_payload

ROOT=Path(__file__).resolve().parent
WEB_FILE=ROOT/"web"/"index.html"
BRAND_DIR=ROOT/"assets"/"branding"
# Exact routes only; never expose the repository, arbitrary files or directory listings.
BRAND_ROUTES={
    "/favicon.ico": ("favicon.ico","image/x-icon"),
    "/brand/mark.png": ("favicon.png","image/png"),
    "/brand/banner.png": ("github-banner.png","image/png"),
}
VERSION="1.0.0"
MAX_BODY=64*1024

class LabHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Avoid printing one line for every interactive input adjustment.
        pass

    def _local_request(self):
        host=self.headers.get("Host","")
        port=self.server.server_address[1]
        allowed={f"127.0.0.1:{port}",f"localhost:{port}"}
        if host not in allowed: return False
        origin=self.headers.get("Origin")
        return not origin or origin in {f"http://{h}" for h in allowed}

    def _send(self,status,body,content_type):
        self.send_response(status)
        self.send_header("Content-Type",content_type)
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; img-src 'self' data:; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)

    def _json(self,status,payload):
        self._send(status,json.dumps(payload,allow_nan=False).encode("utf-8"),"application/json; charset=utf-8")

    def do_GET(self):
        if not self._local_request():
            self._json(403,{"error":"Only the local lab origin is allowed"});return
        if self.path in ("/","/index.html"):
            self._send(200,WEB_FILE.read_bytes(),"text/html; charset=utf-8")
        elif self.path=="/api/health":
            self._json(200,{"status":"ok","engine":"Python RF & orbital engine","version":VERSION,"product":"SatLink Lab"})
        elif self.path in BRAND_ROUTES:
            name,content_type=BRAND_ROUTES[self.path]
            path=BRAND_DIR/name
            if not path.is_file():
                self._json(404,{"error":"Brand asset not installed"});return
            self._send(200,path.read_bytes(),content_type)
        else:
            self._json(404,{"error":"Not found"})

    def do_POST(self):
        if not self._local_request():
            self._json(403,{"error":"Only the local lab origin is allowed"});return
        try:
            if self.headers.get_content_type()!="application/json":
                self._json(415,{"error":"Expected application/json"});return
            size=int(self.headers.get("Content-Length","0"))
            if size<=0 or size>MAX_BODY:
                self._json(413,{"error":"Invalid request size"});return
            data=json.loads(self.rfile.read(size),parse_constant=lambda t: (_ for _ in ()).throw(ValueError("Non-finite JSON number")))
            if not isinstance(data,dict): raise ValueError("Expected a JSON object")
            if self.path=="/api/link":
                inputs=data.get("inputs")
                if not isinstance(inputs,dict): raise ValueError("Expected link inputs")
                result=link_payload(data.get("mode"),inputs)
            elif self.path=="/api/geometry": result=geometry_payload(data)
            elif self.path=="/api/orbit": result=orbit_payload(data)
            elif self.path=="/api/calculators": result=catalog_payload()
            elif self.path=="/api/calculator": result=calculator_payload(data.get("id"),data.get("inputs"))
            else:
                self._json(404,{"error":"Not found"});return
            self._json(200,result)
        except (ValueError, TypeError, OverflowError, ZeroDivisionError, UnicodeError) as exc:
            self._json(400,{"error":str(exc)})

def make_server(port=8000):
    if not WEB_FILE.is_file(): raise FileNotFoundError("Missing web/index.html")
    return ThreadingHTTPServer(("127.0.0.1",port),LabHandler)

def main():
    p=ArgumentParser(description=__doc__);p.add_argument("--port",type=int,default=8000);a=p.parse_args()
    with make_server(a.port) as server:
        print(f"SatLink Lab V{VERSION} | http://127.0.0.1:{server.server_address[1]}",flush=True)
        print("Local only. Press Ctrl+C to stop.",flush=True)
        try: server.serve_forever()
        except KeyboardInterrupt: print("\nServer stopped.")

if __name__=="__main__": main()
