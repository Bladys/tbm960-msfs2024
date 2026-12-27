# -*- coding: utf-8 -*-
"""aire (m2) et triangles, en tout et vraiment vus, par groupe de pieces : sert a ranger les planches communes"""
from vus import *
import glob
G = {}
def groupe(m, n, mat):
    mat = mat.replace("TBM960_", "")
    if m == "TRAIN": return dict(TRAIN="jambe avant", SOUTE="logement et trappes avant", ROUE="roue avant").get(mat, mat)
    if m == "TRAIN_GAUCHE": return ("roue principale" if n.startswith("ROUE_") else "jambe principale") if mat == "TRAIN_PRINCIPAL" else "principal / " + mat
    if m == "AILE_GAUCHE": return "logement principal" if mat == "TRAIN_PRINCIPAL" else None
    if m == "HELICE": return "helice / " + mat
    return None
for quoi, MES, CENTRE in (("avant", ("TRAIN",), (0, -.6, -1.6)), ("gauche", ("TRAIN_GAUCHE", "AILE_GAUCHE"), (1.6, -.6, -4.0)), ("helice", ("HELICE",), (0, 0, 0))):
    F = sorted(glob.glob(MOI + "travail/vusf_%s_*.npz" % quoi)); Z = [np.load(f) for f in F]; vu = np.any([z["vu"][z["mo"]] for z in Z], axis=0); nom, S, K = scenes(quoi)[0]
    S = [dict(s, V=s["V"][g]) for s in S for g in [np.linalg.norm(s["V"].mean(1) - CENTRE, axis=1) < 1.7] if g.any()]; S = [s for s in S if s["module"] in MES]; d = 0
    for s in S:
        n = len(s["V"]); v = vu[d:d + n]; d += n; a = .5 * np.linalg.norm(np.cross(s["V"][:, 1] - s["V"][:, 0], s["V"][:, 2] - s["V"][:, 0]), axis=1); g = groupe(s["module"], s["noeud"], s["mat"])
        if g: q = G.setdefault(g, [0, 0, 0., 0.]); q[0] += n; q[1] += int(v.sum()); q[2] += a.sum(); q[3] += a[v].sum()
    assert d == len(vu), (d, len(vu))
for g, q in sorted(G.items()): print("%-28s triangles %6d vus %6d | aire %.2f m2, vue %.2f m2" % (g, *q))
def dens(aire, cote=4096, taux=.8): return (cote * cote * taux / (aire * 1e6)) ** .5
A = lambda *n: sum(G[x][3] for x in n); T_ = lambda *n: sum(G[x][2] for x in n)
for nom, n in (("jambes (avant + principale)", ("jambe avant", "jambe principale")), ("roues (avant + principale)", ("roue avant", "roue principale")), ("logements et trappes", ("logement et trappes avant", "logement principal"))): print("%-30s aire vue %.2f m2 (tout %.2f) : 4096 -> %.2f px/mm, 2048 -> %.2f px/mm ; sans retirer le cache : %.2f / %.2f" % (nom, A(*n), T_(*n), dens(A(*n)), dens(A(*n), 2048), dens(T_(*n)), dens(T_(*n), 2048)))
