f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_interieur.py"
t = open(f, encoding="utf-8").read()


def entre(a, b, neuf):
    global t
    i = t.index(a); j = t.index(b, i); t = t[:i] + neuf + t[j:]


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:100]); t = t.replace(a, b)


rem("ZP, ZH = Z(690), 1346.0                                                           # dessus du plancher ; haut des cloisons, sous le toit", "ZP, ZT, ZH = Z(690), 1364.0, 1334.0                                               # dessus du plancher ; haut des cloisons sous le toit (dessous à 1366) ; haut près du flanc, sous les coins de levage")
rem("ZC = lambda s: min(ZH, Z(1251) + PENTE_AV * s - 62)      # haut du capot : 41 mm sous le pan incliné", "ZC = lambda s: min(ZH, Z(1251) + PENTE_AV * s - 71)      # haut du capot, derrière le montant blanc")
entre('    ajoute("INT_CLOISON_LONG"', "    # capot du compartiment du pupitre", '''    ajoute("INT_CLOISON_LONG", exl([(SA - .6, ZP - .8), (INC(ZP - .8) + .6, ZP - .8), (INC(ZT) + .6, ZT), (SA - .6, ZT)], LD - 2, LD, TOLE), "Cloison longitudinale : elle porte les équipements et sépare le côté droit, fermé", (-3, 0, 0), densite=.55)
    p = exs([(LD, ZP - .8), (LG, ZP - .8), (LG, ZH + 6), (LG - 55, ZT), (LD, ZT)], SA - 2, SA, TOLE) + bo(SA - .5, SA + 22, ZP - .8, ZH + 5, LG - 2, LG + .4, TOLE)
    ajoute("INT_CLOISON_AV", p, "Cloison avant, entre le compartiment du pupitre et la puissance ; les câbles la traversent par des presse-étoupes", (0, 0, 5), densite=.8)
    a = np.array([INC(ZP - .8), ZP - .8]); h = lambda z: (z - a[1]) / INC_T[1]; W = np.eye(4); W[:3, 0], W[:3, 1], W[:3, 2], W[:3, 3] = (0, 0, 1), (*INC_T, 0), (*INC_N, 0), (a[0] * m, a[1] * m, 0)      # plan de la tôle : X = lat, Y le long de la pente
    p = _ex([(LD, 0), (LG, 0), (LG, h(ZH)), (LG - 70, h(ZT)), (LD, h(ZT))], -2, 0, TOLE, (), None).T(W) + _ex([(LG - 2, 26), (LG + .4, 26), (LG + .4, h(ZH) - 3), (LG - 2, h(ZH) - 3)], -.5, 22, TOLE, (), None).T(W)
    ajoute("INT_CLOISON_AR", p, "Cloison arrière inclinée, parallèle à la grande diagonale du flanc : elle ferme le compartiment des ventilateurs", (0, 3, -5), densite=.8)
''')
rem("((ZH - Z(1251) + 62) / PENTE_AV, ZH), (S0, ZC(S0))]", "((ZH - Z(1251) + 71) / PENTE_AV, ZH), (S0, ZC(S0))]")
rem("(76, 1108), (172, 1228)]", "(76, 1100), (172, 1216)]")
rem("seme(vis(6), [tuple(np.r_[a + (b - a) * t + INC_N * 1.8, LG - 24]) + ((*INC_N, 0),) for t in (.62, .80, .95)])", "seme(vis(6), [tuple(np.r_[a + INC_T * h(z), LG - 40]) + ((*INC_N, 0),) for z in (1010, 1140, 1270)])")
entre("    p = exs([(302, ZH - 2)", '    ajoute("INT_TRAVERSE"', '''    p = exs([(302, ZH), (302, ZH - 2.5), (LG - 3, ZH - 2.5), (LG - 3, ZH)], SA - .5, INC(ZH) - 3, TOLE)
''')
rem("z = ZH - 4; p = bo(380, 1420, z - 9, z, 306, 332", "z = ZH - 2; p = bo(380, 1420, z - 9, z, 306, 332")
rem("(q(1322), 1322), (q(1322), ZH - 4), (1064, ZH - 4)]", "(q(1330), 1330), (q(1330), 1350), (1064, 1350)]")
rem("min(Z(G.GRILLE_AR[\"h\"][1]) + 2, ZH)", "Z(G.GRILLE_AR[\"h\"][1]) + 2")
open(f, "w", encoding="utf-8").write(t); print("ecrit", len(t)); import re; print([l for l in t.split("\n") if "ZH" in l and "ZH -" in l][:12])
