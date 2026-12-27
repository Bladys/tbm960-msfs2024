S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"
t = open(S, encoding="utf-8").read()


def bloc(debut, fin, neuf):
    global t
    i = t.index(debut); j = t.index(fin, i + len(debut)); t = t[:i] + neuf.strip("\n") + "\n\n\n" + t[j:]


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (a[:90], t.count(a)); t = t.replace(a, b)


# ------------------------------------------------------------------ plaque percee
bloc("def plaque(C, z0, z1, c, poches=(), fin=", "# ------------------------------------------------------------------ boulonnerie", '''
def plaque(C, z0, z1, c, poches=(), fin="train_blanc", trous=()):
    """Plaque chanfreinee, avec des poches borgnes ouvertes vers z1 : [(contour, niveau du fond, conge)], et des percages traversants."""
    ccw = lambda a: [tuple(q) for q in (a if aire(a) > 0 else a[::-1])]; C = ccw(C); Q = rentre(C, c); P = [(ccw(a), zf, r) for a, zf, r in poches]; B = [ccw(a) for a in trous]
    p = bandes([(z0, Q), (z0 + c, C), (z1 - c, C), (z1, Q)], 3000, fin) + couvercle(Q, z1, [a for a, _, _ in P] + B, fin) + couvercle(Q, z0, B, fin, 200)
    for i, a in enumerate(B):
        p = p + bandes([(z1, a), (z0, a)], 7000 + 100 * i, fin)
    for i, (a, zf, r) in enumerate(P):
        N = [(z1, a), (z1 - .022, rentre(a, .018)), (zf + r, rentre(a, .035))] + [(zf + r * (1 - math.sin(u)), rentre(a, .035 + r * (1 - math.cos(u)))) for u in (math.pi / 6, math.pi / 3, math.pi / 2)]
        p = p + bandes(N, 5000 + 500 * i, fin) + couvercle(N[-1][1], zf, (), fin, 400 + 20 * i)
    return p
''')
# ------------------------------------------------------------------ boulonnerie allegee
bloc("def goupille_v2(", "def filetage(", '''
def goupille_v2(z, d, a=43.0):
    """Goupille fendue d'un ecrou a creneaux : tige transversale et branche rabattue."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return rond(-1.02 * d, 1.08 * d, .10 * d, 4, "inox").T(repere((0, 0, z), (c, s, 0))) + rond(0, .62 * d, .085 * d, 4, "inox").T(repere((1.02 * d * c, 1.02 * d * s, z), (-.35, .5, -.9)))


def boulon(l, d=.25, plat=None, h=None, ecrou_="creneaux", fin="visserie", fin_e=None, tourne_=0.0):
    """Boulon complet : tete six pans, rondelles, fut, ecrou a creneaux goupille ou ecrou frein."""
    plat = plat or 1.75 * d; h = h or .62 * d; e = .05; fe = fin_e or fin; rr = .60 * plat; p = six_pans(plat, h, fin=fin).T(tra(0, 0, -e) @ rot("X", 180) @ rot("Z", tourne_)) + rondelle(-e, rr, e - .004, fin=fin) + rond(-.02, l + .02, d / 2, 8, fin)
    z = l + .004; p = p + rondelle(z, rr, .05, fin=fin); z += .05
    if ecrou_ == "creneaux":
        return p + six_pans(plat, .55 * d, fin=fe).T(tra(0, 0, z) @ rot("Z", 13)) + creneaux(z + .55 * d - .012, d, .40 * d, fe).T(rot("Z", 13)) + rond(z + .5 * d, z + 1.16 * d, .44 * d, 7, fin) + goupille_v2(z + .76 * d, d)
    return p + six_pans(plat, .62 * d, fin=fe).T(tra(0, 0, z) @ rot("Z", 13)) + revolution([(z + .60 * d, 0), (z + .60 * d, .76 * d), (z + .98 * d, .70 * d), (z + 1.06 * d, .58 * d), (z + 1.06 * d, 0)], 9, fe, seuil=30) + rond(z + d, z + 1.42 * d, .44 * d, 7, fin)
''')
rem('def filetage(z0, z1, d, n=9, fin="visserie", pas=.10):', 'def filetage(z0, z1, d, n=8, fin="visserie", pas=.125):')
bloc("def sertissage(", "# ================================================================== 1. bague", '''
def sertissage(M, z, r, n=6, a0=0.0, fin="train_blanc", ouv=27.0, l=.05, h=.024):
    """Coups de sertissage autour d'un roulement : petites levres relevees vers l'exterieur, a faible distance de la bague."""
    q = Piece(); r = r + .016
    for k in range(n):
        a = a0 + 360 / n * k; q = q + extrusion([polaire(r + l, a - ouv / 2), polaire(r + l, a + ouv / 2), polaire(r, a + ouv / 2), polaire(r, a - ouv / 2)], z - .02, z + h, fin=fin)
    q.v = np.array(q.v, float); m = (q.v[:, 2] > z) & (np.hypot(q.v[:, 0], q.v[:, 1]) < r + l / 2); q.v[m, 2] = z + .003; return q.T(M)
''')
# ------------------------------------------------------------------ amortisseur : revolutions allegees
rem("C = enveloppe([(b, a, .275) for a, b in TROUS_BRIDE], 16)", "C = enveloppe([(b, a, .275) for a, b in TROUS_BRIDE], 18)")
rem('''    P = [(h - .02, 0), (h - .02, .50), (h + .025, .49), (h + .05, .31), (h + .09, .265), (ya - .60, .265), (ya - .24, .215), (ya - .235, .210), (ya + .235, .210), (ya + .25, .20), (ya + .25, .145), (ya + .335, .145), (ya + .335, .205), (ya + .35, .215), (ya + .425, .215), (ya + .44, .195), (ya + .44, 0)]
    F = ["acier_nu"] * 5 + ["mastic_creme"] * 2 + ["acier_poli"] * 2 + ["acier_nu"] + ["cadmium_jaune"] * 2 + ["acier_usine"] * 4; p = p + revolution(P, 18,''', '''    P = [(h - .02, 0), (h - .02, .50), (h + .025, .49), (h + .05, .31), (h + .09, .265), (ya - .60, .265), (ya - .24, .213), (ya + .235, .210), (ya + .25, .145), (ya + .335, .145), (ya + .345, .213), (ya + .425, .213), (ya + .44, .195), (ya + .44, 0)]
    F = ["acier_nu"] * 5 + ["mastic_creme"] + ["acier_poli"] + ["acier_nu"] + ["cadmium_jaune"] * 2 + ["acier_usine"] * 3; p = p + revolution(P, 18,''')
