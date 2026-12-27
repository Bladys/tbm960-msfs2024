# -*- coding: utf-8 -*-
"""Courbure de la peau : angle tourne le long de la section et ecart d'une grille reglee, pour choisir les rangs du maillage (python du venv, sans Blender)."""
import os, sys
os.environ["FAMILLE"] = "aile"; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier", "commun")); import chemin
import numpy as np, cotes_aile as G
P = G.PEAU; lin = np.linspace
def v_de(f, x, face): return float(G.uv(float(x), float(f(x)), face)[0, 1])
for x in (35., 80., 130., 200., 228.):
    for face, f0, f1 in (("h", G.BOUDIN_H, G.LEVRE if x < 199 else G.AILERON_H), ("b", G.BOUDIN_B, G.LEVRE_B if x < 199 else G.AILERON_B0)):
        va, vb = v_de(f0, x, face), v_de(f1, x, face); v = lin(0, va, 400); N = P.normale(np.stack([np.full(400, -x), v], 1)); a = np.degrees(np.arccos(np.clip((N[1:] * N[:-1]).sum(1), -1, 1))); w = lin(va, vb, 800); N2 = P.normale(np.stack([np.full(800, -x), w], 1)); a2 = np.degrees(np.arccos(np.clip((N2[1:] * N2[:-1]).sum(1), -1, 1))); c = np.cumsum(a2)
        print("x %5.0f %s  boudin : %5.2f in, %5.1f deg ; peau : %5.1f in, %5.1f deg ; deg cumules a 5 10 20 30 50 70 85 %% : %s" % (x, face, abs(va), a.sum(), abs(vb - va), a2.sum(), np.round(np.interp([.05, .1, .2, .3, .5, .7, .85], lin(0, 1, 799), c), 1)))
# ecart entre la surface vraie et la corde en envergure, rang a fraction constante entre bord du boudin et levre
for face, f0, f1 in (("h", G.BOUDIN_H, G.LEVRE), ("b", G.BOUDIN_B, G.LEVRE_B)):
    for fr in (0, .1, .3, .6, .9):
        for x0, x1 in ((30, 110), (110, 198)):
            r = []
            for pas in (8, 14, 27):
                X = lin(x0, x1, int((x1 - x0) / pas) + 1); A = lambda x: f0(x) + fr * (f1(x) - f0(x)); xx = lin(x0, x1, 400); S = G.peau(xx, A(xx), face, 0); K = G.peau(X, A(X), face, 0); C = np.stack([np.interp(xx, X, K[:, i]) for i in range(3)], 1); n = G.norm(xx, A(xx), face); r.append(np.abs(((S - C) * n).sum(1)).max() * 25.4)
            nn = G.norm(np.array([x0, x1]), A(np.array([x0, x1])), face); print(face, fr, (x0, x1), "ecart mm pour un pas de 8, 14, 27 in :", np.round(r, 3), " angle entre les deux bouts %.2f deg" % np.degrees(np.arccos(nn[0] @ nn[1])))
