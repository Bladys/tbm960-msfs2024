p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:110]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
def coupe(a, b, t):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + t + s[j:]

r("import fonte as fd\n", "import finitions\nimport fonte as fd\n")
r('X_PIED = (1.21, 1.90)                             # |X| des pieds des compas [P]\n', 'X_PIED = (1.21, 1.90)                             # |X| des pieds des compas [P]\nTRESSE = "tresse_brune" if "tresse_brune" in finitions.F else "tresse_metal"            # la vraie tresse est ternie, brun olive ; finition absente de la palette commune\n')
# ---- index : le dos reste devant la paroi de la jupe
r("x, z0, z1, y0, y1 = .315, 2.36, 2.97, 13.95, 14.92", "x, z0, z1, y0, y1 = .315, 2.53, 2.97, 13.95, 14.92")
r('relevees sur le TBM 960 de 2024', 'relevees sur le TBM 960 de 2024') if 'relevees sur le TBM 960 de 2024' in s else None
# ---- tube tournant
r('o = objet(revy(P, 26, "alu_brut", ferme=True, fins=fins).T(K.T2H), "tube")', 'o = objet(revy(P, 22, "alu_brut", ferme=True, fins=fins).T(K.T2H), "tube")')

# ---- forgeages : pieds releves sur la photo de cote la plus nette, plus de petites pastilles, chambrage propre a chaque branche
r('def forge(L, oeil, col, gauche, e, av=.445, trou=False, pave_=False):', 'def forge(L, oeil, col, gauche, e, av=.445, pied=(.585, 0, -.12), rc=.435, trou=False, pave_=False, haut=False):')
r('e : demi-epaisseur courante des bords ; av : hauteur des grandes pastilles."""', 'e : demi-epaisseur courante des bords ; av : hauteur des grandes pastilles ; pied : rayon et centre (s, w) du bossage ; rc : rayon du chambrage."""')
coupe("    C = [(1.885, .38), (1.935, 1.50)", "    d = .29; pc = col - .235", '''    bout = [(col, 4.785), (-.20, 4.785), (-.20, 4.60), (-.44, 4.60), (-.44, 4.785), (g(4.785), 4.785)] if haut else [(col, 4.785), (g(4.785), 4.785)]                       # encoche devant la rainure de la tresse
    C = [(1.885, .38), (1.935, 1.50), (col, D - col)] + bout + [(-1.885, 1.47), (-1.86, .38), (-1.26, .38)] + arche[1:-1] + [(1.26, .38)]; ceinture = adouci(C, [0, 1.3, .40] + [0] * len(bout) + [.7, 0, 0] + [.12] * (len(arche) - 2) + [0], 13)
''')
coupe("    for c in (1, -1):                                                                                                                  # pieds", "    ox = (oeil[0] + oeil[1]) / 2;", '''    rp, sp, wp = pied
    for c in (1, -1):                                                                                                                  # pieds : bossage rond, une grande pastille plate du cote w > 0 [P]
        bos = union(cylindre((c * x0, 0, 0), (c * x1, 0, 0), av - .012, .045), cylindre((c * x0, sp, wp), (c * x1, sp, wp), rp, .045), r=.05)
        if haut: bos = inter(bos, plan((0, -.692 * .60, -.722 * .60), (0, -.692, -.722)), r=.03)                                       # arriere dans le prolongement de l'oreille
        f = union(f, bos, r=.14); f = union(f, cylindre((c * xm, .07, .05), (c * xm, .07, av), .305, .014), r=.025)
''')
r("(c * 3, 0, 0), .50, 0), r=.012)                                                 # chambrage du bout de l'axe", "(c * 3, 0, 0), rc, 0), r=.012)                                                  # chambrage du bout de l'axe")
coupe("def champ_haut():", "def compas(haut):", '''X_TRESSE = .32                                    # la tresse passe le genou au milieu de l'oeil du compas superieur [P] [E]


def champ_haut():
    m, C = forge(LH, (-OEIL_H[1], -OEIL_H[0]), -.01, -.88, .29, .56, (.59, -.045, -.05), .50, trou=True, haut=True); f = lambda P: m(P * [-1.0, 1.0, -1.0])                 # demi-tour autour de s : grandes pastilles dessus
    o = prisme(enveloppe([(0, 0, .595), (.44, .83, .30)], 40), PYZ, 1.47, X_PIED[1], .035)                                             # oreille percee, dans le prolongement du pied gauche seulement [P]
    f = union(f, o, r=.12); f = moins(f, cylindre((1, .43, .82), (3, .43, .82), .115, 0), r=.012); f = moins(f, cylindre((-3, 0, 0), (3, 0, 0), R_AXE + .012, 0)); f = moins(f, cylindre((X_PIED[1] - .055, 0, 0), (3, 0, 0), .50, 0), r=.012)

    def rainure(P):                                                                                                                    # gorge derriere l'oeil : la tresse y tourne autour du boulon quand le genou se ferme [E]
        x, s, w = P.T; u = LH - s; return np.maximum(np.maximum(np.abs(x - X_TRESSE) - .105, np.abs(np.hypot(u, w) - .55) - .072), -(w * .857 + u * .515))
    return moins(f, rainure, r=.012), ceinture(C, True)


''')
coupe("def compas(haut):", "# ================================================================== 6. boulons", '''def compas(haut):
    f, q = champ_haut() if haut else champ_bas(); L, w = (LH, -1) if haut else (LB, 1); xm = sum(X_PIED) / 2; soin = [((c * xm, .07, w * .45), .36) for c in (1, -1)] + [((-w * abs(TROU[0]), TROU[1], 0), .16)] + ([((1.68, .43, .85), .36), ((X_TRESSE, LH - .45, .15), .22)] if haut else [])
    return coulee([(f, (-1.97, -.78, -.80), (1.97, L + .58, 1.22 if haut else .56), 3640 if haut else 3480)], "BAS_COMPAS_HAUT" if haut else "BAS_COMPAS_BAS", M=K.T2H @ (MH if haut else MB), plaques=[q], soin=soin)


''')