rem('''(h1 - .01, .285), (h1 + .01, .272), (h1 + .10, .222), (h1 + .20, .175), (h2, .156), (h2 + .004, .152), (h3 - .03, .152), (h3, .125), (h3, 0)], 18, "acier_chaud", seuil=40, fins=["acier_chaud"] * 8 + ["acier_poli"] * 3)''', '''(h1, .280), (h1 + .10, .222), (h1 + .20, .175), (h2, .154), (h3 - .03, .152), (h3, .125), (h3, 0)], 18, "acier_chaud", seuil=40, fins=["acier_chaud"] * 6 + ["acier_poli"] * 3)''')
rem('''    q = revolution([(.24, 0), (.24, .135), (.36, .150), (.44, .235), (.52, .245), (.54, .305), (.57, .318), (f - .32, .318), (f - .30, .29), (f - .26, .29), (f - .24, .318), (f - .05, .318), (f - .02, .30), (f - .02, .19), (f + .03, .175), (f + .03, 0)], 20, "anodise_gris", seuil=30, fins=["acier_usine"] * 4 + ["alu_brut"] + ["anodise_gris"] * 3 + ["alu_brut"] * 5 + ["caoutchouc_noir"] * 2)''', '''    q = revolution([(.24, 0), (.24, .135), (.36, .150), (.44, .235), (.53, .245), (.55, .305), (.57, .318), (f - .32, .318), (f - .28, .29), (f - .24, .318), (f - .05, .318), (f - .02, .30), (f - .02, .19), (f + .03, .175), (f + .03, 0)], 18, "anodise_gris", seuil=30, fins=["acier_usine"] * 4 + ["alu_brut"] + ["anodise_gris"] * 3 + ["alu_brut"] * 4 + ["caoutchouc_noir"] * 2)''')
rem('''(.125, ra + .028), (.125, ra + .008)], 16, "bronze"''', '''(.125, ra + .028), (.125, ra + .008)], 14, "bronze"''')
# ------------------------------------------------------------------ arbres
rem("n = 22; C = []", "n = 18; C = []")
# ------------------------------------------------------------------ fontes
rem('"g", 1180, pas=.042, vif=.03)', '"g", 1060, pas=.042, vif=.03)'); rem('"g", 1080, pas=.042, vif=.03)', '"g", 1000, pas=.042, vif=.03)'); rem('"g", 1650, pas=.042, vif=.03)', '"g", 1500, pas=.042, vif=.03)'); rem('"DIR_CAME", 2150, pas=.042)', '"DIR_CAME", 2050, pas=.042)')
# ------------------------------------------------------------------ rotules
rem('return revolution([(-l, ri), (-l, .215), (-z, k), (-.10, m), (0, r), (.10, m), (z, k), (l, .215), (l, ri)], 16, "acier_usine"', 'return revolution([(-l, ri), (-l, .215), (-z, k), (-.10, m), (.10, m), (z, k), (l, .215), (l, ri)], 16, "acier_usine"')
# ------------------------------------------------------------------ chapes
bloc("def chape_liaison(", "def chape_u(", '''
def _joues(e, ec, h, hf, l, z0=None, R=None, n=11, fin="train_blanc"):
    """Corps plein d'une chape dont le chanfrein fait le tour du bout : e, ec demi-largeurs au plat et au chanfrein ; h, hf demi-hauteurs hors tout et du plat. Bout rond autour de l'axe, ou bout droit en z0 a coins R."""
    if z0 is None:
        S = lambda r: [(r, l), (-r, l)] + [polaire(r, 180 + 180 * k / n) for k in range(n + 1)]
    else:
        S = lambda r: (lambda q, zb: [(r, l), (-r, l)] + arc(-r + q, zb + q, q, 180, 270, 30) + arc(r - q, zb + q, q, 270, 360, 30))(R if r == h else R * .35, z0 if r == h else z0 + .03)
    return (bandes([(-e, S(hf)), (-ec, S(h)), (ec, S(h)), (e, S(hf))], 3000, fin) + couvercle(S(hf), e, (), fin) + couvercle(S(hf), -e, (), fin, 200)).T(ZY)


def _entre_plats(e, z, fin):
    """Les plats des joues entament la collerette jusqu'au niveau z."""
    return extrusion([(-2, -e), (z, -e), (z, -1), (4, -1), (4, 1), (z, 1), (z, e), (-2, e)], -1, 1, fin=fin).T(ZX)


def chape_liaison(M, fin="acier_chaud"):
    """Chape longue de la bielle 11002 : joues chanfreinees tout autour, collerette ronde entamee par les plats, col en trompette [C, cotes tirees du contour de steer4_00] ; largeur hors tout [E]."""
    e = E_LIAISON; corps = revolution([(1.04, 0), (1.04, .35), (1.12, .39), (1.18, .455), (1.24, .512), (1.30, .53), (1.36, .518), (1.42, .468), (1.51, .365), (1.61, .262), (1.71, .180), (1.80, .140), (1.88, .128), (1.88, 0)], 20, fin, seuil=40)
    return _usine(corps.T(M), [_fente(.265, 1.10, .13, fin).T(M), _trou(.125, fin).T(M)], [_joues(e, .324, .387, .208, 1.29, fin=fin).T(M)], [_entre_plats(e, 1.35, fin).T(M)])
''')
bloc("def chape_u(", "def chape_ressort(", '''
def chape_u(M, fin="acier_nu"):
    """Etrier en U de la bielle 17000 : joues minces et longues, fond rond, base conique [C, superpose a steer3_20] ; hauteur des joues [E]."""
    g, f, e = .285, 1.0, E_U; ex = [(-.55, .345), (-.30, .355), (.15, e), (.83, e), (.94, .34), (1.05, .275), (1.14, .205), (1.22, .162), (1.31, .14)]; dedans = [(-1, -g)] + arc(f - g, 0, g, -90, 90, 18) + [(-1, g)]
    u = extrusion(ex + [(z, -x) for z, x in ex[::-1]], -.31, .31, fin=fin).T(ZX); base = revolution([(-.7, 0), (-.7, .50), (.80, .50), (.95, .40), (1.06, .30), (1.15, .215), (1.23, .168), (1.32, .142), (1.32, 0)], 18, fin); bout = extrusion(enveloppe([(0, -.15, .335), (0, 3, .335)], 26), -.6, .6, fin=fin).T(ZY)
    return _usine(u.T(M), [extrusion(dedans, -.8, .8, fin=fin).T(ZX).T(M), _trou(.155, fin).T(M)], [], [base.T(M), bout.T(M)])
''')
bloc("def chape_arriere(", "def axe_chape(", '''
def chape_arriere(M, fin="train_blanc"):
    """Fourche arriere blanche du tube a ressort : joues chanfreinees, collerette entamee par les plats, col, epaulement conique emmanche dans le tube [C, superpose a steer4_11]."""
    e = .47; c = revolution([(1.02, 0), (1.02, .38), (1.10, .455), (1.165, .53), (1.235, .51), (1.40, .395), (1.47, .385), (1.86, .385), (1.93, .412), (2.35, .675), (Z_JOINT, .675), (Z_JOINT, 0)], 24, fin, seuil=30)
    return _usine(c.T(M), [_fente(.27, 1.06, .2, fin).T(M), _trou(.19, fin).T(M)], [_joues(e, .34, .43, .25, 1.16, -.484, .21, fin=fin).T(M)], [_entre_plats(e, 1.20, fin).T(M)])
''')
bloc("def contre_ecrou(", "# ================================================================== 8. levier-relais", '''
def contre_ecrou(z, plat, h, rf, rt, fin="cadmium_jaune", a=0.0, double=False):
    """Contre-ecrou serre contre le bout d'un tube, avec son frein a languettes (une languette large, ou une fourche de deux) ; le tube commence en z + h."""
    p = six_pans(plat, h, fin=fin, deux_faces=True).T(tra(0, 0, z) @ rot("Z", a)) + rondelle(z + h - .004, rf, .038, 12, fin); L = ((-.255, -.065), (.065, .255)) if double else ((-.105, .105),); l = .46 if double else .31
    for u in L:
        p = p + boite(u, (rt - .004, rt + .034), (0, l), fin=fin).T(tra(0, 0, z + h + .01) @ rot("Z", a))
    return p + boite((-.10, .10), (plat / 2 - .004, plat / 2 + .032), (-.16, .012), fin=fin).T(tra(0, 0, z + h + .012) @ rot("Z", a + 180))


def rivets(r, z, n=4, a0=0.0, d=.10, h=.022, fin="train_blanc"):
    """Tetes de rivets noyees dans la peinture d'un tube d'axe z."""
    q = Piece()
    for k in range(n):
        a = math.radians(a0 + 360 / n * k); u = (math.cos(a), math.sin(a), 0); q = q + revolution([(-.05, 0), (-.05, d), (h * .5, d), (h, d * .55), (h, 0)], 8, fin, seuil=60).T(repere((r * u[0], r * u[1], z), u))
    return q


def bielle_liaison():
    """Bielle 11002, longueur fixe : tube blanc a bouts retreints, chapes brunes reglables, contre-ecrous freines, rivets sous la peinture."""
    A, B = (np.array(K.bout_liaison(c), float) for c in (1, -1)); ax = np.array(K.dt(0, 1, 0), float); L = float(np.linalg.norm(B - A)); O_ = []; p = Piece()
    for a, b, s in ((A, B, 1), (B, A, -1)):
        M = repere(a, b - a, ax); O_.append(chape_liaison(M)); q = filetage(1.85, 2.40, .25, 8, "acier_nu") + contre_ecrou(2.355, .4375, .16, .265, .225, "acier_nu", -50 if s > 0 else 160) + axe_chape(E_LIAISON) + rivets(.31, 4.09, 4, 25)
        for d in ((-20, 1), (70, 1))[:1] if s > 0 else ((65, 1),):                                # trou d'ecoulement du bout retreint [C]
            u = (math.cos(math.radians(d[0])), math.sin(math.radians(d[0])), 0); q = q + rond(-.02, .010, .034, 7, "acier_phosphate").T(repere((.225 * u[0], .225 * u[1], 3.04), u))
        p = p + q.T(M)
    M = repere(A, B - A, ax); z = 2.548; r1, r2 = .225, .31; pr = [(z, 0), (z, r1 - .012), (z + .012, r1), (3.50, r1), (3.56, r1 + .03), (3.64, r2)]; pr = pr + [(L - a, b) for a, b in pr[::-1]]
    return fusionne("DIR_BIELLE_LIAISON", *O_, (p + revolution(pr, 20, "train_blanc", seuil=30).T(M)))


def bielle():
    """Bielle 17000 : du bras exterieur du levier en V au levier-relais ; la rotule avant suit la bielle."""
    A, B = np.array(K.BIELLE_DIR_AV, float), np.array(K.RELAIS_B, float); u = (B - A) / np.linalg.norm(B - A); L = float(np.linalg.norm(B - A)); ya = np.array(K.dt(0, 1, 0), float); ya -= (ya @ u) * u; yb = np.array(UY) - u[1] * u; O_ = []; p = Piece()
    for a, d, ax in ((A, u, ya), (B, -u, yb)):
        M = repere(a, d, ax); O_.append(chape_u(M)); p = p + (filetage(1.29, 1.62, .28, 8, "acier_nu", .11) + contre_ecrou(1.57, .625, .22, .345, .285, "cadmium_jaune", 20) + axe_chape(E_U, .30)).T(M)
    M = repere(A, B - A, ya); z = 1.815; pr = [(z, 0), (z, .300), (z + .015, .325), (z + .17, .325), (z + .18, .285), (z + .68, .285), (z + .80, .30)]; pr = pr + [(L - a, b) for a, b in pr[::-1]]
    b = bille(repere(A, ya, u)); return fusionne("DIR_BIELLE", *O_, p + revolution(pr, 18, "train_blanc", seuil=30).T(M) + b)
''')
# ------------------------------------------------------------------ relais : alesages ouverts
rem('''    q = plaque(vers_zx(C), y - e, y + e, .035, [(vers_zx(PO), y - e + .12, .15)]).T(tra(P[0], 0, P[2]) @ PXZ)''', '''    q = plaque(vers_zx(C), y - e, y + e, .035, [(vers_zx(PO), y - e + .12, .15)], trous=[cercle(c[1], c[0], r - .04, 12) for c, r in (((0, 0), .52), (a, .45), (b, .45))]).T(tra(P[0], 0, P[2]) @ PXZ)''')
rem("R = tra(*c) @ AXEY; q = q + roulement(R, e, r, ri)", "R = tra(*c) @ AXEY; q = q + roulement(R, e, r, ri, n=18)")
rem("return [(x - 1.55, y + 1.32), (x - .55, y + 1.32), (x + .60, y + 1.32), (x - 1.55, y + .30), (x - 1.42, y - .52), (x + .60, y + .62)]", "return [(x - 1.55, y + 1.32), (x + .60, y + 1.32), (x - 1.42, y - .52), (x + .60, y + .62)]"); rem("et six vis de la semelle", "et quatre vis de la semelle")
# ------------------------------------------------------------------ tube a ressort
rem('p = filetage(1.90, 2.18, .31, 9, "acier_usine", .095) + contre_ecrou(2.12, .625, .24, .40, .30, "or_verin", 90, True)', 'p = filetage(1.90, 2.18, .31, 8, "acier_usine", .095) + contre_ecrou(2.12, .625, .24, .40, .30, "or_verin", -90, True)')
rem('''    p = p + revolution([(zc - .55, rc - .16), (zc - .55, rc - .05), (zc - .50, rc), (zc + .47, rc), (zc + .55, rc - .06), (zc + .57, r + .012), (zc + .57, r - .06), (zc - .30, r - .06)], 28, "train_blanc", ferme=True, seuil=30)
    p = p + revolution([(zc - .65, rt + .012), (zc - .65, rc - .10), (zc - .62, rc - .07), (zc - .545, rc - .07), (zc - .545, rt + .012)], 24, "mastic_creme", ferme=True, seuil=30, fins=["mastic_creme"] * 2 + ["joint_brun"] + ["mastic_creme"] * 2)''', '''    p = p + revolution([(zc - .55, rc - .20), (zc - .55, rc - .05), (zc - .50, rc), (zc + .47, rc), (zc + .55, rc - .06), (zc + .57, r + .012), (zc + .57, r - .06), (zc - .30, r - .06)], 28, "train_blanc", ferme=True, seuil=30)
    p = p + revolution([(zc - .65, rt + .012), (zc - .65, rc - .09), (zc - .63, rc - .06), (zc - .575, rc - .06), (zc - .575, rc - .11), (zc - .53, rc - .11), (zc - .53, rt + .012)], 24, "mastic_creme", ferme=True, seuil=30, fins=["mastic_creme"] * 3 + ["joint_brun"] * 2 + ["mastic_creme"] * 2)''')
