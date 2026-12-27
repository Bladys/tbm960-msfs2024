# -*- coding: utf-8 -*-
"""Triangles affiches autour de l'avion : aujourd'hui et avec la refonte, pour les trois reglages d'objets. Cameras de 1,5 a 40 m, champ de 42,9 degres (celui de la photo), modules hors champ ecartes par leur sphere."""
import json, os, sys, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from mesure_modeles import courbe
N = json.load(open(ICI + "/niveaux.json", encoding="utf-8")); F, H, W = 1834., 1440., 2560.
auj = {}
for k, r in N.items():
    a, b = np.array(r[-1]["boite"][0]), np.array(r[-1]["boite"][1]); auj[k[7:]] = dict(c=(a + b) / 2, R=np.linalg.norm(b - a) / 2, n=[(x["tri"], x["som"], x["minSize"]) for x in r])
def vise(c, R, t, m0, ratio=.75):               # niveaux vises : 100, 45, 16, 5, 1.5 % ; m0 = plus petit minSize ecrit au niveau 0 (sinon la courbe decide)
    q = (1, .45, .16, .05, .015); return dict(c=np.array(c, float), R=R, n=[(t * f, t * f * ratio, m) for f, m in zip(q, (m0, 20, 7, 2.5, 0))])
ref = {k: dict(v) for k, v in auj.items()}; del ref["FUSELAGE"]; ref["TABLETTE"] = dict(auj["TABLETTE"])
ref.update(FUSELAGE=vise(auj["FUSELAGE"]["c"], 5.24, 115000, 25), EMPENNAGE=vise((0, 1., -8.6), 3.4, 65000, 25), PORTES=vise((.6, .3, -4.6), 3., 175000, 25), CABINE=vise((0, .2, -5.3), 1.9, 170000, 25), MOTEUR=vise(auj["MOTEUR"]["c"], auj["MOTEUR"]["R"], 225000, 80), CAPOT=vise(auj["CAPOT"]["c"], auj["CAPOT"]["R"], 85000, 25), HELICE=vise(auj["HELICE"]["c"], auj["HELICE"]["R"], 65000, 25), GROUPE_PARC=vise(auj["GROUPE_PARC"]["c"], auj["GROUPE_PARC"]["R"], 50000, 40),
    TRAIN=vise(auj["TRAIN"]["c"], auj["TRAIN"]["R"], 126000, 60), TRAIN_GAUCHE=vise(auj["TRAIN_GAUCHE"]["c"], auj["TRAIN_GAUCHE"]["R"], 57000, 45), TRAIN_DROIT=vise(auj["TRAIN_DROIT"]["c"], auj["TRAIN_DROIT"]["R"], 57000, 45), AILE_GAUCHE=vise(auj["AILE_GAUCHE"]["c"], auj["AILE_GAUCHE"]["R"], 100000, 70), AILE_DROITE=vise(auj["AILE_DROITE"]["c"], auj["AILE_DROITE"]["R"], 100000, 70), **{k: vise(auj[k]["c"], auj[k]["R"], 4000, 20) for k in ("CALES_AVANT", "CALES_GAUCHE", "CALES_DROITE")})
rng = np.random.default_rng(3); P = []
for _ in range(9000):
    a = rng.uniform(0, 2 * np.pi); d = np.exp(rng.uniform(np.log(1.5), np.log(40))); z = rng.uniform(-10, 0); o = np.array([np.cos(a), 0, np.sin(a)]) * (d + .8 + 5.5 * abs(np.cos(a)) * 0) + (0, rng.uniform(-1, 3), z); v = np.array([rng.uniform(-3, 3), rng.uniform(-.8, 1.2), rng.uniform(-10, 0)]); P.append((o, v))
def compte(M, i, sans, o, v):
    a = v - o; a /= np.linalg.norm(a); t = 0; hx, hy = np.arctan(W / 2 / F), np.arctan(H / 2 / F); hd = np.hypot(hx, hy)
    for k, m in M.items():
        if k in sans: continue
        w = m["c"] - o; d = np.linalg.norm(w)
        if d > m["R"] and np.arccos(np.clip(w @ a / d, -1, 1)) > hd + np.arcsin(m["R"] / d): continue
        s = 1e9 if d <= m["R"] else 100 * np.tan(np.arcsin(m["R"] / d)) * F * 2 / H; n = m["n"]; deb = 1 if k == "COCKPIT" else 0
        for q in range(deb, len(n)):
            if q == len(n) - 1 or s >= max(n[q][2], courbe(n[q][1], i)): t += n[q][0]; break
    return t
for nom, sans in (("capot ferme, sans groupe ni cales", ("MOTEUR", "GROUPE_PARC", "CALES_AVANT", "CALES_GAUCHE", "CALES_DROITE", "CALES_ZONES")), ("tout ouvert, groupe et cales poses", ())):
    for i, r in enumerate(("Ultra", "High", "Medium")):
        L = [np.array([compte(M, i, sans, o, v) for o, v in P]) / 1e6 for M in (auj, ref)]; print("%-36s %-6s aujourd'hui : pire %.2f M, mediane %.2f M | refonte : pire %.2f M, mediane %.2f M, vues au-dessus de 1,5 M : %.1f %% (aujourd'hui %.1f %%)" % (nom, r, L[0].max(), np.median(L[0]), L[1].max(), np.median(L[1]), 100 * (L[1] > 1.5).mean(), 100 * (L[0] > 1.5).mean()), flush=True)
