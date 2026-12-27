p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:130]); s = s.replace(a, b)
# ---- finitions de la tresse
r('TRESSE = "tresse_brune" if "tresse_brune" in finitions.F else "tresse_metal"            # la vraie tresse est ternie, brun olive ; finition absente de la palette commune',
  'TRESSE = "tresse_brune" if "tresse_brune" in finitions.F else "acier_chaud"             # la vraie tresse est ternie, brun olive : finition absente de la palette commune, la plus proche en attendant [P]\nCOSSE = "tresse_metal"                            # ses cosses serties sont restees claires [P]')
r("def cosse(p, u, n, l=.42, d=.10, fin=TRESSE):", "def cosse(p, u, n, l=.42, d=.10, fin=COSSE):")
# ---- maillage biaise : la grille suit les nervures obliques
r("def coulee(L, nom, fin=\"train_blanc\", M=None, pas=.045, zones=(), nettes=True, plaques=(), soin=(), force=.006):", "def coulee(L, nom, fin=\"train_blanc\", M=None, pas=.045, zones=(), nettes=True, plaques=(), soin=(), force=.006, biais=None):")
r("plaques : [(Piece, champ)] ajoutees telles quelles. Aretes usinees nettes.\"\"\"", "plaques : [(Piece, champ)] ajoutees telles quelles. Aretes usinees nettes.\n    biais : matrice 3x3 qui incline la grille de calcul pour qu'elle suive une nervure oblique (triangles longs et reguliers).\"\"\"")
r("            v, t = m0(g, lo, hi, pas); v, t = _reduit(", """            if biais is None: v, t = m0(g, lo, hi, pas)
            else:
                S = np.array(biais, float); q = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) @ np.linalg.inv(S).T; v, t = m0(lambda Q, g=g: g(Q @ S.T), q.min(0), q.max(0), pas); v = v @ S.T
            v, t = _reduit(""")
# ---- poches en depouille
r("    tan = math.tan(math.radians(14.0))\n", "    tan, td = math.tan(math.radians(14.0)), math.tan(math.radians(22.0))                                                               # depouille des flancs, depouille des poches [P]\n")
r("        return fd._i2(dalle, -fd._i2(np.where(w > wc, devant(G), poche(G)), AME - a, .21), .09)", "        h = np.where(w > wc, np.interp(s, S_E, ep) - wc, np.interp(s, S_E, em) + wc); dp = (np.where(w > wc, devant(G), poche(G)) + td * np.maximum(h - a, 0)) / math.hypot(1, td); return fd._i2(dalle, -fd._i2(dp, AME - a, .18), .09)")
r("(1.97, D - d2 - 1.97), (1.97, .45), (1.24, .45), (1.24, 1.13)]", "(2.10, D - d2 - 2.10), (2.10, .33), (1.11, .33), (1.11, 1.13)]")
r("[(-1.24, 1.13), (-1.24, .45), (-1.97, .45), (-1.97, 1.16), (-1.55, 1.78)]", "[(-1.11, 1.13), (-1.11, .33), (-2.10, .33), (-2.10, .97), (-1.55, 1.78)]")
# ---- ceinture jusqu'au bout de la nervure
r("u0, u1, v = L - .615, L - .53, X_TRESSE", "u0, u1, v = L - .615, L - .50, X_TRESSE")
# ---- joints du genou, joints des axes
r("((-.688, -.632, .55, .2), (-.128, -.084, .545, .9), (.016, .058, .545, 1.6), (.578, .640, .545, 2.4))", "((-.692, -.632, .578, .2), (-.128, -.084, .572, .9), (.016, .058, .572, 1.6), (.578, .640, .572, 2.4))")
r("    P = [(b0, ra + .01), (b0, rj - .008), (b0 + .33 * d, rj), (b0 + .35 * d, rj - .045), (b0 + .65 * d, rj - .045), (b0 + .67 * d, rj - .002), (b1, rj - .010), (b1, ra + .01)]", "    P = [(b0, ra + .01), (b0, rj), (b0 + .34 * d, rj - .026), (b0 + .66 * d, rj - .026), (b1, rj - .004), (b1, ra + .01)]")
r("fins=[m, m, m, a, m, m, m, m])", "fins=[m, m, a, m, m, m])")
r("(1.1, Y0F + .25, 1.1), 540)", "(1.1, Y0F + .25, 1.1), 420)")
# ---- tresse au genou
r("X_TRESSE = .38 ", "X_TRESSE = .42 ")
i = s.index("((.375, .597, .14, (0, -1, 0)),"); j = s.index("        (-.002, 1.12, .015,", i)
s = s[:i] + """((.405, .585, .10, (0, -1, .1)), (.355, .60, .18, (0, -.97, -.2)), (.28, .612, .24, (0, -.85, -.5)), (.215, .625, .275, (0, -.75, -.65)), (.15, .70, .255, (0, -.67, -.74)), (.06, .85, .19, (0, -.67, -.74)), (.025, 1.0, .112, (-.1, -.67, -.74)),
""" + s[j:]
# ---- maillage des compas
i = s.index("    f, q = champ_haut() if haut else champ_bas(); L, w = "); j = s.index("\n\n\n", i)
s = s[:i] + """    f, q = champ_haut() if haut else champ_bas(); L, w = (LH, -1) if haut else (LB, 1); k = w * .33 / 1.33; soin = [((-w * abs(TROU[0]), TROU[1], 0), .16), ((-w * .80, L - .66, w * .20), .34)] + ([((1.68, .43, .85), .36), ((X_TRESSE, LH - .45, .15), .22)] if haut else [((1.27, 1.41, .36), .26), ((-1.30, 1.38, .36), .26)])
    return coulee([(f, (-1.97, -.78, -.80), (1.97, L + .58, 1.22 if haut else .60), 3260 if haut else 3120)], "BAS_COMPAS_HAUT" if haut else "BAS_COMPAS_BAS", M=K.T2H @ (MH if haut else MB), plaques=q, soin=soin, biais=[[1, k, 0], [0, 1 / 1.33, 0], [0, 0, 1]])""" + s[j:]
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
