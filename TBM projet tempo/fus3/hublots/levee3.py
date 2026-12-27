# -*- coding: utf-8 -*-
"""Levee entre 4 et 11 deg : jeu exact sur quelques pieces du bord (joint, structure, garniture, rebord) contre cadre, garniture fixe, tablettes ; peu de points."""
import sys; sys.argv = sys.argv[:sys.argv.index("--") + 1] + [sys.argv[sys.argv.index("--") + 1], "pose", "0"]
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/exact.py", encoding="utf-8").read().split("ferme = {g: np.eye(4)")[0])
for n in list(MO):
    if n not in ("ISSUE_JOINT", "ISSUE_STRUCTURE", "ISSUE_GARNITURE", "ISSUE_GARNITURE_BORD", "ISSUE_REBORD", "ISSUE_PEAU"): del MO[n]
for n in list(FI):
    if n not in ("ISSUE_CADRE", "CABINE_GARNI_HAUT_D", "CABINE_TABLETTES", "CABINE_MUR_BAS_D", "PEAU_MI_D", "CABINE_SIEGES_PASSAGERS"): del FI[n]
for n in PT: PT[n] = PT[n][::3]
for b, ys in [(q, np.arange(a, z, .02)) for q, a, z in ((5.5, .02, .12), (6, .02, .12), (6.5, .02, .16), (6.8, .04, .2), (7.1, .04, .22), (7.4, .06, .26), (7.7, .08, .3), (8.2, .14, .36), (8.6, .2, .44), (9.0, .3, .5), (9.5, .4, .6))]:
    L = []
    for x in (0, .05):
        for y in ys:
            P = M.glisse(np.array([x, y, 0])) @ F.matrice(M.PIVOT, M.PIVOT + M.AXE, -b); (d, n, p), X = controle({g: P for g in {v[0] for v in MO.values()}}, (), .3); L.append((-sum(o[2] for o in X), round(d, 3), x, y, n.replace("CABINE_", ""), [(o[0][6:], o[1][-8:], o[2]) for o in X][:2]))
    L.sort(key=lambda l: (l[0] < 0, l[0] if l[0] < 0 else 0, -l[1])); print(b, " | ".join("x %.2f y %.2f %s" % (l[2], l[3], "%.3f" % l[1] if l[0] == 0 else "-") for l in sorted(L, key=lambda l: (l[2], l[3]))), flush=True)
