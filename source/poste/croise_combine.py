# -*- coding: utf-8 -*-
"""Collisions quand deux commandes bougent ensemble (croise.py ne bouge qu'une commande a la fois). Une paire n'est signalee que si elle n'existe pas deja dans la position dessinee.
python croise_combine.py"""
import itertools, sys, time
import numpy as np
import croise as X, etats as E

F = X.Fixe()
GROUPES = {
    "volants : tangage x roulis, pare-soleil releves": (["POSTE_COLONNE_VOLANT_G", "POSTE_COLONNE_VOLANT_D"], {"POSTE_VOLANT_TANGAGE": (0, 20, 40, 60, 80, 100), "POSTE_VOLANT_ROULIS": (0, 16, 33, 50, 67, 84, 100)}, {}),
    "volants, pare-soleil abaisses, manettes a fond": (["POSTE_COLONNE_VOLANT_G", "POSTE_COLONNE_VOLANT_D"], {"POSTE_VOLANT_TANGAGE": (0, 50, 100), "POSTE_VOLANT_ROULIS": (0, 50, 100)}, {"POSTE_PARE_SOLEIL_G": 100, "POSTE_PARE_SOLEIL_D": 100, "POSTE_GAZ": 100, "POSTE_VOLETS": 100}),
    "barre de coupure x SOURCE x GENERATOR": (["POSTE_BARRE_SECOURS", "POSTE_SOURCE", "POSTE_GENERATRICE"], {"POSTE_BARRE_SECOURS": (0, 25, 50, 75, 100), "POSTE_SOURCE": (0, 50, 100), "POSTE_GENERATRICE": (0, 50, 100)}, {}),
    "cache rouge x ENGINE MODE": (["POSTE_CAPOT_MOTEUR", "POSTE_MODE_MOTEUR"], {"POSTE_CAPOT_MOTEUR": (0, 20, 40, 60, 80, 100), "POSTE_MODE_MOTEUR": (0, 50, 100)}, {}),
    "cache x bouton GND FEATHER": (["POSTE_GND_FEATHER_GARDE", "POSTE_GND_FEATHER"], {"POSTE_GND_FEATHER_GARDE": (0, 25, 50, 75, 100), "POSTE_GND_FEATHER": (0, 100)}, {}),
    "manette x gachette x volets": (["POSTE_GAZ", "POSTE_VOLETS"], {"POSTE_GAZ": (0, 30, 64.1, 80, 100), "POSTE_GACHETTE": (0, 100), "POSTE_VOLETS": (0, 50, 100)}, {}),
    "palonniers x freins": (["POSTE_PALONNIER_GG", "POSTE_PALONNIER_GD", "POSTE_PALONNIER_DG", "POSTE_PALONNIER_DD"], {"POSTE_PALONNIER": (0, 25, 50, 75, 100), "POSTE_FREIN_G": (0, 100), "POSTE_FREIN_D": (0, 100)}, {}),
    "levier de train": (["POSTE_TRAIN"], {"POSTE_TRAIN": (0, 5, 10, 30, 50, 70, 90, 100)}, {}),
    "manipulateurs des volants, volant tourne": (["POSTE_CADRE_TRIM_G", "POSTE_CADRE_TRIM_D"], {"POSTE_TRIM_VOLANT_G_X": (0, 50, 100), "POSTE_TRIM_VOLANT_G_Y": (0, 50, 100), "POSTE_TRIM_VOLANT_D_X": (0, 50, 100), "POSTE_TRIM_VOLANT_D_Y": (0, 50, 100), "POSTE_VOLANT_ROULIS": (0, 100)}, {})}
import json, os, vue as V
j = json.load(open(os.path.join(V.SORTIE_M, "TBM960_POSTE_LOD0.gltf"), encoding="utf-8"))["nodes"]; ind = {n["name"]: i for i, n in enumerate(j)}
def desc(n): return [n] + [x for c in j[ind[n]].get("children", []) for x in desc(j[c]["name"])]


def contacts(etat, mob):
    """{(noeud mobile, voisin): (boite mini, boite maxi)} ; deux pieces d'un meme volant ou d'un meme palonnier se touchent par construction et ne comptent pas"""
    M = X.pieces(etat); R = {}; tete = {n: m for m in mob for n in desc(m)}
    for m in mob:
        for n in desc(m):
            if n not in M: continue
            fx = [k for k in M if tete.get(k) != m]; TF = np.concatenate([F.T] + [M[k] for k in fx]); LF = np.concatenate([F.L] + [np.array([k] * len(M[k])) for k in fx]); i, q, P = X.croisements(M[n], TF); L = LF[q]
            for l in np.unique(L): Q = P[L == l]; R[(n, str(l))] = (Q.min(0), Q.max(0))
    return R


if __name__ == "__main__":
    total = 0
    for nom, (mob, G, fixe) in GROUPES.items():
        if sys.argv[1:] and not any(a in nom for a in sys.argv[1:]): continue
        t = time.time(); base = dict(E.REPOS); base.update(fixe); repos = {}
        for e in (dict(E.REPOS), dict(E.DESSIN)): repos.update(contacts(e, mob))
        R = {}; n = 0; cles = list(G); combos = list(itertools.product(*G.values()))
        if len(combos) > 60: combos = [c for k, c in enumerate(combos) if k % (len(combos) // 60 + 1) == 0 or set(c) <= {0, 100}]
        for c in combos:
            e = dict(base); e.update(zip(cles, c)); n += 1
            for k, b in contacts(e, mob).items(): R.setdefault(k, []).append((c, b))
        neufs = {k: v for k, v in R.items() if k not in repos}; print("== %s : %d etats, %d contacts connus au repos, %d nouveaux (%.0f s)" % (nom, n, len(repos), len(neufs), time.time() - t), flush=True)
        for (a, b), L in sorted(neufs.items()):
            lo, hi = np.min([x[1][0] for x in L], 0), np.max([x[1][1] for x in L], 0); total += 1; print("   %-26s contre %-24s dans %d etats, ex. %s : %s" % (a, b, len(L), L[0][0], X.decrit(np.array([lo, hi]))))
    print("contacts nouveaux :", total)
