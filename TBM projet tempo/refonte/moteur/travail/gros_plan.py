# -*- coding: utf-8 -*-
"""gros_plan.py <planche.png> <colonnes> puis par vue : cote,azimut,site,distance_in:x,y,s:demi_cadre_in:legende (repere source en pouces)"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
S = ensemble(3.33, 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE")); R = []; k = int(sys.argv[2])
for q in sys.argv[3:]:
    a, b, h, t = q.split(":"); c, az, el, d = [float(x) for x in a.split(",")]; p = V(*[float(x) for x in b.split(",")]); x, e = np.radians(az), np.radians(el); o = p + np.array([c * np.cos(x) * np.cos(e), np.sin(e), np.sin(x) * np.cos(e)]) * d * IN
    im, Q, X = rend(S, regarde(o, p, float(h) / d), 640, 520, None, soleil=(.6 * c, .7, .3)); f = im if isinstance(im, Image.Image) else Image.fromarray(np.asarray(im)); R.append(legende(f, t)); print(t, "|", noms(S, Q, .01), flush=True)
L = [R[i:i + k] for i in range(0, len(R), k)]; P = Image.new("RGB", (640 * k, R[0].height * len(L)))
for j, l in enumerate(L):
    for i, a in enumerate(l): P.paste(a, (640 * i, R[0].height * j))
P.save(TR + sys.argv[1])
