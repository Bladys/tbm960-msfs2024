# -*- coding: utf-8 -*-
"""python voir_atlas.py sortie.png largeur fichier1 fichier2 ... : planches cote a cote, reduites ; ou python voir_atlas.py coupe sortie.png fichier u0 v0 u1 v1 [largeur] : morceau a pleine resolution (u, v de 0 a 1)"""
import sys, os
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
P = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/"; MOI = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/trains_helice/"
def f(n):
    for d in ("texture.RAYSTUDIO_N530VX/", "texture/"):
        if os.path.exists(P + d + n): return P + d + n
    raise SystemExit("absent " + n)
if sys.argv[1] == "coupe":
    im = Image.open(f(sys.argv[3])).convert("RGB"); u0, v0, u1, v1 = map(float, sys.argv[4:8]); L, H = im.size; c = im.crop((int(u0 * L), int(v0 * H), int(u1 * L), int(v1 * H))); w = int(sys.argv[8]) if len(sys.argv) > 8 else c.size[0]; print(f(sys.argv[3]), im.size, "coupe", c.size); c = c.resize((w, round(c.size[1] * w / c.size[0])), Image.NEAREST if w > c.size[0] else Image.LANCZOS); c.save(MOI + sys.argv[2])
else:
    w = int(sys.argv[2]); I = [Image.open(f(n)).convert("RGB") for n in sys.argv[3:]]; I = [i.resize((w, round(i.size[1] * w / i.size[0])), Image.LANCZOS) for i in I]; o = Image.new("RGB", (sum(i.size[0] + 6 for i in I), max(i.size[1] for i in I)), (255, 0, 255)); x = 0
    for i in I: o.paste(i, (x, 0)); x += i.size[0] + 6
    o.save(MOI + sys.argv[1]); print(o.size)
