# -*- coding: utf-8 -*-
"""Bouts libres : l'oeil les voit-il, portes ouvertes ? D'apres les 60 vues deja calculees (1600 x 1200, a 0,75-1,5 m) : pixels des triangles du tube situes a moins de r + 0,35 in du bout."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import pickle
from vus import vues
B = pickle.load(open(TR + "bouts.pkl", "rb")); lib = [b for b in B if (b["dmin"] > .10 and b["face"] > .25) or (b["part"] < .4 and b["face"] > .25)]
S = ensemble(3.33, 3.33, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN", "HELICE")); n = [len(s["V"]) for s in S]; deb = np.cumsum([0] + n); Z = pickle.load(open(TR + "rattache.pkl", "rb")); tid = np.full(deb[-1], -1); W = vues(); j_ = {}
for i, s in enumerate(S):
    if s["module"] == "MOTEUR": j = j_.get(s["noeud"], 0); j_[s["noeud"]] = j + 1; tid[deb[i]:deb[i + 1]] = Z["r"][s["noeud"]][j]["tid"]
tri = np.concatenate([s["V"] for s in S]) / IN; U = [np.load(TR + "vus_%02d.npz" % i) for i in range(60)]; vu = np.zeros((60, deb[-1]), np.int32)
for i, u in enumerate(U): vu[i, u["k"]] = u["n"]
for b in lib:
    k = np.nonzero(tid == b["no"])[0]; d = np.linalg.norm(tri[k] - b["c"], axis=2).min(1); k = k[d < b["r"] + .35]; b["ntri"] = len(k); p = vu[:, k].sum(1); b["px"] = int(p.max()) if len(k) else 0; b["vue"] = int(p.argmax()) if len(k) else -1; b["nvues"] = int((p > 25).sum())
pickle.dump(lib, open(TR + "bouts_libres.pkl", "wb"))
for b in sorted(lib, key=lambda b: -b["px"]): print("n%3d %-20s %-24s %-5s (%6.2f,%6.2f, s%6.2f) r %.2f jour %.2f/%.2f  | %3d tri au bout, max %4d px, %2d vues sur 60, meilleure %2d %s | voisin %s %s" % (b["no"], b["piece"], "%s:%d" % tuple(b["qui"][0][:2]), "debut" if b["bout"] == 0 else "fin", b["c"][0], b["c"][1], -3.85 - b["c"][2], b["r"], b["dmin"], b["dmed"], b["ntri"], b["px"], b["nvues"], b["vue"], W[b["vue"]] if b["vue"] >= 0 else "", b["voisin"], b["vfin"]))
