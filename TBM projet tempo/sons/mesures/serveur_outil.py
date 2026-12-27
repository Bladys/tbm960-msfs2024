# -*- coding: utf-8 -*-
"""Donne mon outil de mesure (mesure.js) a la page du film, sur ce PC seulement."""
import http.server, os
ICI = os.path.dirname(os.path.abspath(__file__))


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers(); self.wfile.write(open(os.path.join(ICI, "mesure.js"), "rb").read())

    def log_message(self, f, *a):
        pass


http.server.ThreadingHTTPServer(("127.0.0.1", 8962), H).serve_forever()
