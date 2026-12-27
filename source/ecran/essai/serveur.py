# Petit serveur local pour l'essai : /Pages/... vient de sortie/html_ui, le reste du dossier essai.
# Usage : python serveur.py [port]   puis http://127.0.0.1:8960/?page=pfd
import http.server, pathlib, sys, urllib.parse
ICI = pathlib.Path(__file__).resolve().parent
JEU = ICI.parent / "sortie" / "html_ui"
class Page(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, adresse):
        p = urllib.parse.unquote(urllib.parse.urlsplit(adresse).path)
        racine = JEU if p.startswith("/Pages/") else ICI
        cible = (racine / p.lstrip("/")).resolve()
        if racine not in cible.parents and cible != racine:
            return str(ICI / "interdit")
        return str(cible)
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()
    def log_message(self, *a):
        if len(a) > 2 and str(a[2]).startswith(("4", "5")):
            sys.stderr.write("%s\n" % (a[0] % a[1:]))
if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8960
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Page).serve_forever()
