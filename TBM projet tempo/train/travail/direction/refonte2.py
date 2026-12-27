S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"
t = open(S, encoding="utf-8").read()


def bloc(debut, fin, neuf):
    global t
    i = t.index(debut); j = t.index(fin, i + len(debut)); t = t[:i] + neuf.strip("\n") + "\n\n\n" + t[j:]


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (a, t.count(a)); t = t.replace(a, b)


rem("P = [(0, 0), (0, .235), (1.29, .235)", "P = [(.012, 0), (.012, .235), (1.29, .235)"); rem("(6.40, .235), (6.40, 0)]", "(6.388, .235), (6.388, 0)]"); rem("((-.012, .46), (.63, 1.26), (5.25, 5.82), (5.99, 6.412))", "((0, .46), (.63, 1.26), (5.25, 5.82), (5.99, 6.40))")
# ------------------------------------------------------------------ levier a galet
rem('"g", 1500, pas=.042, vif=.03)', '"g", 1180, pas=.042, vif=.03)')
bloc("def relief(s):", "def galet(s):", '''
def relief(s):
    """Reference venue de forge, en relief sur le dessus du bras."""
    M = _repere_galet(); y = T0 - .175; q = Piece(); N = np.eye(4) if s > 0 else np.diag([-1.0, 1, 1, 1])      # a droite : meme texte lisible, place en miroir
    for t, u, v, h, l in (("A3250009", 1.486, -.435, .135, .90), ("109" if s > 0 else "108", 2.63, -.445, .135, .265)):
        p = texte(t, h); x = [k[0] for k in p.v]; q = q + p.T(N @ M @ tra(u, -v, y - .009) @ np.diag([l / (max(x) - min(x)) * s, 1.0, 1, 1]))
    return q.T(K.T2H)
''')
bloc("def galet(s):", "def boulon_galet(s):", '''
def galet(s):
    """Manchon blanc creux au-dessus du bossage, axe, galet brun a levre, rondelle, ecrou a creneaux et sa goupille."""
    G = K.DIR_GALET; y0, y1 = G["y"]; r = G["r"]; yj = T0 - .026; h = 33.18; f = "acier_chaud"
    p = revolution([(yj + .008, 0), (yj + .008, .375), (h - .02, .375), (h, .36), (h, .338), (h - .60, .333), (h - .60, 0)], 20, "train_blanc", fins=["train_blanc"] * 5 + ["alu_brut"])
    p = p + rond(y1 - .004, y1 + .022, .23, 12, "acier_phosphate") + revolution([(y0, 0), (y0, r - .02), (y0 + .015, r + .012), (y0 + .055, r + .012), (y0 + .075, r - .028), (y0 + .11, r), (y1 - .025, r), (y1, r - .02), (y1, 0)], 22, f, seuil=30, fins=["acier_nu"] * 3 + ["acier_phosphate"] * 2 + [f] * 3)
    e = rondelle(.004, .25, .04, 12, "acier_nu") + six_pans(.40, .13, fin="acier_nu").T(tra(0, 0, .04) @ rot("Z", 11)) + creneaux(.158, .235, .10, "acier_nu").T(rot("Z", 11)) + bout_tige(.1, .30, .095, 8, "acier_usine", .02) + rond(-.20, .20, .024, 5, "inox").T(repere((0, 0, .215), (math.cos(math.radians(41)), math.sin(math.radians(41)), 0)))
    return (p.T(vert(s * G["x"], G["z"])) + e.T(repere((s * G["x"], y0, G["z"]), (0, -1, 0), UX))).T(K.T2H)
''')
# ------------------------------------------------------------------ leviers bas
rem('"g", 1250, pas=.042, vif=.03)', '"g", 1080, pas=.042, vif=.03)'); rem('"g", 2050, pas=.042, vif=.03)', '"g", 1650, pas=.042, vif=.03)')
rem('''return roulement(M, e) + sertissage(M, e, .475, 6, 15) + sertissage(M @ rot("X", 180), e, .475, 6, 15)''', '''return roulement(M, e) + sertissage(M, e, .46, 6, 15) + sertissage(M @ rot("X", 180), e, .46, 6, 15)''')
rem("sertissage(R2, EB, .445, 6, 10) + sertissage(R2 @ rot(\"X\", 180), EB, .445, 6, 10)", "sertissage(R2, EB, .43, 6, 10) + sertissage(R2 @ rot(\"X\", 180), EB, .43, 6, 10)")
bloc("def cage(M, e, re):", "def boulons_bas(s):", '''
def cage(M, e, re):
    """Bague exterieure d'une rotule dont la bille suit la bielle."""
    a = e + .014; return revolution([(-a, .335), (-a, re), (a, re), (a, .335), (e * .45, .312), (-e * .45, .312)], 16, "acier_phosphate", ferme=True, seuil=25).T(M)


def bille(M, l=.25, r=.300, ri=.155):
    """Bille et manchon de rotule."""
    z = .20; k = math.sqrt(r * r - z * z); m = math.sqrt(r * r - .01); return revolution([(-l, ri), (-l, .215), (-z, k), (-.10, m), (0, r), (.10, m), (z, k), (l, .215), (l, ri)], 16, "acier_usine", ferme=True, seuil=40).T(M)
''')
bloc("# ================================================================== chapes : pieces", "# ================================================================== 8. levier-relais", '''
# ================================================================== chapes : pieces tournees puis fraisees. Repere local : axe de l'articulation = x, z vers le tube
def _usine(corps, retire=(), ajoute=(), garde=()):
    o = objet(corps, "c")
    for op, L in (("INTERSECT", garde), ("UNION", ajoute), ("DIFFERENCE", retire)):
        L = [objet(q, "o") for q in L]
        if L:
            booleen(o, L, op); jette(*L)
    n = nettoie(o)
    if n:
        print("   chape : %d aretes ouvertes" % n)
    return o


ZX, ZY = repere(O, UY, UZ), repere(O, UX, UY)     # contours donnes en (z, x) et extrudes suivant y ; en (y, z) et extrudes suivant x
E_LIAISON, E_U, E_RESSORT = .46, .365, .40        # demi-largeurs hors tout des chapes, le long de l'axe d'articulation [C]


def _fente(g, f, R, fin): return extrusion(adouci([(-1, -g), (f, -g), (f, g), (-1, g)], [0, R, R, 0], 30), -.8, .8, fin=fin).T(ZX)


def _trou(r, fin): return rond(-1, 1, r, 12, fin).T(repere(O, UX, UY))


def chape_liaison(M, fin="acier_chaud"):
    """Chape longue de la bielle 11002 : joues a section octogonale, collerette ronde, col en trompette [C, superpose a steer4_00]."""
    h, e = .41, E_LIAISON; c = .17; oct_ = [(e, -h + c), (e, h - c), (e - c, h), (-e + c, h), (-e, h - c), (-e, -h + c), (-e + c, -h), (e - c, -h)]
    corps = revolution([(1.08, 0), (1.08, .40), (1.26, .43), (1.42, .50), (1.50, .518), (1.57, .505), (1.63, .455), (1.72, .345), (1.83, .235), (1.95, .160), (2.06, .140), (2.06, 0)], 20, fin, seuil=40); bout = extrusion(enveloppe([(0, 0, h), (0, 3, h)], 28), -.6, .6, fin=fin).T(ZY)
    return _usine(extrusion(oct_, -.5, 1.30, fin=fin).T(M), [_fente(.265, 1.27, .13, fin).T(M), _trou(.125, fin).T(M)], [corps.T(M)], [bout.T(M)])


def chape_u(M, fin="acier_phosphate"):
    """Etrier en U de la bielle 17000 : joues minces et longues, fond rond, base conique [C, superpose a steer3_20] ; hauteur des joues [E]."""
    g, f, e = .285, 1.0, E_U; ex = [(-.55, .345), (-.30, .355), (.15, e), (.85, e), (1.0, .345), (1.13, .27), (1.22, .19), (1.30, .145)]; dedans = [(-1, -g)] + arc(f - g, 0, g, -90, 90, 18) + [(-1, g)]
    u = extrusion(ex + [(z, -x) for z, x in ex[::-1]], -.31, .31, fin=fin).T(ZX); base = revolution([(-.7, 0), (-.7, .50), (.85, .50), (1.0, .42), (1.13, .29), (1.22, .20), (1.31, .146), (1.31, 0)], 20, fin); bout = extrusion(enveloppe([(0, -.15, .335), (0, 3, .335)], 24), -.6, .6, fin=fin).T(ZY)
    return _usine(u.T(M), [extrusion(dedans, -.8, .8, fin=fin).T(ZX).T(M), _trou(.155, fin).T(M)], [], [base.T(M), bout.T(M)])


def chape_ressort(M, fin="acier_usine"):
    """Chape avant du tube a ressort : corps tourne plus large vers l'axe, deux joues plates fraisees, bout a pans coupes, col court [C, superpose a steer4_01] ; profondeur de la fente [E]."""
    c = revolution([(-.7, 0), (-.7, .53), (.30, .53), (.93, .485), (1.56, .40), (1.70, .30), (1.79, .17), (1.92, .155), (1.92, 0)], 22, fin, seuil=30); e = E_RESSORT; d = [(-.56, 3), (-.56, -.02), (-.475, -.35), (-.385, -.545), (-.20, -.625)]
    return _usine(c.T(M), [_fente(.265, 1.05, .20, fin).T(M), _trou(.155, fin).T(M)], [], [extrusion(d + [(-y, z) for y, z in d[::-1]], -e, e, fin=fin).T(ZY).T(M)])


def chape_arriere(M, fin="train_blanc"):
    """Fourche arriere blanche du tube a ressort : joues chanfreinees, collerette, col, epaulement conique emmanche dans le tube [C, superpose a steer4_11]."""
    h, e = .43, .47; oc = [(e, -h + .17), (e, h - .17), (e - .13, h), (-e + .13, h), (-e, h - .17), (-e, -h + .17), (-e + .13, -h), (e - .13, -h)]
    c = revolution([(1.0, 0), (1.0, .40), (1.08, .485), (1.165, .53), (1.23, .51), (1.40, .395), (1.46, .385), (1.86, .385), (1.92, .40), (2.35, .675), (Z_JOINT, .675), (Z_JOINT, 0)], 28, fin, seuil=30); bout = extrusion(adouci([(-.45, -.484), (.45, -.484), (.45, 3), (-.45, 3)], [.21, .21, 0, 0], 30), -.6, .6, fin=fin).T(ZY)
    return _usine(extrusion(oc, -.7, 1.12, fin=fin).T(M), [_fente(.27, 1.06, .2, fin).T(M), _trou(.19, fin).T(M)], [c.T(M)], [bout.T(M)])


def axe_chape(e, d=.25, tete=.155):
    """Boulon d'articulation d'une chape de demi-largeur e : tete dessus (+x local), ecrou a creneaux goupille dessous."""
    return boulon(2 * e, d, 1.75 * d, tete, "creneaux", "visserie", "cadmium_jaune", tourne_=8).T(repere((e, 0, 0), (-1, 0, 0), UY))


def contre_ecrou(z, plat, h, rf, rt, fin="cadmium_jaune", a=0.0, double=False):
    """Contre-ecrou serre contre le bout d'un tube, avec son frein a languettes (une languette, ou une fourche de deux) ; le tube commence en z + h."""
    p = six_pans(plat, h, fin=fin, deux_faces=True).T(tra(0, 0, z) @ rot("Z", a)) + rondelle(z + h - .004, rf, .038, 12, fin); L = ((-.255, -.065), (.065, .255)) if double else ((-.10, .10),); l = .46 if double else .30
    for u in L:
        p = p + boite(u, (rt - .004, rt + .034), (0, l), fin=fin).T(tra(0, 0, z + h + .01) @ rot("Z", a))
    return p + boite((-.10, .10), (plat / 2 - .004, plat / 2 + .032), (-.16, .012), fin=fin).T(tra(0, 0, z + h + .012) @ rot("Z", a + 180))


def bielle_liaison():
    """Bielle 11002, longueur fixe : tube blanc a bouts retreints, chapes brunes reglables, contre-ecrous freines."""
    A, B = (np.array(K.bout_liaison(c), float) for c in (1, -1)); ax = np.array(K.dt(0, 1, 0), float); L = float(np.linalg.norm(B - A)); O_ = []; p = Piece()
    for a, b, s in ((A, B, 1), (B, A, -1)):
        M = repere(a, b - a, ax); O_.append(chape_liaison(M)); q = filetage(2.02, 2.64, .25, 9, "acier_nu", .10) + contre_ecrou(2.59, .50, .17, .27, .23, "acier_nu", 30 if s > 0 else 12) + axe_chape(E_LIAISON)
        for d in (1, -1):                                                                        # trous d'ecoulement du bout retreint
            q = q + rond(-.02, .012, .032, 6, "acier_phosphate").T(repere((.23 * d, 0, 3.23), (d, 0, 0)))
        p = p + q.T(M)
    M = repere(A, B - A, ax); z = 2.765; r1, r2 = .23, .31; pr = [(z, 0), (z, r1 - .012), (z + .012, r1), (z + .945, r1), (z + 1.02, r1 + .03), (z + 1.095, r2)]; pr = pr + [(L - a, b) for a, b in pr[::-1]]
    return fusionne("DIR_BIELLE_LIAISON", *O_, (p + revolution(pr, 20, "train_blanc", seuil=30).T(M)))


def bielle():
    """Bielle 17000 : du bras exterieur du levier en V au levier-relais ; la rotule avant suit la bielle."""
    A, B = np.array(K.BIELLE_DIR_AV, float), np.array(K.RELAIS_B, float); u = (B - A) / np.linalg.norm(B - A); L = float(np.linalg.norm(B - A)); ya = np.array(K.dt(0, 1, 0), float); ya -= (ya @ u) * u; yb = np.array(UY) - u[1] * u; O_ = []; p = Piece()
    for a, d, ax in ((A, u, ya), (B, -u, yb)):
        M = repere(a, d, ax); O_.append(chape_u(M)); p = p + (filetage(1.28, 1.66, .28, 9, "acier_nu", .095) + contre_ecrou(1.60, .5625, .20, .33, .285, "cadmium_jaune", 20) + axe_chape(E_U, .30)).T(M)
    M = repere(A, B - A, ya); z = 1.805; pr = [(z, 0), (z, .300), (z + .015, .325), (z + .17, .325), (z + .18, .285), (z + .68, .285), (z + .80, .30)]; pr = pr + [(L - a, b) for a, b in pr[::-1]]
    b = bille(repere(A, ya, u)); return fusionne("DIR_BIELLE", *O_, p + revolution(pr, 20, "train_blanc", seuil=30).T(M) + b)
''')
# ------------------------------------------------------------------ relais
bloc("def relais():", "A_CLOISON = -74.1", '''
def relais():
    """Levier-relais 7000 : trois rotules, dessus evide d'une poche a conges, dessous plat ; contours releves sur les deux faces de la piece [C]."""
    P, A, B = (np.array(q, float) for q in (K.RELAIS_P, K.RELAIS_A, K.RELAIS_B)); a, b = A - P, B - P; a, b = np.array([a[0], a[2]]), np.array([b[0], b[2]]); da, db = a - (5.14, 0), b - (3.98, .80); e = E_RELAIS; y = P[1]; dep = lambda d, L: [tuple(np.add(q, d)) for q in L]
    C = arc(0, 0, .766, 97.3, 278.2, 13) + dep(da, [(4.02, -.222), (4.20, -.208), (4.31, -.228), (4.405, -.287), (4.495, -.37), (4.575, -.462)]) + arc(a[0], a[1], .733, -130, 70, 13) + dep((da + db) / 2, [(5.18, .697), (5.03, .70), (4.91, .717), (4.82, .758), (4.75, .825), (4.70, .91)]) + arc(b[0], b[1], .717, 15, 118, 13) + dep(db, [(3.55, 1.37), (3.47, 1.30), (3.38, 1.24), (3.26, 1.195), (3.10, 1.17)])
    PO = [(1.10, .775), (.96, .735), (.85, .66), (.775, .55), (.74, .42), (.80, -.16), (.84, -.29), (.92, -.385), (1.03, -.445), (1.16, -.468), (1.30, -.465)] + dep(db, [(3.10, -.243), (3.25, -.205), (3.38, -.13), (3.475, -.01), (3.51, .13), (3.50, .26), (3.46, .37), (3.39, .50), (3.33, .62), (3.29, .74), (3.25, .84), (3.18, .93), (3.08, .985), (2.95, .998)])
    q = plaque(vers_zx(C), y - e, y + e, .035, [(vers_zx(PO), y - e + .12, .15)]).T(tra(P[0], 0, P[2]) @ PXZ)
    for c, r, ri, h0, h1 in ((P, .52, .19, 51, 7), (A, .45, .155, 33, 29), (B, .45, .155, 17, 50)):       # azimuts des coups de sertissage releves sur chaque face
        R = tra(*c) @ AXEY; q = q + roulement(R, e, r, ri) + sertissage(R, e, r, 6, h0) + sertissage(R @ rot("X", 180), e, r, 6, h1)
    return lisse(q, 35)


E_RELAIS = .18                                    # demi-epaisseur du levier-relais : bagues interieures saillantes de 0,07 [C]
''')
rem('"DIR_SUPPORT_RELAIS", 1300, "soute_blanc"', '"DIR_SUPPORT_RELAIS", 760, "soute_blanc"')
bloc("def visserie_support():", "# ================================================================== 9. tube", '''
def visserie_support():
    """Axe du relais, ecrou dessus pour garder la garde sous la ferrure, et six vis de la semelle."""
    P = np.array(K.RELAIS_P, float); p = boulon(.885, .37, .5625, .13, "creneaux", "visserie", "cadmium_jaune", tourne_=5).T(repere(P - (0, .446, 0), (0, 1, 0), UX))
    for i, (u, v) in enumerate(_vis_support()):
        p = p + (six_pans(.375, .13, fin="visserie").T(tra(0, 0, .045) @ rot("Z", 13 * i)) + rondelle(.002, .20, .046)).T(repere((u, v, A_CLOISON + .17), UZ, UX))
    return p
''')
# ------------------------------------------------------------------ tube a ressort
bloc("def tube_ressort():", "# ================================================================== liste", '''
Z_JOINT = 2.544                                   # de l'axe de la fourche arriere au joint avec le tube [C]


def tube_ressort():
    """Tube a ressort 19000 : chape avant, contre-ecrou et frein a fourche, manchon brun, tige chromee, collier a bague de fond, tube blanc rivete, graisseur et bossage oppose, fourche arriere."""
    A, B = np.array(K.RELAIS_A, float), np.array(K.PEDALES_LOIN, float); d = (B - A) / np.linalg.norm(B - A); up = np.array(UY) - d[1] * d; M = repere(A, d, up); S = K.RESSORT; zc = (S["collier"] - A[2]) / d[2]; zf = (A_FIN_TUBE - A[2]) / d[2]; zt = zf - Z_JOINT; r, rc, rt = S["r"], S["r_collier"], S["r_tige"]
    p = filetage(1.90, 2.18, .31, 9, "acier_usine", .095) + contre_ecrou(2.12, .625, .24, .40, .30, "or_verin", 90, True) + axe_chape(E_RESSORT, .28)
    p = p + revolution([(2.362, 0), (2.362, .295), (3.0, .295), (3.35, .325), (4.12, .350), (4.16, rt), (zc - .50, rt), (zc - .50, 0)], 20, "chrome", seuil=20, fins=["acier_chaud"] * 5 + ["chrome"] * 2)
    p = p + revolution([(zc - .55, rc - .16), (zc - .55, rc - .05), (zc - .50, rc), (zc + .47, rc), (zc + .55, rc - .06), (zc + .57, r + .012), (zc + .57, r - .06), (zc - .30, r - .06)], 28, "train_blanc", ferme=True, seuil=30)
    p = p + revolution([(zc - .65, rt + .012), (zc - .65, rc - .10), (zc - .62, rc - .07), (zc - .545, rc - .07), (zc - .545, rt + .012)], 24, "mastic_creme", ferme=True, seuil=30, fins=["mastic_creme"] * 2 + ["joint_brun"] + ["mastic_creme"] * 2)
    p = p + revolution([(zc + .30, 0), (zc + .30, r), (zt - .02, r), (zt, r - .015), (zt, 0)], 28, "train_blanc"); ray = lambda z, a, k=0.0: repere(((r + k) * math.cos(math.radians(a)), (r + k) * math.sin(math.radians(a)), z), (math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
    for z, a in ((zt - .50, 48), (zt - .50, 228), (zt - 1.20, -50), (zt - 1.20, 130)):              # quatre rivets de la fourche arriere, en quinconce [C]
        p = p + revolution([(-.05, 0), (-.05, .105), (.035, .105), (.055, .08), (.055, 0)], 9, "train_blanc").T(ray(z, a))
    zg = zt - (.2817 * 32.4 - 2.6) / (32.4 - 2.6 - 7.7) * (zt - zc); p = p + (revolution([(-.06, 0), (-.06, .225), (.10, .225), (.12, .16), (.20, .16), (.20, .11), (.30, .10), (.33, .075), (.33, 0)], 12, "train_blanc", seuil=30)).T(ray(zg, 90)) + revolution([(-.06, 0), (-.06, .22), (.06, .22), (.08, .20), (.08, 0)], 12, "train_blanc", seuil=30).T(ray(zg, 270))
    N = repere(A + d * zf, -d, up)
    for s in (1, -1):                                                                              # bagues de la fourche
        p = p + revolution([(-.06, .16), (-.06, .235), (.012, .235), (.012, .16)], 14, "cadmium_jaune", ferme=True).T(np.linalg.inv(M) @ N @ repere((.47 * s, 0, 0), (s, 0, 0), UY))
    return fusionne("DIR_TUBE_RESSORT", chape_ressort(M), chape_arriere(N), p.T(M))
''')
# ------------------------------------------------------------------ liste : un seul objet de visserie par arbre
rem('''        d(lambda s=s: boulon_galet(s), "DIR_VISSERIE_GALET_" + c, g, "Boulon de serrage du levier à galet " + l, "[C]", (x, 4.0, -4.5), 1)
''', "")
rem('''        d(lambda s=s: boulons_bas(s).T(np.eye(4)), "DIR_VISSERIE_BAS_" + c, g, "Boulon de serrage du levier bas " + l, "[C]", (x, -4.0, -2.5), 1)
''', '''        d(lambda s=s: boulon_galet(s) + boulons_bas(s), "DIR_VISSERIE_" + c, g, "Boulons de serrage des leviers, côté " + l[:4 if s > 0 else 5] + ("he" if s > 0 else ""), "[C]", (x, 0, -5.0), 1)
''')
rem('"[C] T700A3250012000, bras avant aplati [E]"', '"[C] T700A3250012000, bras avant et extérieur aplatis [E]"'); rem('"[C] T700A3250015000" if s > 0', '"[C] T700A3250015000, bras aplati [E]" if s > 0')
rem('"[C]", (0, 13.0, 4.0))', '"[C]", (0, 13.0, 4.0))'); rem('"Socle fixe de l\'amortisseur de shimmy", "[C]"', '"Socle fixe de l\'amortisseur de shimmy", "[C] vis [E]"')
open(S, "w", encoding="utf-8", newline="\n").write(t); print(len(t.splitlines()))
