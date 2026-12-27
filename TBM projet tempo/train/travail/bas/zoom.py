# zoom.py sortie.jpg vue:x0,y0,x1,y1[:gamma] ... : photo | photo + contours du rendu | rendu, une ligne par demande (fractions du cadre de la vue)
import sys, json, os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
T = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; B = T + "travail/bas/"; vues = json.load(open(B + "vues_bas.json"))
L = []
for q in sys.argv[2:]:
    p = q.split(":"); v = p[0]; c = [float(x) for x in p[1].split(",")]; g = float(p[2]) if len(p) > 2 else 1.0; E = vues[v]
    ph = Image.open(T + E["fichier"]).convert("RGB") if "fichier" in E else None
    if ph is None: print(E); sys.exit()
    r = Image.open(B + "vues/r_%s.png" % v).convert("RGB").resize(ph.size, Image.LANCZOS)
    b = [int(c[0] * ph.width), int(c[1] * ph.height), int(c[2] * ph.width), int(c[3] * ph.height)]; a, d = ph.crop(b), r.crop(b); k = min(760 / a.width, 900 / a.height); s = (int(a.width * k), int(a.height * k))
    a, d = a.resize(s, Image.BICUBIC), d.resize(s, Image.BICUBIC)
    if g != 1: a = a.point([min(255, int(255 * (i / 255) ** g)) for i in range(256)] * 3)
    n = np.asarray(d.convert("L"), float); gy, gx = np.gradient(np.asarray(d.convert("L").filter(ImageFilter.GaussianBlur(1.2)), float)); m = np.hypot(gx, gy) > 7; o = np.asarray(a).copy(); o[m] = (0, 200, 60); o = Image.fromarray(o)
    W = Image.new("RGB", (s[0] * 3 + 20, s[1]), "white"); W.paste(a, (0, 0)); W.paste(o, (s[0] + 10, 0)); W.paste(d, (2 * s[0] + 20, 0)); L.append(W)
o = Image.new("RGB", (max(w.width for w in L), sum(w.height for w in L) + 10 * (len(L) - 1)), "white"); y = 0
for w in L: o.paste(w, (0, y)); y += w.height + 10
o.save(B + "vues/" + sys.argv[1], quality=90); print(o.size)
