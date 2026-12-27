"""superpose les contours de mon modele (vert) sur l'image de la video. python sup_ext.py <dossier> <image> <sortie> [x0 y0 x1 y1 zoom]"""
import sys
from PIL import Image, ImageFilter
D, n, s = sys.argv[1:4]; v = Image.open("video/%s.jpg" % n).convert("RGB"); m = Image.open("%s/m_%s.png" % (D, n)).convert("RGB"); v = v.crop((0, 0, m.width, m.height)).point(lambda x: min(255, int(255 * (x / 255) ** .7)))
g = m.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda x: 255 if x > 26 else 0); t = v.copy(); t.paste((0, 255, 60), mask=g)
L = [v, t, m]
if len(sys.argv) > 7: b = tuple(map(int, sys.argv[4:8])); z = float(sys.argv[8]) if len(sys.argv) > 8 else 1.0; L = [q.crop(b).resize((int((b[2] - b[0]) * z), int((b[3] - b[1]) * z)), Image.LANCZOS) for q in L]
o = Image.new("RGB", (sum(q.width for q in L[1:]) + 6, L[0].height), "white"); x = 0
for q in L[1:]: o.paste(q, (x, 0)); x += q.width + 6
o.save(s, quality=91); print(s, o.size)
