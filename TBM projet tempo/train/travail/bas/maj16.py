p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:110]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
def coupe(a, b, t):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + t + s[j:]

# ---- pieds des compas : faces exterieures planes, plus de chambrage
r("X_PIED = (1.21, 1.90)                             # |X| des pieds des compas [P]\n", "X_PIED = (1.21, 1.90)                             # |X| des pieds des compas [P]\nX_FACE = 1.912                                    # |X| de leurs faces exterieures, usinees planes\n")
r(" .312, .55), rc=.425, pc=.025, ra=R_AXE_B,", " .312, .55), ra=R_AXE_B,")
r("rayon des pastilles et hauteur du bras au droit de l'axe ; rc, pc : rayon et profondeur du chambrage ; ra : rayon de l'axe.", "rayon des pastilles et hauteur du bras au droit de l'axe ; ra : rayon de l'axe.")
coupe("    for c in (1, -1):\n        f = moins(f, cylindre((c * (x1 - pc)", "    if trou:\n", "")
r(".275, .54), .50, .055, R_AXE,", ".275, .54), R_AXE,")
r("; f = moins(f, cylindre((X_PIED[1] - .055, 0, 0), (3, 0, 0), .50, 0), r=.012)", "")
r("""def champ_bas():
    f, C = forge(LB, OEIL_B, -.035, -.93, .265, trou=True, pave_=True); return f, ceinture(C)""", """def dresse(f):
    \"\"\"Faces exterieures des pieds usinees planes autour des axes.\"\"\"
    return lambda P: np.maximum(f(P), np.abs(P[:, 0]) - X_FACE - .07 * np.maximum(P[:, 1] - .52, 0))


def champ_bas():
    f, C = forge(LB, OEIL_B, -.035, -.93, .265, trou=True, pave_=True); return dresse(f), ceinture(C)""")
r("return np.maximum(np.maximum(np.abs(x - X_TRESSE) - .105,", "return np.maximum(np.maximum(np.abs(x - X_TRESSE) - .085,")
r("    return moins(f, rainure, r=.012), ceinture(C, True)", "    return dresse(moins(f, rainure, r=.012)), ceinture(C, True)")
r("3700 if haut else 3640", "3520 if haut else 3460")

# ---- axes : mastic plat et rond, au ras de la face
r("def axe_pivot(y, z, ra, x0, x1, xi, rj, off, rc, pc, pas, bord):", "def axe_pivot(y, z, ra, x0, x1, xi, rj, off, rc, pas, bord):")
r("mastic du chambrage ;", "mastic au ras de la face ;")
r("rc, pc : rayon et profondeur du chambrage ; pas :", "rc : rayon du mastic ; pas :")
coupe("        u1 = (x1 if c > 0 else -x0) + bord[0]; k = revx(", "    return p\n", "        u1 = max(X_FACE + .008, (x1 if c > 0 else -x0) + bord[0]); p = p + revx([(c * u, q) for u, q in ((X_FACE - .018, rc), (X_FACE + .006, rc - .003), (u1, bord[1]), (u1, bord[1] - .02))][::c], y, z, 24, m, ferme=True)\n")
coupe("def froisse_x(", "def boulon_haut()", "")
r("axe_pivot(YH, ZH, R_AXE, -1.90, 1.985, 1.05, .67, (0, 0), .50, .055, .10,", "axe_pivot(YH, ZH, R_AXE, -X_FACE - .012, 1.985, 1.05, .67, (0, 0), .50, .10,")
r("axe_pivot(YB, ZB, R_AXE_B, -1.90, 1.97, 1.10, .60, (.078, -.045), .425, .025, .04,", "axe_pivot(YB, ZB, R_AXE_B, -X_FACE - .012, 1.97, 1.10, .60, (.078, -.045), .425, .04,")

# ---- tete de fourche : creux arriere rond, ouvert en pointe vers le bras
coupe("    x, y = BOULON_AR; a = adouci(", "\n\ndef fourche():", """    x, y = BOULON_AR; c = [(.285 * math.cos(t) - x, y + .285 * math.sin(t)) for t in np.radians(np.arange(-105, 91, 15))]; a = adouci(c + [(-x - .20, y + .272), (-x - .41, y + .03), (-x - .17, y - .245)], [0] * len(c) + [.05, .09, .06], 15)
    creux = inter(prisme(a, repere(O, (0, 0, -1.0), (-1.0, 0, 0)), 1.20, 3, .04), plan((x + .10, y, -1.20), norme((.579, 0, .816))), r=.03)      # logement de l'ecrou arriere : rond, ouvert en pente du cote du bras [P]
    return moins(f, creux)
""")
r("((0, 8.92, -1.5), .55)", "((.06, 8.92, -1.45), .50)")

