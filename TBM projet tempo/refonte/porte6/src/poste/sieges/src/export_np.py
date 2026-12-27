# -*- coding: utf-8 -*-
"""export_np.py : calcule toutes les mailles basses de cuir et de sangle et les ecrit dans travail/basses.npz (repere S, mm) ; travail/basses.json donne les panneaux."""
import sys, json, os, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np
from noyau import *
import cuirs as C, siege as SG, sangles as G
from mailles import Noeud
T = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/"
CHARNIERE = np.array([-251.5, 250.0, 6.0])                # charniere de l'accoudoir dans D (X, h, f)


def dans_D(P): return C.pose_dossier(P)


def dir_D(n):
    return C.pose_dossier(n) - C.pose_dossier(np.zeros(3))


def bras_vers_D(P, dirs=False):
    """Accoudoir releve : l -> +h, e -> -f."""
    P = np.asarray(P, float); q = np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1); return q if dirs else q + CHARNIERE


def noeuds():
    O = {}
    for nom, f, pose in (("assise", SG.assise, None), ("dossier", SG.dossier, "D"), ("tete", SG.appuie_tete, "D"), ("bras", SG.accoudoir, "B")):
        c, ts, P, B = f(); n = Noeud(nom)
        for p in P: n.panneau(p, bavard=False)
        for b in B: n.fermeture(**b) if isinstance(b, dict) else n.bouchon(*b)
        n.fini(); n.controle(); n.pose = pose; O[nom] = n
    for nom, garde in (("sangles", lambda x: "harnais" not in x), ("harnais", lambda x: "harnais" in x)):
        n = Noeud(nom)
        for s, ts in G.toutes():
            if not garde(s.nom): continue
            P, B = s.panneaux(ts)
            for p in P: n.panneau(p, bavard=False)
            for b in B: n.bouchon(*b)
        n.fini(); n.controle(); n.pose = None; O[nom] = n
    return O


def dans_S(nom, V, dirs=False):
    if nom in ("dossier", "tete"): return dir_D(V) if dirs else dans_D(V)
    if nom == "bras": q = bras_vers_D(V, dirs); return dir_D(q) if dirs else dans_D(q)
    return V


if __name__ == "__main__":
    O = noeuds(); A, J = {}, {}
    for nom, n in O.items():
        d = n.d; A[nom + "|v"] = dans_S(nom, d["v"]); A[nom + "|n"] = dans_S(nom, d["n"].reshape(-1, 3), True).reshape(-1, 4, 3)
        for k in ("f", "uv", "tq", "pan", "cote", "dens"): A[nom + "|" + k] = d[k]
        J[nom] = [dict(nom=p.nom, genre=p.genre, ilot=(getattr(p, "info", None) or {}).get("ilot", p.nom), densite=p.densite) for p in n.pan]
    np.savez(T + "basses.npz.neuf.npz", **A); os.replace(T + "basses.npz.neuf.npz", T + "basses.npz"); json.dump(J, open(T + "basses.json", "w"), indent=0)
    R = {}
    for s, ts in G.toutes(): tr = s.c.abscisse(1, -137 + G.REGLAGE_H * .98) if "harnais" in s.nom else s.L - 58; R[s.nom] = [list(map(lambda x: np.round(x, 4).tolist(), s.repere(t))) for t in (ts[0], ts[-1], tr)] + [[float(s.L), float(tr)]]
    ca = C.assise(); ti, qi = ca.E.abscisse(1, -205.0, 400), -1.42; Pi = ca.dessus(ti, qi); Ni = u(np.cross(ca.dessus(ti + 1, qi) - ca.dessus(ti - 1, qi), ca.dessus(ti, qi + .02) - ca.dessus(ti, qi - .02))); Ni = Ni * np.sign(Ni[2]); print("chauffage", Pi, Ni)
    json.dump(dict(chauffage=[Pi.tolist(), Ni.tolist()], boucle=G.BOUCLE.tolist(), boucle_n=G.BOUCLE_N.tolist(), sangles=R, axe_x=C.AXE_X, pivot=C.PIVOT.tolist(), incline=C.INCLINE, charniere=dans_D(CHARNIERE).tolist(), axe_h=dir_D(np.array([0, 1.0, 0])).tolist(), axe_f=dir_D(np.array([0, 0, 1.0])).tolist()), open(T + "reperes.json", "w"), indent=0); print("ecrit")
