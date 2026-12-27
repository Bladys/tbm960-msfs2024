# -*- coding: utf-8 -*-
"""Levee entre 4 et 11 deg : jeu exact sur quelques pieces du bord (joint, structure, garniture, rebord) contre cadre, garniture fixe, tablettes ; peu de points."""
import sys; sys.argv = sys.argv[:sys.argv.index("--") + 1] + [sys.argv[sys.argv.index("--") + 1], "pose", "0"]
exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/exact.py", encoding="utf-8").read().split("ferme = {g: np.eye(4)")[0])
for n in list(MO):
    if n not in ("ISSUE_JOINT", "ISSUE_STRUCTURE", "ISSUE_GARNITURE", "ISSUE_GARNITURE_BORD", "ISSUE_REBORD", "ISSUE_PEAU"): del MO[n]
for n in list(FI):
    if n not in ("ISSUE_CADRE", "CABINE_GARNI_HAUT_D", "CABINE_TABLETTES", "CABINE_MUR_BAS_D", "PEAU_MI_D", "CABINE_SIEGES_PASSAGERS"): del FI[n]
for n in PT: PT[n] = PT[n][::3]
for b, ys in ((5, (0, .03, .06, .09)), (6, (0, .04, .08, .12)), (7, (.0, .04, .08, .12, .18)), (7.5, (.04, .08, .12, .16, .22)), (8, (.06, .12, .18, .25)), (8.5, (.12, .18, .25, .32)), (9, (.2, .28, .36, .44)), (10, (.36, .45, .55, .65)), (11, (.5, .65, .8))):
    L = []
    for x in (0, .06, .12, .18):
        for y in ys:
            P = M.glisse(np.array([x, y, 0])) @ F.matrice(M.PIVOT, M.PIVOT + M.AXE, -b); (d, n, p), X = controle({g: P for g in {v[0] for v in MO.values()}}, (), .3); L.append((-sum(o[2] for o in X), round(d, 3), x, y, n.replace("CABINE_", ""), [(o[0][6:], o[1][-8:], o[2]) for o in X][:2]))
    L.sort(key=lambda l: (l[0] < 0, l[0] if l[0] < 0 else 0, -l[1])); L.sort(key=lambda l: (-l[0], -l[1])); print(b, "\n    " + "\n    ".join("x %.2f y %.2f jeu %.3f coupes %d %s %s" % (l[2], l[3], l[1], -l[0], l[4], l[5] or "") for l in L[:6]), flush=True)
