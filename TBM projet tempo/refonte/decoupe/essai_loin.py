# -*- coding: utf-8 -*-
"""Essai : triangles du niveau 0 vus de plus de 7 m, portes fermees, ouvertes, a moitie. Ecrit travail/loin.npy (pixels par triangle de geo.npz)."""
import sys, os, json, time
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, "..", "avion", "src")); sys.path.insert(0, os.path.join(ICI, "..", "avion", "src", "fuselage")); sys.path.insert(0, ICI); sys.dont_write_bytecode = True
import numpy as np, reduction as R, vues as VU, articulation_fus as AF
from modules_essai import module
D = os.path.join(ICI, "travail"); g = np.load(D + "/geo.npz"); P, C, Q, vu, noms = [g[k] for k in ("P", "C", "Q", "vu", "noms")]; I = json.load(open(D + "/inventaire.json", encoding="utf-8")); PI = I["pieces"]; at = np.array([PI[n]["props"]["atlas"] for n in noms]); os_ = np.array([PI[n]["props"]["os"] for n in noms]); IN = .0254
sol = np.array([n.startswith("GPU_CABLE") for n in noms]); s = vu & ~sol[Q]; C, Q = C[s], Q[s]; X0 = P[C].astype(float); drap = np.where(np.isin(at[Q], list("VIJ")), 2, 0).astype(np.uint8); N = int(sys.argv[1]) if len(sys.argv) > 1 else 200; tot = np.zeros(len(C), np.int64); t0 = time.time()
ETATS = [{}, dict(cabine=1., pilote=1., soute=1., gpu=1., issue=1., oxygene=1.), dict(cabine=.5, pilote=.5, soute=.5, gpu=.5, issue=.5, direction=20., profondeur=-8., tab_dir=9., tab_prof=-12.), dict(cabine=1., pilote=1., direction=-20., profondeur=20.)]
PAR = []
for k, e in enumerate(ETATS):
    M = AF.etat(**e); X = X0.copy()
    for g_ in np.unique(os_[Q]): i = os_[Q] == g_; X[i] = (X0[i] / IN @ M[g_][:3, :3].T + M[g_][:3, 3]) * IN
    v_ = np.zeros(len(C), np.int64)
    for but in range(2):                                                        # moitie des vues sur tout l'avion, moitie sur la cabine et les portes
        m = np.ones(len(C), bool) if but == 0 else np.isin(np.array([module(n, I) for n in noms])[Q], ("PORTES", "CABINE")); v, t = VU.pixels(X, drap, VU.autour(X[m], N, 7.0, 30.0, 3.0, 10 * k + but), 512, 8, D); tot += v; v_ += v; print("etat %d, vues %d : %s ; %d triangles vus jusqu'ici, %.0f s" % (k, but, t, (tot > 0).sum(), time.time() - t0), flush=True)
    PAR.append(v_)
r = np.zeros((len(ETATS), len(s)), np.int64); r[:, s] = np.array(PAR); np.save(D + "/loin.npy", r); mo = np.array([module(n, I) for n in noms])
for m in ("FUSELAGE", "EMPENNAGE", "PORTES", "CABINE"): i = (mo[Q] == m) & (drap == 0); print("%-10s %6d triangles vus de partout, de loin %6d (%.0f %%), au moins 3 pixels %6d" % (m, i.sum(), (tot[i] > 0).sum(), 100 * (tot[i] > 0).mean(), (tot[i] > 2).sum()))
