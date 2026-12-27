# -*- coding: utf-8 -*-
"""Pixels vus pres de quelques bouts douteux (60 vues, 1600 x 1200) et rendu de la meilleure vue, recadre, bout marque en rose."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle
from vus import vues
Q = [(170, 0), (173, 0), (176, 0), (168, 1), (153, 1), (163, 1), (166, 1), (179, 0), (169, 0), (131, 0), (131, 1), (122, 0), (123, 0), (199, 1), (200, 1)]
G = pickle.load(open(TR + "sources.pkl", "rb")); N = {t["no"]: t for n in G for t in G[n]["tubes"]}
S = ensemble(3.33, 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE")); n = [len(s["V"]) for s in S]; deb = np.cumsum([0] + n); Z = pickle.load(open(TR + "rattache.pkl", "rb")); tid = np.full(deb[-1], -1); W = vues(); j_ = {}
for i, s in enumerate(S):
    if s["module"] == "MOTEUR": j = j_.get(s["noeud"], 0); j_[s["noeud"]] = j + 1; tid[deb[i]:deb[i + 1]] = Z["r"][s["noeud"]][j]["tid"]
tri = np.concatenate([s["V"] for s in S]) / IN; vu = np.zeros((60, deb[-1]), np.int32)
for i in range(60): u = np.load(TR + "vus_%02d.npz" % i); vu[i, u["k"]] = u["n"]
for no, b in Q:
    t = N[no]; c = t["P"][0 if b == 0 else -1]; r = float(t["r"][0 if b == 0 else -1]); k = np.nonzero(tid == no)[0]; d = np.linalg.norm(tri[k] - c, axis=2).min(1); k = k[d < r + .45]; p = vu[:, k].sum(1) if len(k) else np.zeros(60)
    print("n%d %s (%.2f %.2f s%.2f) tri %d max %d px, %d vues sur 60 > 25 px, meilleure %d %s" % (no, "debut" if b == 0 else "fin", c[0], c[1], -3.85 - c[2], len(k), p.max(), (p > 25).sum(), p.argmax(), W[int(p.argmax())]), flush=True)
