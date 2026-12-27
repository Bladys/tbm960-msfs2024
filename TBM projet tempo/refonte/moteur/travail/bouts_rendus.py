# -*- coding: utf-8 -*-
"""Gros plan de chaque bout libre depuis la place ou on le voit le mieux. bouts_rendus.py <planche> <demi-cadre en pouces> no:bout ..."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle
from vus import vues, cam
B = {(b["no"], b["bout"]): b for b in pickle.load(open(TR + "bouts_libres.pkl", "rb"))}; W = vues(); S = ensemble(3.33, 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE")); R = []
for q in sys.argv[3:]:
    n, i = [int(x) for x in q.split(":")]; b = B[(n, 0 if i == 0 else 1)]; c = b["c"] * IN; o = cam(*W[b["vue"] if b["vue"] >= 0 else 28])[0]; d = np.linalg.norm(o - c); im, Q, X = rend(S, regarde(o, c, float(sys.argv[2]) * IN / d), 520, 460, None, soleil=(.6 * np.sign(o[0]), .7, .3)); f = Image.fromarray(np.asarray(im)) if not isinstance(im, Image.Image) else im; D = ImageDraw.Draw(f); r = b["r"] / float(sys.argv[2]) * 230 * 1.35; D.ellipse((260 - r, 230 - r, 260 + r, 230 + r), outline=(255, 0, 60), width=2); R.append(legende(f, "n%d %s %s" % (n, b["piece"][:20], "debut" if i == 0 else "fin"))); print(n, i, flush=True)
k = 3; h = [R[i:i + k] for i in range(0, len(R), k)]; P = Image.new("RGB", (520 * k, R[0].height * len(h)), (0, 0, 0))
for j, l in enumerate(h):
    for i, a in enumerate(l): P.paste(a, (520 * i, R[0].height * j))
P.save(TR + sys.argv[1]); print(P.size)
