# quatrieme tour : tete de fourche (croissant, vallee du bras), colliers epouses au metal, tresse en diagonale, reduction par morceaux, budget
p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:100]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
def coupe(a, b, t):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + t + s[j:]
# ---- outils : reduction morceau par morceau
r('import math\nimport numpy as np\n', 'import math\nimport bpy\nimport numpy as np\n')
r('''def fonderie(f, lo, hi, nom, triangles, fin="train_blanc", M=None, pas=.045, zones=(), vif=.03, nettes=True):''', '''def _reduit(V, F, n):
    """Reduction d'un maillage ferme a n triangles."""
    if n >= len(F): return V, F
    me = bpy.data.meshes.new("r"); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new("r", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("d", "DECIMATE"); m.ratio = n / len(F); m.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); q = o.evaluated_get(dg).to_mesh(); A = np.empty(len(q.vertices) * 3); q.vertices.foreach_get("co", A); q.calc_loop_triangles(); B = np.empty(len(q.loop_triangles) * 3, np.int32); q.loop_triangles.foreach_get("vertices", B); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return A.reshape(-1, 3), B.reshape(-1, 3).astype(np.int64)


def morceaux(L, nom, fin, M=None, pas=.03, vif=.002):
    """Plusieurs volumes disjoints dans un seul objet, chacun avec sa boite et son nombre de triangles : [(champ, lo, hi, triangles)]."""
    m0 = fd.maille

    def m1(*_):
        V, F, k = [], [], 0
        for f, lo, hi, n in L:
            v, t = _reduit(*m0(f, lo, hi, pas), n); V.append(v); F.append(t + k); k += len(v)
        return np.vstack(V), np.vstack(F)
    fd.maille = m1
    try:
        return coule(union(*[q[0] for q in L]), None, None, nom, 0, fin, K.T2H if M is None else M, pas, vif=vif)
    finally:
        fd.maille = m0


def fonderie(f, lo, hi, nom, triangles, fin="train_blanc", M=None, pas=.045, zones=(), vif=.03, nettes=True):''')
coupe("def mastic(f, lo, hi", "def froisse(", "")
# ---- tube
r('b0, b1 = (14.60, 16.50), (27.20, 28.75)', 'b0, b1 = (14.60, 16.50), (27.20, 28.75)      # portees de bronze')
r('P = [(y0, 1.05), (y0, r - .03), (y0 + .03, r), (b0[0] - e, r), (b0[0], r + e), (b0[1], r + e), (b0[1] + e, r), (b1[0] - e, r), (b1[0], r + e), (b1[1], r + e), (b1[1] + e, r), (y1 - .03, r), (y1, r - .03), (y1, 1.05)]',
  'P = [(y0, 1.05), (y0, r), (b0[0], r), (b0[0], r + e), (b0[1], r + e), (b0[1], r), (b1[0], r), (b1[0], r + e), (b1[1], r + e), (b1[1], r), (y1 - .03, r), (y1, r - .03), (y1, 1.05)]')
