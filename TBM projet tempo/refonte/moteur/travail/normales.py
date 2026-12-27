import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from pbr import *
import pickle
S = charge_pbr(["MOTEUR"], {}); Z = pickle.load(open(TR + "rattache.pkl", "rb")); inv = {q[0]: q for q in pickle.load(open(TR + "inventaire_tubes.pkl", "rb"))}; j_ = {}; R = {}
for s in S:
    if s["N"] is None: print(s["noeud"], "sans normales"); continue
    G = np.cross(s["V"][:, 1] - s["V"][:, 0], s["V"][:, 2] - s["V"][:, 0]); G /= np.linalg.norm(G, axis=1, keepdims=True) + 1e-20; a = np.degrees(np.arccos(np.clip((s["N"] * G[:, None]).sum(2), -1, 1))); print("%-26s %-14s ecart normale/face : median %.1f deg, >60 deg %.1f %%, parfaitement plates %.0f %%" % (s["noeud"], s["mat"][7:], np.median(a), 100 * (a.max(1) > 60).mean(), 100 * (a.max(1) < .5).mean()))
    j = j_.get(s["noeud"], 0); j_[s["noeud"]] = j + 1; r = Z["r"].get(s["noeud"])
    if r is None or len(r) <= j or len(r[j]["tid"]) != len(a): continue
    for t in np.unique(r[j]["tid"]):
        if t >= 0: R.setdefault(int(t), []).append(a[r[j]["tid"] == t].ravel())
print("tubes : ecart median attendu si lisse = 180/n")
for t in (130, 131, 132, 113, 114, 159, 163, 170, 208, 90, 160, 162, 180, 218): a = np.concatenate(R[t]); q = inv[t]; print(t, q[2], "cotes", q[4], "attendu %.1f" % (180 / max(q[4], 1)), "mesure median %.1f, 90e centile %.1f" % (np.median(a), np.percentile(a, 90)))