# ---- axes des pivots
coupe("def axe_pivot(y, z, x0, x1, xi):", "def boulon_genou():", '''def axe_pivot(y, z, x0, x1, xi, rj, off, rc, pas):
    """Axe creux d'un pivot : bouts a deux diametres, graisseur au fond du trou gauche [E], mastic du chambrage ; entre les pieds et la piece centrale (demi-largeur xi), rondelle d'acier entre deux cordons noirs (rayon rj, decales de off).
    rc : rayon du chambrage ; pas : profondeur du premier diametre. Releve sur la photo de cote la plus nette."""
    m, a, n = "mastic_noir", "acier_nu", "acier_phosphate"; ri = R_AXE_INT; t = .212
    p = revx([(x0 + .5, 0), (x0 + .5, t), (x0 + pas, t), (x0 + pas, ri - .008), (x0, ri), (x0, R_AXE - .025), (x0 + .025, R_AXE), (x1 - .025, R_AXE), (x1, R_AXE - .025), (x1, ri), (x1 - pas, ri - .008), (x1 - pas, t), (x1 - .5, t), (x1 - .5, 0)], y, z, 20, a, fins=[n, n] + [a] * 9 + [n, n])
    p = p + graisseur((x1 - .51, y, z), UX); b0, b1 = xi + .008, X_PIED[0] - .008; d = b1 - b0
    P = [(b0, R_AXE + .01), (b0, rj - .008), (b0 + .33 * d, rj), (b0 + .35 * d, rj - .045), (b0 + .65 * d, rj - .045), (b0 + .67 * d, rj - .002), (b1, rj - .010), (b1, R_AXE + .01)]
    for c in (1, -1):
        j = revx([(c * u, q) for u, q in P][::c], y, z, 20, m, ferme=True, fins=[m, m, m, a, m, m, m, m]); e = j.v - [0, y, z]; R = np.hypot(e[:, 1], e[:, 2]); h = R > R_AXE + .04; w = 1 + np.where(h, .014 * _onde(j.v, 9.0, c + y), 0)
        j.v = np.stack([j.v[:, 0], y + e[:, 1] * w + h * off[0], z + e[:, 2] * w + h * off[1]], 1); p = p + j
        u1 = (x1 if c > 0 else -x0) - .03; k = revx([(c * u, q) for u, q in ((1.86, R_AXE - .01), (1.86, rc - .004), (1.892, rc - .004), (u1, R_AXE + .004), (u1, R_AXE - .01))][::c], y, z, 20, m, ferme=True)
        p = p + froisse_x(k, .008, 9.0, c + z, lambda v: abs(abs(v[:, 0]) - 1.86) < 1e-6)
    return p


def froisse_x(p, a, k, g, fixe):
    """Cordon pose a la main autour d'un bout d'axe : petite onde suivant X."""
    p.v = p.v + np.stack([a * _onde(p.v, k, g) * ~fixe(p.v), 0 * p.v[:, 0], 0 * p.v[:, 0]], 1); return p


def boulon_haut(): return axe_pivot(YH, ZH, -1.90, 1.985, 1.05, .67, (0, 0), .50, .10)


def boulon_bas(): return axe_pivot(YB, ZB, -1.90, 1.97, 1.10, .60, (.078, -.045), .435, .04)


''')
# le six pans plein sert encore au boulon de la tete et a la vis de l'ecrou d'essieu
i = s.index("def boulon_genou():"); s = s[:i] + '''def ecrou6(plat, h, fin, n=6):
    """Six pans plein, ferme, arete haute cassee."""
    R = plat / math.sqrt(3); return colonne([polaire(R, 60 * i) for i in range(n)], [(0, 0), (h - .04, 0), (h, .04)], [fin] * 2)


''' + s[i:]
# ---- fourche : le conge du bras ne depasse pas le dessus de la tete
r("    evase = capsule((XB, 3.6, .20)", "    f = inter(f, plan((0, Y1F, 0), (0, 1, 0)), r=.03) if False else f\n    evase = capsule((XB, 3.6, .20)")
r("    f = inter(f, plan((0, Y1F, 0), (0, 1, 0)), r=.03) if False else f\n    evase", "    evase")
r("return np.maximum(q, np.minimum(a, b)) - np.hypot(np.maximum(q - a, 0), np.maximum(q - b, 0))\n", "u = np.maximum(q, np.minimum(a, b)) - np.hypot(np.maximum(q - a, 0), np.maximum(q - b, 0)); return fd._i2(u, Q[:, 1] - Y1F, .03)        # rase au plan du dessus\n")
# ---- mastic : les bourrelets des axes sont passes dans les boulons
coupe("    bout = bosse(moins(cylindre((1.86, YH, ZH)", "    return coulee([(union(*L, r=.03)", "")
r(", 960), (bout, (1.8, YH - .55, ZH - .55), (2.03, YH + .55, ZH + .55), 240)]", ", 960)]")
r("cordons des deux fentes, bourrelet au bout gauche de l'axe.", "cordons des deux fentes.")
coupe("    bout = bosse(moins(cylindre((1.86, YB, ZB)", "    goutte = bosse(", "")
r("(bout, (1.8, YB - .55, ZB - .55), (1.99, YB + .55, ZB + .55), 220), ", "")
r("coulure du nez, bourrelet au bout gauche de l'axe bas.", "coulure du nez, cordon du dessus autour du tube.")