rem('''p = p + revolution([(-.05, 0), (-.05, .105), (.035, .105), (.055, .08), (.055, 0)], 9, "train_blanc").T(ray(z, a))''', '''p = p + revolution([(-.05, 0), (-.05, .105), (.04, .105), (.058, .075), (.058, 0)], 9, "train_blanc").T(ray(z, a))''')
rem('(revolution([(-.06, 0), (-.06, .225), (.10, .225), (.12, .16), (.20, .16), (.20, .11), (.30, .10), (.33, .075), (.33, 0)], 12,', '(revolution([(-.06, 0), (-.06, .225), (.10, .225), (.11, .16), (.20, .16), (.21, .105), (.33, .085), (.33, 0)], 12,')
rem('revolution([(-.06, 0), (-.06, .22), (.06, .22), (.08, .20), (.08, 0)], 12,', 'revolution([(-.06, 0), (-.06, .22), (.08, .215), (.08, 0)], 12,')
rem('p = p + revolution([(-.06, .16), (-.06, .235), (.012, .235), (.012, .16)], 14, "cadmium_jaune", ferme=True)', 'p = p + revolution([(-.06, .165), (-.06, .235), (.012, .235), (.014, .205), (.014, .165)], 16, "train_blanc", ferme=True, fins=["cadmium_jaune", "train_blanc", "train_blanc", "cadmium_jaune", "cadmium_jaune"])')
open(S, "w", encoding="utf-8", newline="\n").write(t); print(len(t.splitlines()))
