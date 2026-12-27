"""Serveur local de nos pages d'essai, port 8970, ouvert a cette machine seulement. Il interdit au navigateur de garder les fichiers en memoire :
sans cela, Edge rejoue une ancienne version de la page ou des greffons et les essais ne prouvent rien."""
import functools, http.server
D = 'H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000'
class Page(http.server.SimpleHTTPRequestHandler):
    def end_headers(self): self.send_header('Cache-Control', 'no-store, max-age=0'); super().end_headers()
    def send_head(self):
        if 'If-Modified-Since' in self.headers: del self.headers['If-Modified-Since']
        return super().send_head()
    def log_message(self, *a): pass
class Serveur(http.server.ThreadingHTTPServer): request_queue_size = 128        # cinq par defaut : une page qui demande dix fichiers d'un coup en perdait un de temps en temps
Serveur(('127.0.0.1', 8970), functools.partial(Page, directory=D)).serve_forever()