# ---- tresse plus etroite ; gaine et boucle suivant le trace releve
r("def tresse(points, l=.165, e=.05, tol=.010, n=6):", "def tresse(points, l=.12, e=.045, tol=.010, n=6):")
coupe("    x = X_TRESSE; A = [_oeil(LB, x, f, .55, True)", "\n\ndef tresse_tete():", """    x = X_TRESSE; A = [_oeil(LB, x, f, .55, True) for f in (50, 36, 22, 8, -6, -20)] + [pb(x, 4.88, .245), pb(x, 4.80, .27), pb(x - .01, 4.69, .18), pb(.22, 4.50, 0), pb(.09, 4.31, -.13), pb(-.04, 4.13, -.262), pb(-.17, 3.96, -.32), pb(-.29, 3.82, -.305), pb(-.38, 3.70, -.255)]
    G = [pb(*q) for q in ((-.33, 3.77, -.285), (-.46, 3.60, -.218), (-.66, 3.36, -.203), (-.86, 3.16, -.228), (-1.04, 3.03, -.315), (-1.22, 2.93, -.372), (-1.385, 2.80, -.375), (-1.46, 2.64, -.372), (-1.43, 2.46, -.385), (-1.30, 2.27, -.46), (-1.12, 2.08, -.62), (-.93, 1.90, -.84), (-.76, 1.72, -1.04), (-.62, 1.55, -1.19), (-.49, 1.40, -1.27))]
    F = [pb(*q) for q in ((-.55, 1.47, -1.235), (-.41, 1.31, -1.29), (-.29, 1.15, -1.25), (-.19, .99, -1.14), (-.11, .84, -1.02), (-.05, .71, -.92), (-.02, .635, -.85))] + [pb(x_, 1.018 * math.cos(t), -1.018 * math.sin(t)) for x_, t in zip(np.linspace(0, .03, 5), np.radians(np.linspace(50, 15, 5)))]
    return tresse(A) + tresse(F) + balaye(allege(souple(G, .10), 9, .5), .092, 8, "caoutchouc_noir")
""")

# ---- collier du compas inferieur : une seule bande, qui passe du devant au chant puis derriere
r("""def bord(s, haut=False):""", '''def bande(P, N, l, e, fin, pas=.17):
    """Bande souple posee sur une piece : points de sa ligne moyenne et normales de la surface qui la porte ; largeur l, epaisseur e, bords amincis."""
    P, N = np.array(P, float), np.array(N, float); Q = souple(P, pas); a, b = longueur(P), longueur(Q); N = np.stack([np.interp(b / b[-1], a / a[-1], N[:, i]) for i in range(3)], 1)
    T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N -= (N * T).sum(1)[:, None] * T; N /= np.linalg.norm(N, axis=1)[:, None]; U = np.cross(N, T); S = [(.5 * l, -.10 * e), (.40 * l, .5 * e), (-.40 * l, .5 * e), (-.5 * l, -.10 * e), (-.42 * l, -.5 * e), (.42 * l, -.5 * e)]
    V = [q + u * U[i] + v * N[i] for i, q in enumerate(Q) for u, v in S]; m = len(S); n = len(Q); arc = np.r_[0, np.cumsum([math.dist(S[i], S[(i + 1) % m]) for i in range(m)])]; F, UV = [], []
    for k in range(n - 1):
        for i in range(m):
            j = (i + 1) % m; F.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i)); UV.append([(arc[i], b[k]), (arc[i + 1], b[k]), (arc[i + 1], b[k + 1]), (arc[i], b[k + 1])])
    for k, sens in ((0, -1), (n - 1, 1)):
        F.append(tuple(k * m + i for i in range(m))[::sens]); UV.append([(20 + 5 * k + S[i % m][0], S[i % m][1]) for i in F[-1]])
    return Piece().ajoute([tuple(v) for v in V], F, UV, [fin] * len(F))


def bord(s, haut=False):''')
coupe("def colliers_bas():", "_A = [(", '''def colliers_bas():
    """Collier translucide du compas inferieur : du trou de l'ame, la bande traverse la poche, monte sur le bord droit, longe son chant en tournant, puis passe derriere et serre la tresse gainee [P]."""
    g = lambda s: -bord(s)
    L = [((-.56, 2.93, .0), (1, 0, 0)), ((-.585, 2.935, .115), (.85, 0, .5)), ((-.70, 2.94, .155), (0, 0, 1)), ((-.86, 2.955, .165), (.1, 0, 1)), ((-.98, 2.98, .22), (.6, 0, .8)), ((g(3.03) + .28, 3.03, .305), (.3, 0, 1)), ((g(3.10) + .13, 3.10, .325), (-.1, 0, 1)), ((g(3.19) + .025, 3.19, .275), (-.7, 0, .7)),
         ((g(3.30) - .03, 3.30, .17), (-.96, 0, .25)), ((g(3.44) - .055, 3.44, .08), (-1, 0, .05)), ((g(3.60) - .06, 3.60, .02), (-1, 0, 0)), ((g(3.75) - .055, 3.75, -.06), (-1, 0, -.05)), ((g(3.86) - .02, 3.86, -.18), (-.95, 0, -.3)), ((g(3.92) + .04, 3.92, -.29), (-.6, 0, -.8)), ((g(3.94) + .17, 3.94, -.335), (0, 0, -1)),
         ((-.78, 3.88, -.33), (0, 0, -1)), ((-.66, 3.70, -.345), (0, 0, -1)), ((-.60, 3.48, -.35), (0, 0, -1)), ((-.575, 3.22, -.31), (0, 0, -1)), ((-.565, 3.02, -.19), (0, -.45, -.9)), ((-.56, 2.935, -.05), (0, -1, -.1))]
    q = bande([a for a, _ in L], [b for _, b in L], .20, .085, "teflon"); return (q + bloc(rect(.24, .20, .03), 0, .12, .02, "teflon").T(repere((-.60, 3.47, -.385), (0, 0, -1.0), (0, 1.0, 0)))).T(MB)


''')
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
