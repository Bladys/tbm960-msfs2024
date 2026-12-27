# -*- coding: utf-8 -*-
"""trajets.py : chaque piece mobile sur son vrai trajet, contre tout le reste. Ecrit le resultat ; rien ne doit se toucher."""
import json, sys, math, numpy as np
from heurts import *
P = lit(0); L = json.load(open(ICI_ + "sortie/mouvements.json", encoding="utf-8")); g = lambda n, ge: next(m for m in L if m["noeud"] == n and m["genre"] == ge)
FAUX = {("CON_001_TOILE", "CONSOLE_DOS")}            # rien : gardé pour memoire
R_ = {}
def essai(nom, etats, contre=None, sauf=()):
    """etats : liste de (etiquette, {noeud: [matrices]})"""
    pire = {}
    for t, E in etats:
        V = {k: (bouge(P[k][0], *W), P[k][1]) for k, W in E.items()}
        for k, (v, tr) in V.items():
            for q in (contre or P):
                if q in E or q in sauf or q not in P: continue
                w, tw, _ = P[q]
                if (w.min(0) > v.max(0)).any() or (w.max(0) < v.min(0)).any(): continue
                X = croise(v, tr, w, tw)
                if len(X): pire.setdefault(k + " / " + q, []).append((t, len(X), np.round(X.mean(0) / MM, 2).tolist()))
        ks = list(V)
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                X = croise(*V[ks[i]], *V[ks[j]])
                if len(X): pire.setdefault(ks[i] + " / " + ks[j], []).append((t, len(X), np.round(X.mean(0) / MM, 2).tolist()))
    R_[nom] = pire; print(nom, ":", "rien ne se touche (%d positions)" % len(etats) if not pire else {k: v[:4] for k, v in pire.items()}, flush=True)
m, mt = g("CON_001", "rotation"), g("CON_001_TOILE", "rotation"); T = {}
def man(d, **k):
    W = mvt(m, d); E = {"CON_001": [W], "CON_002": [W], "CON_003": [W], "CON_004": [W], "CON_001_TOILE": [mvt(mt, max(d, mt["positions"]["REV"]))]}
    for n, x in k.items(): E[n] = [mvt(g(n, "translation"), x), W]
    return E
essai("manette, 0 a 100 %", [("%.1f" % d, man(d)) for d in np.linspace(0, m["positions"]["MAX"], 9)])
essai("manette, gachette levee, ralenti a inversion", [("%.1f" % d, man(d, CON_002=6.)) for d in np.linspace(m["positions"]["REV"], 0, 9)])
essai("gachette", [("%.0f" % x, man(0, CON_002=x)) for x in (0, 2, 4, 6)]); essai("TO/GA et AT DISC", [("enfonces", man(0, CON_003=-1., CON_004=-1.5))])
r, t = g("CON_005", "rotation"), g("CON_005", "translation"); pts = t["suit"]["points"]; q = []
for (a, u), (b, v) in zip(pts[:-1], pts[1:]):
    for k in np.linspace(0, 1, 6): q.append((a + (b - a) * k, u + (v - u) * k))
essai("volets, le long de la grille", [("%.1f deg %.1f mm" % z, {"CON_005": [mvt(r, z[0]), mvt(t, z[1])]}) for z in q])
essai("volets et manette au maximum", [(p, dict(man(m["positions"]["MAX"]), CON_005=[mvt(r, r["positions"][p])])) for p in ("UP", "TO", "LDG")]); essai("volets et manette en inversion", [(p, dict(man(m["positions"]["REV"], CON_002=6.), CON_005=[mvt(r, r["positions"][p])])) for p in ("UP", "TO", "LDG")])
w = g("CON_006", "rotation"); essai("volant de profondeur", [("%d" % a, {"CON_006": [mvt(w, a)]}) for a in range(0, 20, 3)])
b = g("CON_007", "rotation"); essai("basculeur d'ailerons", [("%.1f" % a, {"CON_007": [mvt(b, a)]}) for a in (-5, -2.5, 0, 2.5, 5)])
e, c = g("CON_009", "rotation"), g("CON_008", "translation"); essai("garde GND FEATHER", [("%d" % a, {"CON_009": [mvt(e, a)], "CON_009_VERRE": [mvt(e, a)]}) for a in range(0, 96, 5)]); essai("garde ouverte et manette au maximum", [("%.1f" % d, dict(man(d), CON_009=[mvt(e, 95.)], CON_009_VERRE=[mvt(e, 95.)])) for d in np.linspace(0, m["positions"]["MAX"], 8)]); essai("poussoir GND FEATHER", [("%.1f" % x, {"CON_008": [mvt(c, x)]}) for x in (0, -.6, -1.2)])
s, o = g("CON_010", "rotation"), g("CON_010", "translation"); essai("selecteur", [("%d" % a, {"CON_010": [mvt(s, a)]}) for a in range(0, 238, 9)] + [("tire %d" % a, {"CON_010": [mvt(s, a), mvt(o, 6.)]}) for a in (114, 177, 237)])
h1, h2 = g("SOL_001", "rotation"), g("SOL_001", "translation"); hs = [("leve %d" % a, [mvt(h1, a)]) for a in (0, 1, 2, 4, 8, 12)] + [("glisse %d" % x, [mvt(h1, 12.), mvt(h2, x)]) for x in np.linspace(5, 272, 14)] + [("pose %d" % a, [mvt(h1, a), mvt(h2, 272.)]) for a in (8, 4, 0)]; essai("trappe du plancher", [(t_, {"SOL_001": W, "SOL_002": W}) for t_, W in hs])
s2 = g("SOL_002", "rotation"); essai("sangle", [("%d" % a, {"SOL_002": [mvt(s2, a)]}) for a in (0, 10, 20, 35)])
ouv = [mvt(h2, 272.)]; d3 = g("SOL_003", "translation"); essai("tirette de derivation, trappe ouverte", [("%d" % x, {"SOL_003": [mvt(d3, x)], "SOL_001": ouv, "SOL_002": ouv}) for x in (0, 8, 15, 22)]); d4 = g("SOL_004", "rotation"); essai("levier de pompe, trappe ouverte", [("%d" % a, {"SOL_004": [mvt(d4, a)], "SOL_001": ouv, "SOL_002": ouv}) for a in range(0, 69, 4)]); essai("levier de pompe, tirette levee", [("%d" % a, {"SOL_004": [mvt(d4, a)], "SOL_003": [mvt(d3, 22.)], "SOL_001": ouv, "SOL_002": ouv}) for a in range(0, 69, 4)])
json.dump(R_, open(ICI_ + "brouillon/trajets.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