r('revy(P, 28, "alu_brut", ferme=True, fins=fins)', 'revy(P, 26, "alu_brut", ferme=True, fins=fins)'); r('tige(-2, 2, .25, 10, "alu_brut")', 'tige(-2, 2, .25, 8, "alu_brut")')
# ---- index
r('y0, y1 = .315, 2.36, 2.97, 13.95, 14.96', 'y0, y1 = .315, 2.36, 2.97, 13.95, 14.92')
r('Haut lu a 14,94', 'Haut lu a 14,92')
# ---- joint
r('(12.25, 1.0), (12.44, 1.0)], 36, "mastic_noir"', '(12.25, 1.0), (12.44, 1.0)], 32, "mastic_noir"'); r('(12.40, RT + .012)], 32, "mastic_creme"', '(12.40, RT + .012)], 28, "mastic_creme"')
# ---- compas : trou pour le collier dans les deux
r('f = moins(union(f, cylindre((-.56, 2.93, 0), (-.56, 2.93, .125), .21, .015), r=.02), cylindre((-.56, 2.93, -1), (-.56, 2.93, 1), .055, 0))', 'f = moins(union(f, cylindre((TROU[0], TROU[1], 0), (TROU[0], TROU[1], .115), .225, .01), r=.02), cylindre((TROU[0], TROU[1], -1), (TROU[0], TROU[1], 1), .098, 0), r=.01)')
r('OEIL_B, OEIL_H = (-.64, -.12), (.05, .585)', 'TROU = (-.56, 2.93)                               # trou de l\'ame ou passe le collier de la tresse [P]\nOEIL_B, OEIL_H = (-.64, -.12), (.05, .585)')
r('-.01, -.88, .29, .505); f = lambda', '-.01, -.88, .29, .505, trou=True); f = lambda')
r('"BAS_COMPAS_HAUT", 3950, M=K.T2H @ MH)', '"BAS_COMPAS_HAUT", 4000, M=K.T2H @ MH, vif=.014)'); r('"BAS_COMPAS_BAS", 3950, M=K.T2H @ MB)', '"BAS_COMPAS_BAS", 4000, M=K.T2H @ MB, vif=.014)'); r('"BAS_COLLIER", 3700)', '"BAS_COLLIER", 3700, vif=.016)')
# ---- pivots
r('(x1, R_AXE_INT)], y, z, 22, "acier_nu", ferme=True)', '(x1, R_AXE_INT)], y, z, 20, "acier_nu", ferme=True)'); r('for u, q in P][::c], y, z, 24, "mastic_noir"', 'for u, q in P][::c], y, z, 20, "mastic_noir"')
r('tige(-.16, -.09, R_AXE_INT + .006, 18, "acier_phosphate")', 'tige(-.16, -.09, R_AXE_INT + .006, 14, "acier_phosphate")'); r('tige(.05, .14, .13, 10, "acier_nu").T(M)', 'tige(.05, .14, .13, 8, "acier_nu").T(M)')
r('(.82, .33), (1.10, .31), (1.10, 0)], YG, ZG, 28, "acier_nu", seuil=20)', '(.82, .29), (.98, .27), (.98, 0)], YG, ZG, 26, "acier_nu", seuil=20)'); r('(.022, .285)], YG, ZG, 28, "acier_nu", ferme=True)', '(.022, .285)], YG, ZG, 26, "acier_nu", ferme=True)')
# ---- fourche
coupe('    A = np.array([(0, 8.90, 0), (1.2, 8.90, 0)', 'P = souple(A, .22)', '''    A = np.array([(0, 8.86, 0), (1.15, 8.86, 0), (1.50, 8.875, 0), (1.90, 8.90, 0), (2.44, 8.80, 0), (3.06, 8.48, .0), (3.46, 8.09, .01), (3.70, 7.69, .02), (3.86, 7.23, .03), (XB - .02, 6.75, .045), (XB, 6.2, .07), (XB, 5.0, .14), (XB, 3.4, .21), (XB, 1.7, .27), (XB, .75, ZE)]); r = [1.06, 1.06, 1.045, 1.0, .985, .955, .94, .935, .93, .925, .92, RB, RB, RB, RB]
    ''')
coupe('    tete = cylindre((0, Y0F, 0), (0, Y1F, 0), R_TETE, .11)', '    evase = capsule(', '''    tete = cylindre((0, Y0F, 0), (0, Y1F, 0), R_TETE, .05); a = np.radians(np.arange(100, -1, -14)); y0 = 8.216                         # dessous du nez : plan usine puis arrondi du barillet [P]
    nez = adouci([(Y1F - .02, .4), (Y1F - .04, .95), (9.64, 2.42), (9.36, 2.95)] + [(YB - (YB - y0) * math.cos(t), ZB + .63 * math.sin(t)) for t in a] + [(y0, 2.40), (y0, .4)], [0, .3, .32, .35] + [0] * (len(a) + 2), 12)
    bec = prisme(enveloppe([(0, 0, R_TETE - .01), (1.33, 0, .28)], 44), AXEY, Y0F, Y0F + .40, .05)                                       # la face du dessous finit en pointe sous le bras [P]
    f = union(union(tete, bec, r=.03), prisme(nez, PYZ, -1.10, 1.10, .04), r=.04)
    cone = lambda P: (8.128 + .16 * (np.hypot(P[:, 0], P[:, 2]) - R_TETE) - P[:, 1]) / 1.013                                             # croissant en leger relief, entre la paroi et le dessous du nez [P]
    f = union(f, inter(cylindre((0, 8.05, .79), (0, 8.40, .79), 1.095, 0), cone), r=.0)
    P, r = ligne_bras(); f = union(f, boudin(P, r), r=.06)                                                                                # le bras rejoint la tete par une vallee nette [P]
''')
r('zones=[(fond, "fonte_grise")])', 'zones=[(fond, "soute_blanc")], vif=.016)')
r('(-1.60, YE - R_MOYEU - .03, -1.60), (X1M + .02, Y1F + .05, 3.18), "BAS_FOURCHE", 6600', '(-1.613, YE - R_MOYEU - .037, -1.587), (X1M + .02, Y1F + .05, 3.18), "BAS_FOURCHE", 6600')
# ---- essieu
r('(b - .10, .47)], YE, ZE, 28, "acier_nu", ferme=True)', '(b - .10, .47)], YE, ZE, 26, "acier_nu", ferme=True)')
r('[(1.895, ri), (1.895, .69), (1.91, .71), (1.955, .71), (1.99, .76), (e - .15, .955), (e - .135, .985), (e - .02, .985), (e, .965), (e, ri)], YE, ZE, 28,', '[(1.895, ri), (1.895, .70), (1.955, .71), (1.99, .76), (e - .15, .955), (e - .135, .985), (e - .02, .985), (e, .965), (e, ri)], YE, ZE, 26,')
r('(a, .88), (a + .21, .87), (a + .21, .70), (a + .17, .69), (a + .17, ri)], YE, ZE, 30,', '(a, .88), (a + .21, .87), (a + .21, .70), (a + .17, .69), (a + .17, ri)], YE, ZE, 28,')
# ---- mastics
r('return mastic(union(*L, bout, r=.03), (-.62, 12.6, 1.55), (2.05, 14.4, 3.5), "BAS_MASTIC_COLLIER", 1350)', 'return morceaux([(union(*L, r=.03), (-.62, 12.6, 2.8), (.62, 14.4, 3.5), 960), (bout, (1.8, YH - .55, ZH - .55), (2.03, YH + .55, ZH + .55), 240)], "BAS_MASTIC_COLLIER", "mastic_noir")')
r('cone = tourne([(.79, 0), (.79, .425), (.86, .42), (1.02, .36), (1.17, .28), (1.29, .19), (1.345, .10), (1.36, 0)], repere((0, y, z), UX, UY), .0); L = [bosse(bosse(cone, .016, 6.0, 1.9), .009, 15.0, .6)]',
  'cone = tourne([(.795, 0), (.795, .415), (.87, .415), (1.0, .39), (1.13, .34), (1.25, .265), (1.335, .175), (1.385, .085), (1.40, 0)], repere((0, y, z), UX, UY), .0); d = .62; L = [(bosse(bosse(cone, .018, 6.0, 1.9), .008, 15.0, .6), (.72, y - d, z - d), (1.47, y + d, z + d), 460)]')
