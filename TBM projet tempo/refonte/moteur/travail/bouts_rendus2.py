# -*- coding: utf-8 -*-
"""Gros plan de quelques bouts depuis une vue choisie. bouts_rendus2.py <planche> <demi-cadre in> no:bout:vue ..."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle
from vus import vues, cam
G = pickle.load(open(TR + "sources.pkl", "rb")); N = {t["no"]: t for n in G for t in G[n]["tubes"]}; W = vues(); S = ensemble(3.33, 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE")); R = []
for q in sys.argv[3:]:
    n, i, w = [int(x) for x in q.split(":")]; t = N[n]; c = t["P"][0 if i == 0 else -1] * IN; r = float(t["r"][0 if i == 0 else -1]); o = cam(*W[w])[0]; d = np.linalg.norm(o - c); im, Q, X = rend(S, regarde(o, c, float(sys.argv[2]) * IN / d), 640, 520, None, soleil=(.6 * np.sign(o[0]), .7, .3)); f = Image.fromarray(np.asarray(im)) if not isinstance(im, Image.Image) else im; D = ImageDraw.Draw(f); r = r / float(sys.argv[2]) * 260 * 1.35; D.ellipse((320 - r, 260 - r, 320 + r, 260 + r), outline=(255, 0, 60), width=2); R.append(legende(f, "n%d %s (vue %d)" % (n, "debut" if i == 0 else "fin", w))); print(n, i, flush=True)
k = 3; h = [R[i:i + k] for i in range(0, len(R), k)]; P = Image.new("RGB", (640 * k, R[0].height * len(h)), (0, 0, 0))
for j, l in enumerate(h):
    for i, a in enumerate(l): P.paste(a, (640 * i, R[0].height * j))
P.save(TR + sys.argv[1]); print(P.size)
