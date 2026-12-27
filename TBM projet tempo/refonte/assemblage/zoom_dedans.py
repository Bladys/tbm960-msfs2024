# -*- coding: utf-8 -*-
"""trous vus de l'interieur, avion complet avec cockpit detaille : <dossier model>"""
import sys, os, numpy as np
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; D = sys.argv[1]; Q = sys.argv[2].split(","); sys.path.insert(0, T + "refonte/exterieur/travail"); sys.argv = sys.argv[:1]
from rendu import Scene, regarde
from collections import Counter
from PIL import Image
V = dict(oeil_av=((.29, .64, -3.43), (.2, .2, -2.4), 1.5), oeil_porte=((.29, .64, -3.43), (.75, .2, -3.1), 1.5), oeil_haut=((.29, .64, -3.43), (.4, 1.2, -3.0), 1.5), oeil_ar=((.1, .55, -3.3), (0, .3, -5.5), 1.4), copi=((-.29, .64, -3.43), (-.75, .2, -3.1), 1.5), pieds=((.29, .5, -3.4), (.25, -.3, -2.5), 1.4), cab_av=((-.3, .45, -5.8), (0, .2, -3.4), 1.4), cab_ar=((.3, .45, -4.6), (0, .2, -7.4), 1.4), cab_g=((-.3, .45, -5.8), (.9, .2, -6.0), 1.4), cab_d=((.3, .45, -5.8), (-.9, .2, -5.6), 1.4), plancher=((0, .55, -5.4), (0, -.5, -6.2), 1.4), pb=((3.2, .9, -3.6), (.4, .35, -3.0), .45))
S = Scene(["FUSELAGE", "EMPENNAGE", "PORTES", "CABINE", "CAPOT", "COCKPIT", "AILE_GAUCHE", "AILE_DROITE"], {}, livree=None, niveau=0, dossier=D); g = S.C == 0; D2 = np.array([p["deux"] for p in S.pieces]); W, H = 900, 640
for n in Q:
    o, v, c = V[n]; K = regarde(o, v, c); I, z = S.lance(g, K, W, H, deux=True)[:2]; J, y = S.lance(g, K, W, H)[:2]; o_ = np.asarray(o, float); m = I >= 0; dos = np.zeros(I.shape, bool); i = I[m]; w = S.P[i].mean(1) - o_; dos[m] = ((w * S.G[i]).sum(1) > 1e-4) & ~D2[S.M[i]]
    trou = dos & ((J < 0) | (y > z + .12)); N = np.zeros((H, W, 3)); j = J >= 0; q = S.G[J[j]]; q = q / np.linalg.norm(q, axis=1, keepdims=True); N[j] = (90 + 130 * np.abs(q @ np.array([.55, .7, .45])))[:, None]; N[~j] = (70, 110, 170); N[trou] = N[trou] * .3 + np.array([255, 0, 0]) * .7
    Image.fromarray(N.clip(0, 255).astype(np.uint8)).save(T + "refonte/assemblage/images_jours/dedans_%s.png" % n); print(n, "px", int(trou.sum()), "dont ciel", int((trou & (J < 0)).sum()), Counter(S.pieces[k]["noeud"] for k in S.M[I[trou]]).most_common(4), flush=True)