r('L.append(moins(bosse(cylindre((a, y, z), (b, y, z), q, .012), .014, 8.0, g), cylindre((-3, y, z), (3, y, z), .42, 0)))', 'L.append((moins(bosse(cylindre((a, y, z), (b, y, z), q, .012), .014, 8.0, g), cylindre((-3, y, z), (3, y, z), .42, 0)), (a - .06, y - d, z - d), (b + .06, y + d, z + d), 190))')
r('return mastic(union(*L, r=.0), (-.78, y - .62, z - .62), (1.42, y + .62, z + .62), "BAS_MASTIC_GENOU", 1350, pas=.028)', 'return morceaux(L, "BAS_MASTIC_GENOU", "mastic_noir", pas=.025)')
r('dome = bosse(dome, .009, 16.0, 2.9); cos =', 'dome = bosse(dome, .005, 16.0, 2.9); cos =')
r('return mastic(union(dome, cos, an, bout, goutte, r=0), (-1.1, Y0F - .06, -1.1), (2.0, 9.6, 3.5), "BAS_MASTIC_TETE", 1300)', 'return morceaux([(union(dome, cos, r=.02), (-.45, 8.55, 2.8), (.5, 9.6, 3.5), 460), (an, (-1.1, Y0F - .06, -1.1), (1.1, Y0F + .25, 1.1), 560), (bout, (1.8, YB - .55, ZB - .55), (1.99, YB + .55, ZB + .55), 220), (goutte, (1.0, 8.24, 2.7), (1.2, 8.7, 3.1), 70)], "BAS_MASTIC_TETE", "mastic_noir")')
# ---- tresse
coupe("def tresse_haut():", "def tresse_tete():", '''def _oeil(L, x, f, q=.555, bas=False):
    """Point du ruban contre l'oeil du compas superieur, a l'angle f (degres) mesure depuis la branche, du cote de l'autre branche."""
    a = math.radians(f); return pb(x, L - q * math.cos(a), -q * math.sin(a)) if bas else ph(x, L - q * math.cos(a), q * math.sin(a))


def tresse_haut():
    """Tresse sous le compas superieur : du collier tournant au collier translucide, puis contre l'arriere du genou."""
    return ruban([ph(.05, .95, .50), ph(.16, 1.5, .52), ph(.50, 2.2, .43), ph(.93, 2.95, .36), ph(.98, 3.5, .36), ph(.72, 4.15, .39), ph(.46, 4.70, .42), _oeil(LH, .42, 56, .565), _oeil(LH, .42, 75, .565)])


def tresse_bas():
    """Suite de la tresse : du genou elle descend en biais derriere le compas inferieur, sort au bord droit dans son manchon noir, sous le collier, puis fait une boucle vers la tete de fourche."""
    P = [_oeil(LB, .42, -14, .55, True), pb(.417, 4.64, -.03), pb(.172, 4.187, -.20), pb(0, 3.78, -.31), pb(-.40, 3.36, -.37), pb(-.95, 3.08, -.385), pb(-1.32, 2.92, -.33), pb(-1.47, 2.76, -.20), pb(-1.45, 2.50, -.30), pb(-1.05, 2.18, -.62), pb(-.45, 1.90, -.86), pb(-.05, 1.62, -.92), pb(.04, 1.35, -.78)]
    return ruban(P) + balaye(souple([pb(-1.33, 2.915, -.32), pb(-1.475, 2.755, -.20), pb(-1.46, 2.55, -.265)], .15), .098, 8, "caoutchouc_noir")


''')
# ---- colliers : la section du metal donne le tour exact
coupe("def lien(M, pts", "_A = [((0, 0)", '''def tour(champ, o, t, fils=(), jeu=.028, n=20, larg=.17, e=.045, fin="teflon"):
    """Collier translucide serre autour d'un bras de compas. champ : metal dans le repere du compas ; o : trou de l'ame ; t : direction du bras dans le plan de l'ame. La boucle est l'enveloppe convexe de la section du metal
    (et des fils tenus, donnes par (x, s, w, rayon)), un jeu en plus. Rend la piece, dans le repere du compas, et le repere de la boucle (x le long du bras, y vers le bord exterieur)."""
    t = norme(np.array([t[0], t[1], 0.0])); v = np.array([t[1], -t[0], 0.0]) * (1 if o[0] > 0 else -1); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = t, v, np.cross(t, v), (o[0], o[1], 0)
    Y, Z = np.meshgrid(np.arange(0, 1.3, .02), np.arange(-.9, .9, .02), indexing="ij"); Q = np.stack([0 * Y.ravel(), Y.ravel(), Z.ravel(), 0 * Y.ravel() + 1], 1); P = (Q @ M.T)[:, :3]; d = champ(P)
    for x, s, w, r in fils: d = np.minimum(d, np.linalg.norm(P - [x, s, w], axis=1) - r)
    G = sorted(set(map(tuple, np.round(Q[d < jeu][:, 1:3], 4)))); H = []
    for L in (G, G[::-1]):                                                                                                               # enveloppe convexe, chaine monotone
        h = []
        for q in L:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0: h.pop()
            h.append(q)
        H += h[:-1]
    H = np.array(H + [H[0]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]; u = np.linspace(0, l[-1], n + 1); C = np.stack([np.interp(u, l, H[:, 0]), np.interp(u, l, H[:, 1])], 1)
    return balaye(np.c_[0 * u, C], 1.0, 6, fin, bouts=True, aplat=(larg / 2, e / 2, (1.0, 0, 0))).T(M), M


def bord(s, haut=False):
    """|x| du bord exterieur du bras oblique, a l'abscisse s."""
    g = -.88 if haut else -.93; return -(g + (g + 1.885) / 2.95 * (s - 4.42))


def colliers_haut():
    """Collier translucide du compas superieur : il sort du trou de l'ame, passe sur le bras gauche ; grosse tete ronde a l'exterieur [P]."""
    q, _ = tour(champ_haut(), (-TROU[0], TROU[1]), (-.3225, .9466), [(.95, 3.06, .36, .05)]); x = bord(3.22, True)
    tete = revolution([(0, 0), (0, .10), (.05, .15), (.12, .155), (.18, .11), (.21, 0)], 12, "teflon", seuil=60).T(repere((x + .01, 3.23, -.13), (.93, .33, -.10), UZ)); return (q + tete).T(MH)


def colliers_bas():
    """Collier translucide du compas inferieur : du trou de l'ame, il recouvre le bord droit et serre la tresse derriere ; son bout large remonte le long du bord [P]."""
    q, _ = tour(champ_bas(), TROU, (.308, .951), [(-.95, 3.08, -.385, .05), (-1.25, 3.0, -.35, .07)]); b = lambda s, d, w: (-bord(s) - d, s, w)
    bout = balaye(souple([b(3.02, .075, .02), b(3.3, .07, .04), b(3.6, .06, .05), b(3.92, .055, .05)], .3), 1.0, 6, "teflon", aplat=(.115, .024, (0, 0, 1.0)))
    return (q + bout + bloc(rect(.24, .20, .03), 0, .12, .02, "teflon").T(repere((-1.02, 3.09, -.40), (0, 0, -1.0), (.95, -.31, 0)))).T(MB)


''')
open(p, "w", encoding="utf-8").write(s); print("ok")
