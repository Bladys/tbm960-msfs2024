# -*- coding: utf-8 -*-
from commun import *
from PIL import Image, ImageDraw
A, B, ang = F.AXES["PORTE_PILOTE"]; M = F.matrice(A, B, ang)
k, C = F.panneau("pilote"); C = T.serre(C, .4, .4); kv, Cv = F.trou("vitre_pilote"); Cv = T.serre(Cv, .4, .4)
def trace(D, vue, P, coul, ferme=True, l=2):
    q = proj(vue, P); q = [tuple(x) for x in q]; D.line(q + (q[:1] if ferme else []), fill=coul, width=l)
for vue in ("ho_pilote", "dh_pilote"):
    im = Image.open(W + "/fuselage/vues_fus/%s.jpg" % vue).convert("RGB"); D = ImageDraw.Draw(im)
    trace(D, vue, k.point(C), (0, 120, 255)); trace(D, vue, k.point(C, -1.35), (0, 80, 160), l=1)
    for d, c in ((0, (255, 0, 0)), (-1.0, (255, 160, 0)), (-2.0, (255, 255, 0)), (-2.6, (0, 255, 0))):
        trace(D, vue, F.applique(M, k.point(C, d)), c, l=2 if d in (0, -2.6) else 1)
    trace(D, vue, F.applique(M, kv.point(Cv)), (255, 0, 255), l=1)
    im.save(T0 + "vues/proj_%s.jpg" % vue, quality=92); print(im.size)
