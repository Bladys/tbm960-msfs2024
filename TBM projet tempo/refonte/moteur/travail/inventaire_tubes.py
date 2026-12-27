# -*- coding: utf-8 -*-
"""Table de tous les tubes : source, dimensions, triangles dans le jeu, visibilite, etat des deux bouts."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle
G = pickle.load(open(TR + "sources.pkl", "rb")); Z = pickle.load(open(TR + "bilan_vus.pkl", "rb"))["tubes"]; A = {(b["no"], b["bout"]): b for b in pickle.load(open(TR + "bouts2.pkl", "rb"))}; B = {(b["no"], 0 if b["bout"] == 0 else 1): b for b in pickle.load(open(TR + "bouts.pkl", "rb"))}
tot = [0, 0, 0]; R = []
for n in G:
    for t in G[n]["tubes"]:
        P = t["P"]; L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); z = Z.get(t["no"], np.zeros(4)); e = []
        for i in (0, 1):
            a, b = A.get((t["no"], i)), B.get((t["no"], i)); e.append("?" if a is None else "VIDE" if a["gros"] is None and a["bagues"] == 0 else "bague" if a["gros"] is None else "vide" if b and b["dmin"] > .10 and b["face"] > .25 else "ok")
        R.append((t["no"], n, "%s:%d" % tuple(t["qui"][0][:2]), float(t["r"].max()), t["n"], L, P[0], P[-1], int(z[0]), int(z[1]), int(z[2]), int(z[3]), e)); tot[0] += 1; tot[1] += z[0]; tot[2] += z[2] + z[3] == 0
pickle.dump(R, open(TR + "inventaire_tubes.pkl", "wb")); print("tubes %d, triangles dans le jeu %d, jamais vus %d" % tuple(tot))
for q in R: print("%3d %-20s %-24s r%.2f %2dc L%5.1f (%.1f,%.1f,s%.1f)>(%.1f,%.1f,s%.1f) tri%5d/%5d g%6d d%6d  %s>%s %s" % (q[0], q[1][:20], q[2], q[3], q[4], q[5], q[6][0], q[6][1], -3.85 - q[6][2], q[7][0], q[7][1], -3.85 - q[7][2], q[8], q[9], q[10], q[11], q[12][0], q[12][1], "JAMAIS VU" if q[10] + q[11] == 0 else ""))
