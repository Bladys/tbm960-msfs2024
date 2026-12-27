# -*- coding: utf-8 -*-
from commun import *
from PIL import Image, ImageDraw
A, B, ang = F.AXES["PORTE_PILOTE"]
k, C = F.panneau("pilote"); C = T.serre(C, .4, .4)
z = sys.argv[1]; angs = [float(x) for x in sys.argv[2].split(",")]; ds = [float(x) for x in sys.argv[3].split(",")]; nom = sys.argv[4]
im = Image.open(ZOOM[z][1]).convert("RGB"); D = ImageDraw.Draw(im); COUL = [(255, 0, 0), (0, 255, 0), (255, 255, 0), (0, 200, 255), (255, 0, 255)]
for d in ds:
    P = k.point(C, d)
    for i, an in enumerate(angs):
        q = projz(z, F.applique(F.matrice(A, B, an), P)); q = [tuple(x) for x in q]; D.line(q + q[:1], fill=COUL[i], width=2 if d == ds[0] else 1)
im.save(T0 + "vues/" + nom + ".jpg", quality=92)
