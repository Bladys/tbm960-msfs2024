# septieme tour : tete vue de derriere (dkcvzd), disque arriere rendu au bras a galet, bandes des flancs, soin renforce
p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:100]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
def coupe(a, b, t):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + t + s[j:]
# le disque fendu de la photo de derriere est sur le bras a galet, pas sur le collier
r('Y_BOULON_COL = 13.0                               # boulon a tete ronde fendue, a l\'arriere du collier [P]\n', '')
r('    f = moins(f, cylindre((0, Y_BOULON_COL, -R_COLLIER + .05), (0, Y_BOULON_COL, -2), .30, 0), r=.012)                                    # lamage du boulon arriere\n', '')
coupe("def boulon_haut():", "def boulon_bas():", '''def boulon_haut(): return axe_pivot(YH, ZH, -1.90, 1.985, 1.05) + tirant(YH, ZH, -1.62, 1.72)


''')
r('"Axe creux du compas supérieur, ses entretoises, et boulon arrière du collier"', '"Axe creux du compas supérieur et ses entretoises"')
# joints des pivots : une rondelle d'acier entre deux cordons
coupe("    b0, b1 = xi + .008, X_PIED[0] - .008;", "    return a\n", '''    b0, b1 = xi + .008, X_PIED[0] - .008; P = [(b0, R_AXE + .01), (b0, .565), (b0 + .34 * (b1 - b0), .572), (b0 + .66 * (b1 - b0), .566), (b1, .56), (b1, R_AXE + .01)]; fins = ["mastic_noir", "mastic_noir", "acier_nu", "mastic_noir", "mastic_noir", "mastic_noir"]
    for c in (1, -1):
        j = revx([(c * u, q) for u, q in P][::c], y, z, 20, "mastic_noir", ferme=True, fins=fins if c > 0 else fins[4::-1] + fins[5:]); d = j.v - [0, y, z]; R = np.hypot(d[:, 1], d[:, 2]); w = 1 + np.where(R > .5, .014 * _onde(j.v, 9.0, c + y), 0); j.v = j.v * [1, 0, 0] + np.stack([0 * R, y + d[:, 1] * w, z + d[:, 2] * w], 1); a = a + j
''')
# ceinture de bavure plus marquee
r('EP = .07 ', 'EP = .08 '); r('qui depasse des flancs de 0,024', 'qui depasse des flancs de 0,032'); r('(ext(G) + .024 + tan * np.maximum(a - .07, 0))', '(ext(G) + .032 + tan * np.maximum(a - .08, 0))'); r('tan = math.tan(math.radians(13.0))', 'tan = math.tan(math.radians(14.0))')
# tete : arete du haut arrondie, conge du bras large derriere et dessus, vallee devant, lamage peu profond
r('tete = cylindre((0, Y0F, 0), (0, Y1F, 0), R_TETE, .05); a =', 'tete = inter(cylindre((0, Y0F, 0), (0, Y1F + 1, 0), R_TETE, .05), cylindre((0, Y0F - 1, 0), (0, Y1F, 0), R_TETE + .001, .13)); a =')
r('P, r = ligne_bras(); f = union(f, boudin(P, r), r=.06)                                                                                # le bras rejoint la tete par une vallee nette [P]',
  '''P, r = ligne_bras(); g, bras = f, boudin(P, r)

    def f(Q):                                                                                                                          # raccord du bras : vallee nette devant, large conge derriere et dessus [P]
        a, b = g(Q), bras(Q); q = np.interp(.82 * -Q[:, 2] + .57 * (Q[:, 1] - 8.9), [-.35, .45], [.06, .40]); return np.maximum(q, np.minimum(a, b)) - np.hypot(np.maximum(q - a, 0), np.maximum(q - b, 0))''')
r('f = moins(f, cylindre((0, Y1F - .35, 0), (0, 12, 0), 1.30, .06), r=.05); f = moins(f, cylindre((0, 8.5, 0), (0, 12, 0), RT + .03, 0), r=.02)     # lamage du joint racleur, alesage du tube', 'f = moins(f, cylindre((0, Y1F - .13, 0), (0, 12, 0), 1.31, .02), r=.03); f = moins(f, cylindre((0, 8.5, 0), (0, 12, 0), RT + .03, 0), r=.02)     # lamage ou se loge le joint racleur en butee, alesage du tube')
r('"BAS_FOURCHE", pas=.05,', '"BAS_FOURCHE", pas=.05, force=.012,')
r('plaques=(), soin=()):\n    """Piece de fonderie', 'plaques=(), soin=(), force=.006):\n    """Piece de fonderie'); r('pas) if nettes else v, t, n, soin)', 'pas) if nettes else v, t, n, soin, force)')
# cordon noir autour du tube, sur la tete
r('(goutte, (1.0, 8.24, 2.7), (1.2, 8.7, 3.1), 70)]', '(goutte, (1.0, 8.24, 2.7), (1.2, 8.7, 3.1), 70), (cordon, (-1.1, Y1F - .2, -1.1), (1.1, Y1F, 1.1), 260)]')
r("    return coulee([(union(dome, cos, r=.02)", "    cordon = bosse(tourne([(Y1F - .15, RT + .006), (Y1F - .15, 1.03), (Y1F - .105, 1.0), (Y1F - .085, .955), (Y1F - .085, RT + .006)], AXEY, .0), .006, 6.0, .4)\n    return coulee([(union(dome, cos, r=.02)")
r('(1.1, Y0F + .25, 1.1), 560)', '(1.1, Y0F + .25, 1.1), 600)')
r('1.22 if haut else .56), 3500)]', '1.22 if haut else .56), 3560)]')
open(p, "w", encoding="utf-8").write(s); print("ok")
