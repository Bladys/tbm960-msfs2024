# -*- coding: utf-8 -*-
"""Recoit les mesures (raies et niveaux par bande) calculees par la page du film, et les range ici. Aucun son n'est transmis ni garde."""
import http.server, os, re
ICI = os.path.dirname(os.path.abspath(__file__))


class H(http.server.BaseHTTPRequestHandler):
    def _ent(self, code=200):
        self.send_response(code)
        self.send_header("Access-Control-Allow-Origin", self.headers.get("Origin", "*"))
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "content-type")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.end_headers()

    def do_OPTIONS(self):
        self._ent(204)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        nom = re.sub(r"[^A-Za-z0-9_-]", "", self.path)[:60]
        if not nom or n > 40_000_000:
            return self._ent(400)
        open(os.path.join(ICI, nom + ".json"), "wb").write(self.rfile.read(n))
        self._ent(); self.wfile.write(b"ok")

    def log_message(self, f, *a):
        print(f % a, flush=True)


http.server.ThreadingHTTPServer(("127.0.0.1", 8961), H).serve_forever()
