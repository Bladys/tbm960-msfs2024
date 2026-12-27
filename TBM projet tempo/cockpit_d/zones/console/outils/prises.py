# -*- coding: utf-8 -*-
"""prises.py : zones de clic proposees a `comportements` pour les commandes du pylone. Un pave par commande (axes du modele, metres, depuis l'origine du noeud au repos), porte par le noeud, donc anime avec lui.
Controle hors jeu : de plusieurs yeux, dans chaque position utile, le rayon vers chaque point VISIBLE d'une commande doit entrer d'abord dans le pave de cette commande (regle mesuree dans le jeu : la souris prend la boite, pas les faces).
    python prises.py            controle et ecrit brouillon/prises_console.json"""
import json, sys, itertools, numpy as np
from heurts import *
P = lit(0); L = json.load(open(ICI_ + "sortie/mouvements.json", encoding="utf-8")); g = lambda n, ge: next(m for m in L if m["noeud"] == n and m["genre"] == ge)
ORI = {}; A_ = np.load(ICI_ + "brouillon/pieces_0.npz"); 
for k, par, _ in json.loads(bytes(A_["__j"]).decode()): ORI[k] = A_[k + "|M"][:3, 3] * MM
ORI.update({k: np.array([0.0, -1.24, -120.03]) * MM for k in ("CON_001", "CON_002")})
# ---- paves proposes : nom -> (noeud qui le porte, mini, maxi), en mm depuis l'origine de ce noeud, axes du modele (x gauche, y haut, z vers le nez). « fixe » : pave immobile, donne depuis l'origine du modele
_m = lambda k, lo, hi: (k, tuple(np.array(lo, float) + ORI["CON_001"] - ORI[k]), tuple(np.array(hi, float) + ORI["CON_001"] - ORI[k]))          # donne depuis l'axe de la manette
PAVES = {
    "CON_001": ("CON_001", (-50, 142, -49), (27, 188, -25)), "CON_001|2": ("CON_001", (-20, 138, -71), (27, 181, -36)),              # boule, en deux paves : ils laissent libres les bouts ou sont TO/GA, AT DISC, et la vue vers les volets
    "CON_002": ("CON_002", (-19, 121, -35), (19, 137, -4)),
    "CON_003": _m("CON_003", (26, 154, -37), (35.5, 172, -18)), "CON_004": _m("CON_004", (-27, 181, -25), (-4, 189, -10)),            # TO/GA : le bouton ; AT DISC : les mots, sur la crete (de sa place, le pilote ne voit pas le bouton)
    "CON_005": ("CON_005", (-11, 112, -10), (11, 156, 3)), "CON_005|2": ("fixe", (-82, 46, -3104), (-48, 60, -3044)),                 # palette ; et la porte avec ses mots UP, TO, LDG, FLAPS
    "CON_006": ("fixe", (82.5, 50, -3068), (94.7, 94, -2937)),                                                                         # volant : seulement l'arc qui depasse ; fixe, car le volant tourne sans fin
    "CON_007": ("CON_007", (-22.5, 55, -19.5), (22.5, 72, -1)), "CON_008": ("CON_008", (-9, -9.7, -5.1), (9, 5.5, 7.3)), "CON_009": ("CON_009", (-11.5, -19.6, -16.4), (11.5, 3, -4)), "CON_010": ("CON_010", (-40, -41, -8), (40, 40, 13.5)),
    "SOL_001": ("SOL_001", (-51.3, -4.6, -265.1), (51.3, .5, 0)), "SOL_002": ("SOL_002", (-20.5, -.5, -121), (20.5, 8, 0)), "SOL_003": ("SOL_003", (-14.5, -6, -14.5), (14.5, 18.5, 14.5)), "SOL_004": ("SOL_004", (-13, -9.5, -204), (13, 29.5, 1))}
def yeux(c):
    """memes places que l'outil de comportements : les deux yeux, et deux vues a 35 cm de la piece"""
    V = {"pilote": np.array([320., 566., -3620.]), "droite": np.array([-320., 566., -3620.])}
    for k, but in (("pres, vers le pilote", (320., 566., -3620.)), ("pres, vers le milieu", (0., 420., -3620.))): d = np.array(but) - c; V[k] = c + 350. * d / np.linalg.norm(d)
    return V
def perce(T, o, d):
    A, E1, E2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; S = o - A; Q = np.cross(S, E1); eq = (E2 * Q).sum(1); R = np.full((len(d), len(T)), np.inf); pp = np.cross(d[:, None, :], E2[None]); det = (E1[None] * pp).sum(2); ok = np.abs(det) > 1e-9; inv = np.where(ok, 1 / np.where(ok, det, 1), 0); u = (S[None] * pp).sum(2) * inv; w = (d @ Q.T) * inv; t = eq[None] * inv; m = ok & (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6) & (t > 1e-2); R[m] = t[m]; return R
def entre(M, lo, hi, o, d):
    """entree du rayon dans le pave [lo, hi] (repere H, mm, au repos) deplace par M"""
    I = np.linalg.inv(M); oo = I[:3, :3] @ o + I[:3, 3]; dd = d @ I[:3, :3].T; dd = np.where(np.abs(dd) < 1e-12, 1e-12, dd); a, b = (lo - oo) / dd, (hi - oo) / dd; e, s = np.minimum(a, b).max(1), np.maximum(a, b).min(1); return np.where((e <= s) & (s > 0), np.maximum(e, 0), np.inf)
