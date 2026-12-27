"""photo / contour du rendu / rendu pour ho et dh agrandies : python cmpod.py suffixe x0 y0 x1 y1 hauteur sortie [ho|dh]"""
import sys
from PIL import Image, ImageFilter
from commun import ZOOM, W
V = W + "/fuselage/travail/porte_pilote/vues/"; suf = sys.argv[1].strip("-"); H = int(sys.argv[6]); o = []
for z in (sys.argv[8:] or ["ho", "dh"]):
    r = Image.open(V + "v%s%s.png" % (z, suf)).convert("RGB"); p = Image.open(ZOOM[z][1]).convert("RGB").crop((0, 0, *r.size)); b = [float(v) for v in sys.argv[2:6]]; b = (int(b[0] * r.width), int(b[1] * r.height), int(b[2] * r.width), int(b[3] * r.height)); g = r.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda x: 255 if x > 14 else 0); t = p.copy(); t.paste((0, 255, 60), mask=g)
    for q in (p, t, r): q = q.crop(b); k = H / q.height; o.append(q.resize((int(q.width * k), H), 3))
im = Image.new("RGB", (sum(q.width for q in o) + 6 * (len(o) - 1), H), "red"); x = 0
for q in o: im.paste(q, (x, 0)); x += q.width + 6
im.save(V + sys.argv[7], quality=92); print(im.size)
