# -*- coding: utf-8 -*-
"""trace le contour de porte et ses retraits sur une photo calee, recadre et agrandit : baie.py vue x0,y0,x1,y1 k sortie e1:d1,e2:d2..."""
from commun import *
from PIL import Image, ImageDraw
vue = sys.argv[1]; x0, y0, x1, y1 = [float(v) for v in sys.argv[2].split(",")]; K = float(sys.argv[3]); L = [tuple(float(q) for q in s.split(":")) for s in sys.argv[5].split(",")]
im = Image.open(W + "/fuselage/vues_fus/%s.jpg" % vue).convert("RGB").crop((int(x0), int(y0), int(x1), int(y1))); im = im.resize((int(im.width * K), int(im.height * K)), Image.LANCZOS); D = ImageDraw.Draw(im); COUL = [(255, 0, 0), (0, 255, 0), (255, 255, 0), (0, 200, 255), (255, 0, 255), (255, 128, 0)]
for i, (e, d) in enumerate(L):
    k, C = F.contour("pilote", e); C = T.serre(C, .4, .4); q = (proj(vue, k.point(C, d)) - (int(x0), int(y0))) * K; q = [tuple(p) for p in q]; D.line(q + q[:1], fill=COUL[i % 6], width=1)
for x in range(int(x0) // 50 * 50 + 50, int(x1), 50): D.text(((x - x0) * K, 2), str(x), fill=(255, 0, 0))
for y in range(int(y0) // 50 * 50 + 50, int(y1), 50): D.text((2, (y - y0) * K), str(y), fill=(255, 0, 0))
im.save(T0 + "vues/" + sys.argv[4], quality=93); print(im.size)
