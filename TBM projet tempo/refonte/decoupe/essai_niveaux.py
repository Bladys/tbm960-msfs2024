# -*- coding: utf-8 -*-
"""Essai des niveaux 1 a 3 des quatre modules, hors de Blender, sur geo.npz et loin.npy. Ecrit travail/niv_<module>_<q>.npz"""
import sys, os, json, time
ICI = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(ICI, "..", "avion", "src"); sys.path.insert(0, S); sys.dont_write_bytecode = True
import numpy as np, decoupe as DC, loin as LO, reduction as RD
D = os.path.join(ICI, "travail")


def geo():
    z = np.load(D + "/geo.npz"); I = json.load(open(D + "/inventaire.json", encoding="utf-8")); PI = I["pieces"]; L = []
    for n in z["noms"]: r = PI[n]; p = r["props"]; nd = r["noeud"]; L.append(dict(nom=str(n), atlas=p["atlas"], os=p["os"], noeud=nd, etire=bool(r["etire"]), modele=DC.modele_de(str(n), p["module"], p["atlas"], I["noeuds"][nd]["cle"] if nd else "cabine" if r["etire"] else None, p.get("dedans"))))
    g = LO.Geo(L, z["P"], z["C"], z["N"].reshape(-1, 9), z["U"].reshape(-1, 6), z["Q"], z["vu"]); g.case = RD.ilots(g.C, g.U, g.Q); return g


if __name__ == "__main__":
    g = geo(); px = np.load(D + "/loin.npy"); px = px.sum(0); dens = LO.reperes(g, px); nds = sorted({str(p["noeud"]) for p in g.pieces}); gr = np.array([nds.index(str(p["noeud"])) for p in g.pieces])[g.Q]; ord_ = ~np.isin(g.atlas, list("VLEIJ")) & ~np.array([p["etire"] for p in g.pieces])[g.Q]
    choix = [a for a in sys.argv[1:] if "=" not in a]; opt = {a.split("=")[0]: float(a.split("=")[1]) for a in sys.argv[1:] if "=" in a}
    for m in DC.MODELES:
        if choix and m[7:] not in choix: continue
        t = (g.modele == m) & ord_; n0 = int((t & g.vu).sum()); v = t & g.vu & (px > 0); print("%s : niveau 0 %d triangles, vus de loin %d" % (m, n0, v.sum()))
        for q in [int(x) for x in choix if x.isdigit()] or (1, 2, 3):
            h = time.time(); r = LO.niveau(g, t, px, dens, gr, q, DC.PART[q] * n0, "ABFQ", D, **opt); nv = len(r["P"]); X = r["P"][r["T"]]; a = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1); o = np.argsort(r["glisse"]); c = np.cumsum(a[o]) / a.sum()
            print("  niveau %d, %d morceaux :" % (q, r["morceaux"]), r["texte"], "; %.0f s" % (time.time() - h), flush=True); print("     aller %s | retour %s" % tuple(x.split(":")[1] for x in (RD.ecarts(g.X[v], X, dossier=D), RD.ecarts(X, g.X[v], dossier=D)))); print("     image glissee (mm) 90%% %.2f 99%% %.1f 99,9%% %.1f ; affiche jusqu'a (planchers ultra/haut/moyen) %s %%" % (*r["glisse"][o][np.searchsorted(c, (.9, .99, .999))], [round(DC.plancher(nv, k), 1) for k in DC.REGLAGES_JEU])); np.savez(D + "/niv_%s_%d.npz" % (m, q), **{k: v_ for k, v_ in r.items() if k != "texte"})
