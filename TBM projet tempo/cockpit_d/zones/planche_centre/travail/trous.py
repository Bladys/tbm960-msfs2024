# -*- coding: utf-8 -*-
"""trous.py : ma zone avec toutes ses voisines (surfaces de coque et derniers releves des autres zones, lecture seule), faces de dos non dessinees comme dans le jeu, fond magenta : tout magenta dans la planche est un trou."""
import sys, json, types, inspect, numpy as np
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src"]
ARG = sys.argv[1:]; sys.argv = ["x"]
import essai as ES, construit as CN
s = inspect.getsource(ES.rend).replace("def rend(", "def rend2("); assert "(.62, .64, .66)" in s; exec(s.replace("(.62, .64, .66)", "(1, 0, 1)"), ES.__dict__)
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/"; z = np.load(D + "coque/travail/nappes.npz"); I = json.loads(z["info"].tobytes().decode()); L = []
def obj(nom, V, F, teinte):
    ES.MA.F["t_" + nom] = (teinte,) + tuple(ES.MA.F["noir_mat"][1:]); L.append(ES.Obj(nom, types.SimpleNamespace(v=np.asarray(V, float), f=[tuple(int(i) for i in dict.fromkeys(f)) for f in F], m=["t_" + nom] * len(F), uv=None), np.eye(4), "VOISIN"))
G = {}
for k, n in enumerate(I):
    if "%d_b_v" % k in z.files and not n["noeud"].startswith(("DIV_", "SUP_", "COQ_ARR")): v, q = z["%d_b_v" % k], z["%d_b_q" % k]; G.setdefault("coque", []).append((v, q.tolist()))
x = np.load(D + "coque/travail/voisins.npz", allow_pickle=True)
for n in ("planche_cotes", "volants", "console"): G[n] = [(x[n + "|v"], x[n + "|t"].tolist())]
T = {"coque": (150, 135, 110), "planche_cotes": (70, 90, 120), "volants": (60, 60, 64), "console": (80, 100, 80)}
for n, S in G.items():
    v, f, b = [], [], 0
    for a, q in S: v.append(a); f += [[i + b for i in g] for g in q]; b += len(a)
    v = np.concatenate(v).astype(float); f = [g for g in f if v[g][:, 2].max() > -136 and v[g][:, 1].max() > -2]
    if n != "volants" or "volants" in ARG: obj(n, v, f, T[n])
CN.HAUTES = False; CN.construit(); L += [o for o in ES.OBJ if o.ou == "BAS" and ES.noir(o)]
VUES = {"pilote": ((11.4, 25.2, -135), (2.0, 15.0, -113), 78), "bas": ((11.4, 22.0, -133), (4.0, 16.0, -113), 78), "milieu": ((0, 24.5, -138), (0, 15.5, -113), 80), "gauche": ((11.4, 25.2, -132), (16.5, 16.0, -113), 40), "droite": ((-11.4, 25.2, -132), (-16.5, 16.0, -113), 40)}
for n, (o, c, a) in VUES.items():
    if [q for q in ARG if q in VUES] and n not in ARG: continue
    ES.rend2(L, o, c, a, ES.ICI + "../travail/images/trou_%s.jpg" % n, taille=(1280, 720), sur=1, dos=False)
