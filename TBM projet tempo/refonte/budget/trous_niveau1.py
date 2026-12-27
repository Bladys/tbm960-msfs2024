# -*- coding: utf-8 -*-
"""Pixels ou le niveau 1 montre le ciel ou une piece plus lointaine (trou) alors que le niveau 0 montre l'avion. Camera : l'oeil de la photo de la personne (13 m), tournee vers une zone.
Usage : trous_niveau1.py <etat> <zone> <niveau>   puis   trous_niveau1.py <etat> <zone> bilan"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/budget")
from compare_niveaux import *
import collections, time
Z = dict(porte_cabine=((.8, .30, -5.15), 620, 760), porte_pilote=((.75, .25, -2.75), 620, 520), queue=((.0, .8, -9.0), 1000, 900), nez=((.3, -.1, -1.4), 900, 620), milieu=((.7, .2, -6.6), 900, 620))
etat, zone, quoi = sys.argv[1:4]; vise, L, H = Z[zone]; F = 1834. * 1.5; t0 = time.time(); TR = MOI + "travail/"
mods = dict(porte_pilote=["FUSELAGE", "COCKPIT"], porte_cabine=["FUSELAGE", "AILE_GAUCHE"], queue=["FUSELAGE"], nez=["FUSELAGE", "CAPOT"], milieu=["FUSELAGE"])[zone]
if quoi != "bilan":
    n = int(quoi); S = [s for s in charge(mods, dict(ouvert=OUVERT, ferme=FERME)[etat], niveau=n) if not s["noeud"].startswith(("IMMAT", "GPU_CABLE", "CABLE_PP"))]
    im, Q, X = rend(S, regarde(tuple(p[:3]), vise, H / 2 / F), L, H, None, soleil=(.62, .70, .36)); np.savez_compressed(TR + "n%d_%s_%s.npz" % (n, etat, zone), A=np.asarray(im), Q=Q, d=X[..., 3], noms=np.array(["%s/%s" % (s["module"], s["noeud"]) for s in S] + ["CIEL"])); print(zone, etat, n, round(time.time() - t0, 1), "s")
else:
    a, b = [np.load(TR + "n%d_%s_%s.npz" % (n, etat, zone)) for n in (0, 1)]; av = (a["Q"] >= 0) & (np.char.startswith(a["noms"], "FUSELAGE")[a["Q"]]); ciel = av & (b["Q"] < 0); creux = av & (b["Q"] >= 0) & (b["d"] > a["d"] + .03); bosse = av & (b["Q"] >= 0) & (b["d"] < a["d"] - .03)
    print(zone, etat, "pixels du fuselage", av.sum(), "ciel", ciel.sum(), "creux", creux.sum(), "devant", bosse.sum(), "soit %.2f %%" % (100 * (ciel | creux | bosse).sum() / av.sum())); print("   ", collections.Counter(a["noms"][a["Q"][ciel | creux]].tolist()).most_common(12))
    G = (b["A"].astype(float) * .5 + 118).clip(0, 255).astype(np.uint8); G[ciel] = (255, 0, 0); G[creux] = (255, 140, 0); G[bosse] = (0, 110, 255); o = np.concatenate([a["A"], np.full((H, 12, 3), 255, np.uint8), b["A"], np.full((H, 12, 3), 255, np.uint8), G], 1); Image.fromarray(o).save(MOI + "trous_%s_%s.png" % (zone, etat)); print(o.shape)