# ---- tresse
coupe("def ruban(points, l=.17", "def cosse(", '''def tresse(points, l=.165, e=.05, tol=.007, n=6):
    """Tresse plate etamee : section aplatie le long d'une courbe lisse, grand axe suivant X au depart ; les points qui n'apportent rien sont retires."""
    P = souple(points, .10); garde = [0, len(P) - 1]; pile = [(0, len(P) - 1)]
    while pile:
        a, b = pile.pop()
        if b - a < 2: continue
        t = norme(P[b] - P[a]); q = P[a + 1:b] - P[a]; d = np.linalg.norm(q - np.outer(q @ t, t), axis=1); i = int(d.argmax())
        if d[i] > tol: garde.append(a + 1 + i); pile += [(a, a + 1 + i), (a + 1 + i, b)]
    return balaye(P[sorted(garde)], 1.0, n, TRESSE, aplat=(l / 2, e / 2, UX))


def arc_t(c, q, a0, a1, x, n):
    """Arc autour d'un pivot c = (Y, Z) de la jambe ; angles au-dessus de l'horizontale, vers l'avant."""
    return [(x, c[0] + q * math.sin(a), c[1] + q * math.cos(a)) for a in np.radians(np.linspace(a0, a1, n))]


''')
r('fin="tresse_metal"):\n    """Cosse sertie', 'fin=TRESSE):\n    """Cosse sertie'); r('[(-.012, .01), (.0, 0), (.085, 0), (.10, .02)], ["tresse_metal"] * 3)', '[(-.012, .01), (.0, 0), (.085, 0), (.10, .02)], [fin] * 3)')
coupe("def tresse_collier():", "# ================================================================== 10. petites pieces", '''# La tresse est faite de quatre morceaux rigides, un par groupe. Autour de chaque pivot et du genou, deux morceaux voisins suivent le meme arc, centre sur l'axe : elle reste continue sur toute la course.
def tresse_collier():
    """Depart de la tresse : cosse sous l'ecrou noye de l'index, puis arc devant la patte, centre sur le pivot superieur."""
    return revolution([(0, 0), (0, .16), (.09, .16), (.11, .14), (.11, 0)], 14, "acier_phosphate").T(repere((0, 13.44, 3.02), UZ, UX)) + cosse((0, 13.60, 3.12), (0, -1.0, 0), UZ) + tresse([(0, 13.34, 3.165), (0, 13.25, 3.205)] + arc_t((YH, ZH), 1.07, -7, -55, .02, 6))


def ph(x, s, w): return tuple((MH @ np.array([x, s, w, 1.0]))[:3])
def pb(x, s, w): return tuple((MB @ np.array([x, s, w, 1.0]))[:3])


def _oeil(L, x, f, q=.55, bas=False):
    """Point de la tresse autour du genou, a l'angle f (degres) mesure depuis la branche, du cote de l'autre branche."""
    a = math.radians(f); return pb(x, L - q * math.cos(a), -q * math.sin(a)) if bas else ph(x, L - q * math.cos(a), q * math.sin(a))


def tresse_haut():
    """Tresse sous le compas superieur : arc du pivot, ventre, collier translucide du bras gauche, puis retour en biais derriere le genou."""
    a = [ph(.04, 1.085 * math.cos(t), 1.085 * math.sin(t)) for t in np.radians(np.linspace(-5, 44, 6))]
    return tresse(a + [ph(.06, .78, .87), ph(.08, .88, .96), ph(.09, 1.05, 1.0), ph(.14, 1.35, .98), ph(.24, 1.70, .84), ph(.40, 2.05, .66), ph(.60, 2.40, .48), ph(.93, 2.95, .36), ph(.98, 3.50, .36), ph(.72, 4.15, .39), ph(.40, 4.68, .42)] + [_oeil(LH, X_TRESSE, f, .565) for f in (56, 65, 74)])


def tresse_bas():
    """Suite de la tresse : du genou elle descend en biais derriere le compas inferieur jusqu'au collier du bord droit, puis forme une boucle gainee de noir et revient devant la tete de fourche, en arc autour du pivot inferieur."""
    x = X_TRESSE; A = [_oeil(LB, x, f, .55, True) for f in (50, 36, 22, 8, -6, -20)] + [pb(x, 4.88, .245), pb(x, 4.80, .27), pb(x - .005, 4.70, .19), pb(.27, 4.44, -.05), pb(.13, 4.15, -.19), pb(-.02, 3.86, -.312), pb(-.42, 3.40, -.355), pb(-.95, 3.08, -.385), pb(-1.32, 2.92, -.33)]
    G = [pb(-1.30, 2.93, -.335), pb(-1.47, 2.72, -.25), pb(-1.38, 2.46, -.40), pb(-1.22, 2.10, -.62), pb(-1.02, 1.80, -.87), pb(-.86, 1.60, -1.05), pb(-.66, 1.35, -1.17), pb(-.48, 1.10, -1.22), pb(-.32, .85, -1.20)]
    F = [pb(-.35, .89, -1.205), pb(-.20, .68, -1.15), pb(-.10, .56, -1.04), pb(-.04, .55, -.90)] + [pb(x_, 1.018 * math.cos(t), -1.018 * math.sin(t)) for x_, t in zip(np.linspace(0, .03, 5), np.radians(np.linspace(51, 15, 5)))]
    return tresse(A) + tresse(F) + balaye(allege(souple(G, .12), 11, .6), .105, 8, "caoutchouc_noir")


def tresse_tete():
    """Arrivee de la tresse : seconde cosse, sur l'ecrou noye dans la fenetre de la tete, et arc centre sur le pivot inferieur."""
    return cosse((.03, 9.06, 3.09), (0, 1.0, -.10), (0, .10, 1.0)) + tresse([(.03, 9.30, 3.115), (.03, 9.45, 3.18)] + arc_t((YB, ZB), 1.0, 44, 79.5, .03, 5))


''')
r("def ruban(", "def ruban(") if "def ruban(" in s else None

# ---- petites pieces
coupe("def graisseurs(haut):", "# ================================================================== liste des pieces", "")
r("colliers_bas() + graisseurs(False) + marque_forge(), \"Collier translucide, graisseurs et marque de forge du compas inférieur\"", "colliers_bas() + marque_forge(), \"Collier translucide et marque de forge du compas inférieur\"")
r('"Axe creux du compas supérieur et ses entretoises"', '"Axe creux du compas supérieur, son graisseur et ses joints"'); r('"Axe creux du compas inférieur et ses entretoises"', '"Axe creux du compas inférieur, son graisseur et ses joints"')
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
