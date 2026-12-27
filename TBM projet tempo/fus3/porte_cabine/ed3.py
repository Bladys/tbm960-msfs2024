exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_cabine/ed2.py", encoding="utf-8").read().split("\ned(")[0])
f = "pieces_fus_porte_cabine.py"; s = open(D + f, encoding="utf-8", newline="").read()
a = s.index("# ------------------------------------------------------------------ 4. seuil, gaches"); b = s.index("# ------------------------------------------------------------------ 5. bas de la porte")
neuf = '''# ------------------------------------------------------------------ 4. seuil, gaches
Y_PL = F.PLANCHER
AS0, AS1 = -197.30, -236.40                                     # bouts de la tole de seuil [P] N2PD ; sa coupe est dans mouv_fus_porte_cabine.seuil, dont l'escalier se sert aussi
A_CR = (-207.7, -221.7, -232.8)                                 # stations des trois crochets [M] F-HAHF, N960DH, figure 7.2.4
Y_GACHE = lambda a: np.interp(a, [-232.8, -221.7, -207.7], [-17.40, -17.00, -16.47])      # hauteur de l'axe des galets [M] N2PD et N330KT, a .4 pres : ils descendent vers l'arriere avec la tole
X_G, Y_G, R_GALET = 1.95, .34, .38                              # place de l'axe du galet dans le repere d'un crochet ; galet de bronze de .76 de diametre, long de 1,2 [P] N2PD
PV0, PV1 = (np.array(v) for v in MV.PIV_CR); _v = (PV0 - PV1) / np.linalg.norm(PV0 - PV1)      # axe commun de rotation des crochets
T_B = np.array([math.cos(math.radians(121)), math.sin(math.radians(121))]); N_B = np.array([-T_B[1], T_B[0]]); L_BANDE = 2.95      # bande noire du bas : t monte vers l'interieur, n sort vers le seuil ; largeur [M]


def _dans_axe(v):
    v = np.array([v[0], v[1], 0.0]); v = v - (v @ _v) * _v; return v / np.linalg.norm(v)


def piv_crochet(a): return PV0 + (a - PV0[2]) / (PV1[2] - PV0[2]) * (PV1 - PV0)


def rep_crochet(a):
    """repere d'un crochet verrouille : origine sur son axe de rotation, X vers la gache, Y vers le seuil, Z vers le nez ; rend aussi le centre du galet de la gache."""
    p = piv_crochet(a); x = _dans_axe((-1, 0)); y = np.cross(_v, x); r = math.hypot(X_G, Y_G); t = math.asin((float(Y_GACHE(a)) - p[1]) / (r * y[1])); q = p + r * (math.cos(t) * x + math.sin(t) * y); b = t - math.atan2(Y_G, X_G); return repere(p, _v, math.cos(b) * x + math.sin(b) * y), q


def rep_gache(a):
    """axe d'un galet, pose sur la tole inclinee : Z vers le nez le long du bord, Y normale a la tole, X vers l'exterieur ; rend aussi la hauteur de l'axe au-dessus de la tole."""
    q = rep_crochet(a)[1]; E, t, n, l = MV.seuil(a); return repere(q, _v, np.cross((*n[0], 0.0), _v)), float((q[:2] - E[0]) @ n[0])


_lb = [ligne(lieu(v, "ba")) for v in (-233.0, -203.0)]; _qb0, _ub, _wb = _lb[0][0][0], (_lb[1][0][0] - _lb[0][0][0]) / (_lb[1][0][0] - _lb[0][0][0])[1], (_lb[0][1][0] + _lb[1][1][0]) / 2
def pied_ouverture(a, e, d):
    """points au droit du bord bas de l'ouverture, prolonge tout droit sous les coins : e hors du contour, d hors de la peau."""
    a = np.atleast_1d(np.asarray(a, float)); q = K.point(_qb0 + (a - _qb0[1])[:, None] * _ub + e * _wb, np.full(len(a), float(d))); q[:, 2] = a; return q


def seuil():
    """tole de seuil polie, d'une piece et sans contremarche ; profil noir a levres entre elle et le joint ; bord roule de la moquette, avec un filet de bronze entre les jambes de l'escalier."""
    a = np.array([AS0, -199.0, -201.0, -205.0, -207.7, -211.0, -215.0, -218.6, -221.7, -227.0, -232.8, AS1]); E, t, n, l = MV.seuil(a); g = lambda *P: [np.array([(p[i][0], p[i][1], a[i]) for p in P]) for i in range(len(a))]
    tole_ = loft(g(E - .02 * t, E + l[:, None] * t, E + l[:, None] * t - .08 * n, E - .02 * t - .08 * n), "alu_poli_ext")
    ap = np.r_[-197.75, np.linspace(-200, -235, 8), -237.4]; profil = lisse(loft(np.stack([pied_ouverture(ap, e, -d) for e, d in ((-.77, 1.66), (-.77, 1.50), (-.71, 1.44), (-.47, 1.38), (-.43, 1.45), (-.37, 1.44), (-.33, 1.36), (-.12, 1.30), (-.08, 1.37), (-.02, 1.36), (.02, 1.28), (.05, 1.00), (.34, 1.00), (.34, 1.74), (-.60, 1.74))], 1), "noir_satin"), 25)      # levres de caoutchouc noir satine [P] N2PD
    nez = Piece()
    for a_, r in (((-196.05, -200.0, -204.0, -208.0, -212.0, -215.5, -218.70), .34), ((-218.72, -221.7, -227.0, -232.8, -236.4, -239.45), .52)):      # la moquette couvre le haut de la tole ; elle avance derriere le limon arriere [P] N2PD
        a = np.array(a_); E, t, n, l = MV.seuil(a); xb = XPL(a); q = lambda x, h: E + ((E[:, 0] - x) / -t[:, 0])[:, None] * t + h * n; c = lambda x, y: np.stack([np.broadcast_to(x, len(a)), np.broadcast_to(y, len(a))], 1)
        nez = nez + lisse(loft(g(c(xb - .60, Y_PL + .012), c(xb - .60, Y_PL + .045), c(xb - .04, Y_PL + .045), c(xb + .04, Y_PL + .012), .5 * (c(xb + .04, Y_PL + .012) + q(xb + r - .05, .09)) + (.03, .03), q(xb + r - .05, .09), q(xb + r, .05), q(xb + r, .004), q(xb - .02, .004), c(xb - .02, Y_PL + .012)), "garniture_noire"), 50)
        if a[0] > -200: a = np.array([-203.30, -206.0, -210.5, -215.0, -218.60]); xb = XPL(a); nez = nez + loft(g(c(xb - .10, Y_PL + .04), c(xb - .10, Y_PL + .062), c(xb - .02, Y_PL + .062), c(xb + .07, Y_PL + .015), c(xb + .05, Y_PL - .01)), "bronze")      # filet de bronze entre les deux jambes de l'escalier [M] TBM 910
    return tole_, profil, nez


def gaches():
    """trois gaches : un gros galet de bronze entre deux joues noires, sur une embase noire d'une piece boulonnee sur la tole par quatre ecrous dores [P] N2PD, N330KT."""
    R = Piece()
    for a in A_CR:
        M_, h = rep_gache(a); q = bloc(rect(1.04, 3.55, .20, 0, 0, 30), 0, .11, .035, "peinture_noire").T(tra(0, -h, 0) @ rot("X", -90))
        for sg in (1, -1):
            q = q + bloc(adouci([(-.47, 0), (.47, 0), (.40, h - .02), (.24, h + .22), (-.24, h + .22), (-.40, h - .02)], [0, 0, .16, .18, .18, .16], 30), -.085, .085, .03, "peinture_noire", bas=.03).T(tra(0, -h + .02, sg * .71)) + tube(.50, .605, .15, .355, 16, "caoutchouc_noir", .03).T(np.diag([1.0, 1, sg, 1]) if sg > 0 else rot("X", 180))
            for x in (-.30, .30): q = q + six_pans(.34, .17, 0, "cadmium_jaune").T(tra(x, -h + .11, sg * 1.38) @ rot("X", -90) @ rot("Z", 12 + 40 * x)) + tige(0, .24, .085, 8, "cadmium_jaune", .02).T(tra(x, -h + .11, sg * 1.38) @ rot("X", -90))
        R = R + (q + tige(-.505, .505, R_GALET, 24, "bronze", .05) + tige(-.90, .90, .14, 12, "acier_nu", .03) + six_pans(.44, .15, 0, "visserie").T(tra(0, 0, .79)) + six_pans(.44, .15, 0, "visserie").T(tra(0, 0, -.79) @ rot("X", 180))).T(M_)
    return R


'''
s = s[:a] + neuf + s[b:]
def r(x, y):
    global s
    assert s.count(x) == 1, (s.count(x), x[:120]); s = s.replace(x, y)
# habillage bas : coins plus bas, pied jusqu'a la tole
r('S_BAS_AV, S_BAS_AR = 40.7, lieu(A_BAS + 1.23, "ba")  ', 'S_BAS_AV, S_BAS_AR = 42.5, lieu(-236.5, "ba")  ')
r('s = np.linspace(37.25, S_BAS_AV + .1, 8); a, b', 's = np.linspace(39.05, S_BAS_AV + .1, 8); a, b')
r("jusqu'a la contremarche [M] TBM 910.", "jusque sous le bord du plancher [M] TBM 910.")
r("cq = rampe(s, 35.6, 37.2) * (s < 45)", "cq = rampe(s, 37.4, 39.0) * (s < 47)")
r("lv = np.interp(y, [-14.2, -12.2, -2.75, -2.05, -1.35], [-.10, -.35, -.35, -.93, -1.12]) + RECUL(y) * rampe(y, -12.2, -9.0)", "lv = np.interp(y, [-16.2, -14.2, -2.75, -2.05, -1.35], [-.10, -.35, -.35, -.93, -1.12]) + RECUL(y) * rampe(y, -12.2, -9.0)")
r("return lisse(R if haut else R + coin_seuil(), 48)", "return lisse(R if haut else R + coin_seuil(), 48) if haut else lisse(R + coin_seuil(), 48) + caisson_montant()")
r('''def habillage(haut):
''', '''_YC, _XC = [-15.80, -14.9, -13.6, -12.0, -10.0, -6.0, -2.0, 3.0, 7.0, 9.42], [21.25, 21.45, 21.80, 22.15, 22.62, 23.12, 23.35, 23.42, 23.42, 23.42]      # caisson du montant avant : hauteurs, et x ou il s'accroche a l'habillage
def caisson_montant():
    """caisson d'habillage du montant avant, derriere la main courante : creux ou elle se couche, arete roulee cote cabine, pied evase pose sur la tole de seuil, dessus plaque comme la tablette [P] N330KT, N2PD ; place a .5 pres."""
    S_ = []; e = lambda y: rampe(-y, 13.2, 15.8)                                                        # evasement du pied
    for y, xh in zip(_YC, _XC):
        k = float(e(y)); x0, x1, ab = 20.10 + .15 * k, 19.36 - .25 * k, -197.60 - .35 * k; r = .37 + .20 * k; P = [(xh, -195.60), (20.80, -195.62), (x0 + .22, -195.72), (x0 + .05, -195.95), (x0, -196.30), (x0, ab + r)] + [((x0 + x1) / 2 + (x0 - x1) / 2 * math.cos(t), ab + r - r * math.sin(t)) for t in np.radians([30, 60, 90, 120, 150])] + [(x1, ab + r), (x1, -194.90), (x1 + .10, -194.45), (x1 + .45, -194.25), (min(xh, 21.9), -194.25), (min(xh, 21.9), -195.0), (xh, -195.0)]
        S_.append(np.array([(x, y, a) for x, a in P]))
    h = S_[-1].copy(); c = np.array([21.0, 0, -195.6]); u = h - c; u[:, 1] = 0; u /= np.linalg.norm(u, axis=1)[:, None]; m = h[:, 0] < 20.9; d = [h + (0, .005, 0), h + (0, .035, 0) + .05 * u * m[:, None], h + (0, .15, 0) + .06 * u * m[:, None], h + (0, .20, 0) + .02 * u * m[:, None]]
    return lisse(loft(S_, "garniture_noire"), 50) + lisse(loft(d, "bois_vernis"), 40)


def habillage(haut):
''')
# charniere
a = s.index("def noeuds(mobile):"); b = s.index("_AB, _BLO, _BHI, _BRI = ")
s = s[:a] + '''def noeuds(mobile):
    """un noeud sur deux : demi-rond complet, dont la feuille part sous la tole ; les noeuds se touchent presque (jeu .012), la bande parait continue."""
    p = (CH0 - CH1) / N_NOEUDS; R = Piece(); r = R_NOEUD; sg = 1 if mobile else -1; g = np.radians(np.linspace(-95, 155, 10)); k = [i for i in range(N_NOEUDS) if (i % 2 == 1) == mobile]; ac = np.array([CH0 - p * (i + .5) for i in k]); O, t, n, h = _coupe_axe(ac); u = (A0 - B0) / np.linalg.norm(A0 - B0)
    for j in range(len(k)):
        q = np.stack([-sg * r * np.cos(g), r * np.sin(g)], 1); hf = -h[j] - .05; l = p / 2 - .006                  # hf : dessus de la feuille, sous la peau (-h : hauteur de la peau sur l'axe)
        c = np.concatenate([q, [(sg * .37, hf), (sg * .37, hf - .09), (sg * .22, min(hf - .11, -r * .62))]]); R = R + loft([O[j] + z * u + c[:, :1] * t[j] + c[:, 1:] * n[j] for z in (-l, l)], "fuselage_ext")
    return R


def auget():
    """fond noir mat sous les noeuds, d'un bout a l'autre : on ne voit pas le jour a travers la charniere."""
    a = np.linspace(EN0 + .05, EN1 - .05, 8); O, t, n, h = _coupe_axe(a); g = np.radians(np.linspace(-35, -180, 7)); c = [(.315 * math.cos(v), .315 * math.sin(v)) for v in g] + [(-.40, -.02), (-.40, -.36), (.10, -.42), (.30, -.30)]; return loft(np.stack([O + x * t + y * n for x, y in c], 1), "peinture_noire")


''' + s[b:]
r("[-.64, -.13, -.20, -.34, -.41, -.58], [-.69, -.74, -.77, -.92, -.97, -.63]", "[-.64, -.32, -.31, -.32, -.33, -.58], [-.69, -.74, -.77, -.92, -.97, -.63]")
r("a = np.linspace(-198.97, EN1 + .12, 13); C1 = np.concatenate([_carte_axe(a, EC(a) - .02)", "a = np.linspace(-198.97, EN1 + .12, 13); C1 = np.concatenate([_carte_axe(a, np.maximum(EC(a) - .02, .312))")
a = s.index("def embouts():"); b = s.index("def rivets_baguette():")
s = s[:a] + '''def embouts():
    """la bande ronde continue au-dela des noeuds, devant et derriere la porte, et s'efface en bout [M] F-HAHF, N330KT."""
    R = Piece()
    for a0, a1 in ((EN0, CH0 + .006), (EN1, CH1 - .006)):
        v = np.array([a0, a0 + .10 * (a1 - a0), a0 + .28 * (a1 - a0), a1]); O, t, n, h = _coupe_axe(v); g = np.radians(np.linspace(-20, 200, 11)); S_ = []
        for j, k in enumerate((.55, .86, 1.0, 1.0)): c = [(R_NOEUD * k * math.cos(q), R_NOEUD * k * math.sin(q) + (1 - k) * -.04) for q in g] + [(-.25, -.24), (.25, -.24)]; S_.append(O[j] + np.array([x for x, _ in c])[:, None] * t[j] + np.array([y for _, y in c])[:, None] * n[j])
        R = R + loft(S_, "fuselage_ext")
    return lisse(R, 40)


''' + s[b:]
r("a = np.arange(-194.4, -241.8, -.68); q = _carte_axe(a, np.interp(a, _AB, _BRI)); return T.seme(revolution([(-.02, .098), (.030, .085), (.058, 0)], 6, \"visserie\", seuil=70), T.reperes(K, q, .072))",
  "a = np.arange(-194.4, -241.8, -.787); q = _carte_axe(a, np.interp(a, _AB, _BRI)); return T.seme(revolution([(-.02, .105), (.030, .092), (.062, 0)], 6, \"visserie\", seuil=70), T.reperes(K, q, .072))      # un point bombe clair tous les 20 mm [M]\n\n\ndef rivets_feuille():\n    a = np.arange(-201.4, -236.6, -1.574); return T.seme(revolution([(-.02, .105), (.030, .092), (.062, 0)], 6, \"visserie\", seuil=70), T.reperes(K, _carte_axe(a, .66), .052))      # sur la porte, un rivet tous les 40 mm [M]")
r('ajoute(noeuds(False) + embouts(), "PC_CHARNIERE_FIXE", "FUSELAGE", "Charnière à piano : nœuds fixes, sur le toit, et blocs d\'arrêt des deux bouts"', 'ajoute(noeuds(False) + embouts() + auget(), "PC_CHARNIERE_FIXE", "FUSELAGE", "Charnière à piano : nœuds fixes, sur le toit, et la bande ronde qui les prolonge devant et derrière la porte"')
r('ajoute(noeuds(True), "PC_CHARNIERE_MOBILE", "PORTE_CABINE", "Charnière à piano : nœuds mobiles, sur la porte"', 'ajoute(noeuds(True) + rivets_feuille(), "PC_CHARNIERE_MOBILE", "PORTE_CABINE", "Charnière à piano : nœuds mobiles, sur la porte, et rivets de leur feuille"')
r('''"Tôle de seuil en aluminium, où se posent les pieds de l'escalier, et la bande noire satinée de son bord extérieur", "[P] [R]", (0, -8, 0)); ajoute(q[2] + q[3], "PC_CONTREMARCHE", "FUSELAGE", "Contremarche entre le seuil et le plancher, avec sa bande bronze", "[P] [E]", (-6, -8, 0), densite=.6)''',
  '''"Tôle de seuil polie, d'une seule pièce, inclinée vers l'extérieur, où se fixent l'escalier et les gâches, et le profil noir à lèvres de son bord", "[P] [M]", (0, -8, 0)); ajoute(q[2], "PC_CONTREMARCHE", "FUSELAGE", "Bord roulé de la moquette, qui couvre le haut de la tôle de seuil, et son filet de bronze", "[P] [E]", (-6, -8, 0), densite=.6)''')
r('"Trois gâches du seuil : un axe d\'acier entre deux joues noires, saisi par les crochets de la porte"', '"Trois gâches du seuil : un galet de bronze entre deux joues noires, saisi par les crochets de la porte"')
r('ajoute(plaquette((22.9574, 1.97, -251.74), .875, -.04, .012, "rouge_vif") + plaquette(', 'ajoute(plaquette((22.9574, 1.97, -251.74), .865, -.04, .009, "fuselage_ext") + plaquette(')
r("y = np.concatenate([[-15.92, -15.6, -15.1, -14.4, -13.7], np.linspace(-12.5, 7.5, 9), [9.6, 11.2, 12.7]])", "y = np.concatenate([[-17.35, -17.0, -16.4, -15.6, -14.5], np.linspace(-12.5, 7.5, 9), [9.6, 11.2, 12.7]])")
r("import Piece, somme, revolution, extrusion, cercle, boite, tige, tube, tore, rot, tra, six_pans, lisse, objet, booleen, jette", "import Piece, somme, revolution, extrusion, cercle, boite, tige, tube, tore, rot, tra, six_pans, lisse, objet, booleen, jette")
open(D + f, "w", encoding="utf-8", newline="").write(s); print(f, "ok")

ed("pieces_fus_escalier.py",
 ("o = P1_ - 1.25 * d + n_ * e_\n", "o = P0 + 1.25 * d + n_ * e_      # pres du bord arriere de la marche basse, qui est en haut quand l'escalier est releve [P] TBM 910\n"),
 ('"""tirette chromee encastree au coin avant du dessous de la marche basse [P] TBM 910 ; son bord brille aussi de face sur N960DH."""', '"""tirette chromee encastree dans le dessous de la marche basse, du cote avant et pres du bord qui est en haut quand l\'escalier est releve [P] TBM 910."""'),
 ("A = K.AXE[0] if s > 0 else K.AXE[1]; h = A[1] + 17.0; M = np.eye(4); ax = (K.AXE[0] - K.AXE[1]) * (1, 0, 1); ax /= np.linalg.norm(ax); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross((0, 1, 0), ax), (0, 1, 0), ax, A; Z = np.diag([1, 1, s, 1.0])      # X vers l'exterieur, Y haut,",
  "A = K.AXE[0] if s > 0 else K.AXE[1]; E_, t_, n_, l_ = MPC.seuil(A[2]); n_ = np.r_[n_[0], 0]; h = float((A - np.r_[E_[0], A[2]]) @ n_); M = np.eye(4); ax = (K.AXE[0] - K.AXE[1]) * (1, 0, 1); ax /= np.linalg.norm(ax); n_ -= (n_ @ ax) * ax; n_ /= np.linalg.norm(n_); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(n_, ax), n_, ax, A; Z = np.diag([1, 1, s, 1.0])      # X vers l'exterieur le long de la tole inclinee, Y normale a la tole,"),
 ("noir = noir + dalle(rect(1.86, 1.62, .20, -.42, .12), 0, .125,", "noir = noir + dalle(rect(1.86, 1.62, .20, -.52, .12), 0, .125,"),
 ("for x_, z_ in ((-1.14, -.42), (-1.14, .66), (.28, .74)):", "for x_, z_ in ((-1.24, -.42), (-1.24, .66), (.18, .74)):"),
 ('''    for w in (1.56, 2.36): R = R + dalle(rect(.92, .72, .07, -1.62, w), -.235, .13, .04, 0, [], NOIR).T(PL) + tete(.27, .06, "croix", LAITON, 14).T(PL @ tra(-1.70, w, .105))
''', '''    for w in (1.56, 2.36):      # posees sur la tole inclinee, au droit de l'echancrure du palier
        q = K.E0 @ PL @ np.array([-1.62, w, 0, 1.0]); E_, t_, n_, l_ = MPC.seuil(q[2]); p = E_[0] + (E_[0][0] - q[0]) / -t_[0][0] * t_[0]; M = np.linalg.inv(K.E0) @ repere((*p, q[2]), (*n_[0], 0), (*-t_[0], 0)); R = R + dalle(rect(.92, .72, .07), 0, .55, .04, 0, [], NOIR).T(M) + tete(.27, .06, "croix", LAITON, 14).T(M @ tra(.08, 0, .535))
'''),
)
