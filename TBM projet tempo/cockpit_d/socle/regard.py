# -*- coding: utf-8 -*-
"""regard.py : part visible de chaque commande, voyant et ecran depuis l'oeil du pilote, sans Blender (python regard.py [dossier de l'export] [n=1024] [coque=travail : la coque de travail/nappes.npz au lieu de celle de l'export]).

Chaque piece est comptee en pixels : ceux qu'elle montrerait seule, et ceux qui restent une fois tout le poste devant. Ce qui la cache est nomme. Rend assemblage/caches_pilote.json (toutes les pieces vues a moins de 80 %)."""
import json, os, sys, time
import numpy as np
import lu
NATUREL = dict(volants="cache aussi sur l'avion (volant, colonne ou palonnier)", sieges="cache aussi sur l'avion (siege)")


def commandes(P):
    """Noeuds a regarder : ceux qui bougent, les voyants, les ecrans."""
    a = os.path.join(P.dossier, "animations.json"); m = {x["noeud"] for x in json.load(open(a, encoding="utf-8")).values()} if os.path.exists(a) else set(); v = {i for i, x in enumerate(P.mats) if x.startswith(("CKP_VOYANTS", "TBM960_ECRAN"))}; return {int(i) for i in np.unique(P.noeud) if P.noeuds[i] in m or v & set(np.unique(P.mat[P.noeud == i]).tolist())}


def compte(P, oeil, n, S, jeu=.0008):
    """{noeud: (pixels seul, pixels vus, {noeud qui cache: pixels})}"""
    clair = np.isin(P.mat, [i for i, m in enumerate(P.mats) if m in ("CKP_VERRE", "CKP_GRAVURES")]); r = {i: [0, 0, {}] for i in S}; M = len(P.noeuds); voulu = np.zeros(M, bool); voulu[list(S)] = True
    for p, d, t in lu.fragments(P, oeil, n, ~clair):
        if not len(p): continue
        no = P.noeud[t]; tete = np.r_[True, p[1:] != p[:-1]]; k = np.cumsum(tete) - 1; d0, n0 = d[tete][k], no[tete][k]; q = voulu[no]; c = p[q].astype(np.int64) * M + no[q]; _, i = np.unique(c, return_index=True); nq, dq, d0q, n0q = no[q][i], d[q][i], d0[q][i], n0[q][i]; vu = (dq <= d0q + jeu) | (nq == n0q); ec = (dq - d0q) * 1000
        # un pixel du bord d'une face du cube couvre moins d'angle que celui du milieu : sans importance pour une part
        for a, h, v, g in zip(*(x.tolist() for x in (nq, n0q, vu, ec))):
            e = r[a]; e[0] += 1
            if v: e[1] += 1
            else: w = e[2].setdefault(h, [0, 0.0]); w[0] += 1; w[1] += g
    return r


CREUX = {"SUP_016": "garde d'ENGINE MODE devant, comme sur la photo 12b", "SUP_025": "creux du plafond", "SUP_027": "creux du plafond", "SUP_033": "creux du plafond", "SUP_034": "creux du plafond"}      # verifie par plafond, 25/12 7 h 11


def avis(P, i, L):
    n = P.noeuds[i][:7]
    if n in CREUX: return "cache aussi sur l'avion (plafond, verifie par la zone)"
    if not L: return "de profil"
    h, part, ecart = L[0]; z, n = P.zone(h), P.noeuds[h]
    if z == P.zone(i) and (ecart < 15 or n[:7] == P.noeuds[i][:7]): return "enfoncee dans son propre support : normal"
    if z in NATUREL: return NATUREL[z]
    if z == P.zone(i): return "cache par sa propre zone"
    if z == "console": return "cache aussi sur l'avion (console)"
    return "a corriger" if z == "coque" else "a verifier"


def tout(P, n=1024, seuil=.8, sortie=os.path.join(lu.ICI, "assemblage", "caches_pilote.json")):
    S = commandes(P); r = compte(P, lu.OEIL, n, S); j = compte(P, lu.OEIL_JEU, n, S); X = []; penche = {}
    B = {i for i in S if r[i][0] >= 6 and r[i][1] < seuil * r[i][0]}
    for d in ((5, 1, 3), (-5, 1, 3), (0, 3, 5), (0, -4, 4), (0, 0, 9), (6, -3, 6), (-7, -3, 6)):      # tete deplacee de 13 a 25 cm : la meilleure vue
        for i, e in compte(P, lu.OEIL + np.array(d, float), n, B).items():
            if e[0] >= 6: penche[i] = max(penche.get(i, 0), e[1] / e[0])
    for i in sorted(S, key=lambda i: P.noeuds[i]):
        a, v, h = r[i]
        if a < 6: X.append(dict(noeud=P.noeuds[i], zone=P.zone(i), pixels=a, visible=None, avis="tournee vers l'arriere ou de profil")); continue
        if v >= seuil * a: continue
        L = sorted(((k, c / a, g / c) for k, (c, g) in h.items()), key=lambda e: -e[1])[:3]; X.append(dict(noeud=P.noeuds[i], zone=P.zone(i), pixels=a, visible=round(v / a, 2), jeu=round(j[i][1] / j[i][0], 2) if j[i][0] >= 6 else None, penche=round(penche.get(i, 0), 2), cache_par=[(P.noeuds[k], P.zone(k), round(c, 2), round(g)) for k, c, g in L], avis=avis(P, i, L)))
    if sortie: json.dump(X, open(sortie + ".neuf", "w", encoding="utf-8"), ensure_ascii=False, indent=1); os.replace(sortie + ".neuf", sortie)
    return X, S


if __name__ == "__main__":
    t = time.time(); a = [x for x in sys.argv[1:] if "=" not in x]; d = [x for x in a if x != "tout"]; o = dict(x.split("=") for x in sys.argv[1:] if "=" in x); P = lu.charge(d[0] if d else None); P = lu.avec_coque(P) if o.get("coque") == "travail" else P; X, S = tout(P, int(o.get("n", 1024))); print("%s : %d triangles, %d commandes, voyants et ecrans, %d vus a moins de 80 %%" % (P.dossier, len(P.T), len(S), sum(x["visible"] is not None for x in X)))
    for av in sorted({x["avis"] for x in X}):
        print("== %s : %d" % (av, sum(x["avis"] == av for x in X)))
        for x in X if "normal" not in av and "profil" not in av or "tout" in a else ():
            if x["avis"] == av: print("  %-22s %-14s %s" % (x["noeud"], x["zone"], "%4d px" % x["pixels"] if x["visible"] is None else "vu a %3.0f %% (oeil du jeu %s, en se penchant %3.0f %%), %4d px ; %s" % (100 * x["visible"], "-" if x["jeu"] is None else "%.0f %%" % (100 * x["jeu"]), 100 * x["penche"], x["pixels"], ", ".join("%s %.0f %% (%d mm devant)" % (k, 100 * c, g) for k, z, c, g in x["cache_par"]))))
    print("%.0f s" % (time.time() - t))
