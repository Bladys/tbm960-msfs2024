S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_haut/src/"
f = "pieces_train_trappes.py"; t = open(S + f, encoding="utf-8", newline="").read()
i = t.index("CREUX = .175"); j = t.index("\n", i); t = t[:i] + "VAGUE, MARGE_G = .028, .19                                                     # gaufrage du nez : demi-hauteur des vagues [E], marge plate du cote du bord avant, comptee sur la rampe [P]" + t[j:]
i = t.index("    # trois lames ivoire minces en eventail"); j = t.index("    # milieu et arriere : lame affleurante", i)
t = t[:i] + """    # trois lames ivoire minces en eventail, prises sous le chant de la lame blanche et couchees sur la levre : bord libre (z, u, v) releve sur la photo d'un 960 (3l95vt) d'apres les trois boulons dores [P] ; epaisseur et racine cachee estimees [E]
    for u0, v0, e, k, B in ((.945, .150, .018, .58, [(-.07, .99, .172), (-.36, 1.06, .190), (-.68, 1.13, .214), (-1.40, 1.135, .226), (-2.28, 1.12, .218), (-2.48, 1.04, .180)]),
                            (.90, .142, .015, .38, [(-.07, 1.00, .150), (-.36, 1.05, .160), (-.62, 1.12, .178), (-1.0, 1.21, .206), (-1.50, 1.28, .274), (-1.86, 1.23, .232), (-2.05, 1.08, .166)]),
                            (.90, .140, .013, .50, [(-.07, 1.01, .143), (-.36, 1.10, .146), (-.60, 1.21, .150), (-1.0, 1.36, .156), (-1.17, 1.42, .164)])):
        A(voile([[(u0, v0, z), (u0, v0 + e, z), (.5 * (u0 + u), v0 + k * (v - v0) + e, z), (u, v + .7 * e, z), (u, v, z), (.5 * (u0 + u), v0 + k * (v - v0), z)] for z, u, v in B], "blanc_creme"), A0, "UVD")
""" + t[j:]
open(S + f, "w", encoding="utf-8", newline="").write(t); print("ok")