def etat(d=0., vol="UP", **k):
    """matrices de chaque noeud mobile"""
    m, mt = g("CON_001", "rotation"), g("CON_001_TOILE", "rotation"); W = mvt(m, d); E = {n: W for n in ("CON_001", "CON_002", "CON_003", "CON_004")}; E["CON_001_TOILE"] = mvt(mt, max(d, mt["positions"]["REV"])); r = g("CON_005", "rotation"); E["CON_005"] = mvt(r, r["positions"][vol]); a = k.get("garde", 0.); G = mvt(g("CON_009", "rotation"), a); E["CON_009"] = E["CON_009_VERRE"] = G
    if k.get("trappe"): h1, h2 = g("SOL_001", "rotation"), g("SOL_001", "translation"); T = mvt(h2, 272.); E["SOL_001"] = E["SOL_002"] = T
    if k.get("pompe"): E["SOL_004"] = mvt(g("SOL_004", "rotation"), k["pompe"])
    return E
def essaie(PAV, nom, E, cibles, n=150, bavard=True):
    """rend {(cible, oeil): (points visibles, part qui tombe sur la bonne commande, {commande prise a la place: part})}"""
    TT, NN = [], []
    for i, (k, (v, t, _)) in enumerate(P.items()): w = bouge(v, E[k]) if k in E else v; TT.append(w[t]); NN += [k] * len(t)
    T = np.concatenate(TT); NN = np.array(NN); R = {}; al = np.random.default_rng(3); alias = {"CON_009_VERRE": "CON_009", "CON_008_LUM": "CON_008"}
    pav = [(k.split("|")[0], E.get(par, np.eye(4)), ORI.get(par, np.zeros(3)) + np.array(lo, float), ORI.get(par, np.zeros(3)) + np.array(hi, float)) for k, (par, lo, hi) in PAV.items()]
    for c in cibles:
        q = np.nonzero(np.isin(NN, [c] + [a for a, b in alias.items() if b == c]))[0]; tc = T[q]; ar = np.linalg.norm(np.cross(tc[:, 1] - tc[:, 0], tc[:, 2] - tc[:, 0]), axis=1); j = al.choice(len(tc), n * 4, p=ar / ar.sum()); r = al.random((n * 4, 2)); r = np.where(r.sum(1, keepdims=True) > 1, 1 - r, r); X = tc[j, 0] + r[:, :1] * (tc[j, 1] - tc[j, 0]) + r[:, 1:] * (tc[j, 2] - tc[j, 0])
        for o_n, o in yeux(X.mean(0)).items():
            d = X - o; l = np.linalg.norm(d, axis=1); d = d / l[:, None]; vis = np.zeros(len(X), bool)
            lo, hi = np.minimum(X, o).min(0) - 1, np.maximum(X, o).max(0) + 1; k = np.nonzero(((T.max(1) >= lo) & (T.min(1) <= hi)).all(1))[0]
            for s in range(0, len(X), 100): vis[s:s + 100] = perce(T[k], o, d[s:s + 100]).min(1) > l[s:s + 100] - .6
            if vis.sum() < 4: R[c, o_n] = (int(vis.sum()), None, {}); continue
            dv = d[vis]; D = np.stack([entre(M, a, b, o, dv) for _, M, a, b in pav]); i = D.argmin(0); pris = np.where(np.isfinite(D.min(0)), np.array([p[0] for p in pav])[i], "rien"); R[c, o_n] = (int(vis.sum()), float((pris == c).mean()), {x: round(float((pris == x).mean()), 2) for x in np.unique(pris).tolist() if x != c})
    return R
if __name__ == "__main__":
    dit = lambda nom, R: print(nom, {"%s, %s" % (c, o): (n, round(p, 2), x) for (c, o), (n, p, x) in R.items() if p is not None and p < .97} or "tout juste", "| non vues :", sorted({c for (c, o), (n, p, x) in R.items() if p is None}), flush=True)
    for d in (0., -23.4, 30.9): dit("manette a %.1f, garde fermee" % d, essaie(PAVES, "", etat(d), ["CON_003", "CON_004", "CON_006", "CON_007", "CON_009", "CON_010", "SOL_001", "SOL_002"], n=70)); dit("manette a %.1f, garde ouverte" % d, essaie(PAVES, "", etat(d, garde=95.), ["CON_008", "CON_009"], n=70))
    for x in (0, 35, 68): dit("trappe ouverte, levier de pompe a %d" % x, essaie(PAVES, "", etat(0., trappe=True, pompe=x or .01), ["SOL_001", "SOL_002", "SOL_003", "SOL_004"], n=70))
    S = []; r5 = lambda v: [round(float(q) / 1000, 5) for q in v]
    for k, (par, lo, hi) in PAVES.items(): lo, hi = np.array(lo, float), np.array(hi, float); n, _, q = k.partition("|"); S.append(dict(nom=n + "_PRISE" + ("_" + q if q else ""), parent="COCKPIT_CONSOLE" if par == "fixe" else par, centre_m=r5((lo + hi) / 2), taille_m=r5(hi - lo)))
    json.dump({"prises": S}, open(ICI_ + "sortie/prises_console.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); [print(json.dumps(x)) for x in S]
