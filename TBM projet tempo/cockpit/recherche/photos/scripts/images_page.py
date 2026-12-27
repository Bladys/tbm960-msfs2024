# Lit une page publique et liste les adresses d'images qu'elle contient.
# usage : images_page.py <fichier_html> [url_base]
import re, sys, html
from urllib.parse import urljoin
src = open(sys.argv[1], encoding="utf-8", errors="replace").read()
base = sys.argv[2] if len(sys.argv) > 2 else ""
src = html.unescape(src).replace("\\/", "/").replace("\\u002F", "/")
vus = []
for m in re.finditer(r'(?:https?:)?//[^\s"\'<>()\\,]+?\.(?:jpe?g|png|webp|avif)(?:\?[^\s"\'<>()\\,]*)?', src, re.I):
    u = m.group(0)
    if u.startswith("//"): u = "https:" + u
    if u not in vus: vus.append(u)
for m in re.finditer(r'(?:src|href|data-src|data-original|data-lazy|content|data-full|data-image)\s*=\s*["\']([^"\']+?\.(?:jpe?g|png|webp|avif)(?:\?[^"\']*)?)["\']', src, re.I):
    u = urljoin(base, m.group(1))
    if u not in vus: vus.append(u)
for u in vus: print(u)
