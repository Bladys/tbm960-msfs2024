# ================================================================== 9. alternateur, cloche, boîtier : ici (x, h, a) en mm dans le repère du chariot
HA = G.ALTERNATEUR["h_axe"]; AXE_ALT = tra(0, HA * m, 0); AILE, GRIS, CUIV = "gb_alu_aillettes", "gb_gris", "cuivre"
BOITE = dict(x=(-104.0, 98.0), h=(140.0, 345.0), a=(-165.0, -103.4))             # mesuré sur la photo et le plan : la boîte grise est entre a -165 et -103, et non entre -207 et -165
FENTE = dict(a=(-142.0, -126.0), h=(190.0, 284.0))


def _profil_alternateur():
    """section du profilé d'aluminium (x, h - axe) : large facette claire, gorge du tirant, facette basse inclinée, ailettes fines en haut et en bas (photo du vrai chariot)"""
    D = [(44, -92), (44, -96), (92, -96), (92, -93), (62, -93), (62, -88.5), (94, -88.5), (94, -85.5), (68, -85.5), (68, -81), (95, -81), (95, -78), (84, -78), (95, -37), (89, -35), (89, -19), (97, -17), (97, 27), (87, 29), (87, 33), (96, 33), (96, 36), (84, 36), (84, 41), (94, 41), (94, 44), (79, 44), (77, 50), (91, 50), (91, 53), (73, 53), (60, 84), (60, 96), (57, 96), (55, 87), (45.5, 87), (43.5, 96), (40.5, 96), (38.5, 87), (30, 87), (28, 96), (25, 96), (23, 87)]
    return D + [(-x, y) for x, y in D[::-1]]


def _flasque(a0, a1, bouts):
    """flasque de fonderie carré à coins ronds"""
    return an(rect(197, 197, 36, 0, 0, 30), [(1.6, a0), (0, a0 + 1.6), (0, a1 - 1.6), (1.6, a1)], ALU, AXE_ALT, bouts=bouts)


def alternateur():
    """alternateur 400 Hz : profilé à ailettes, flasques et leurs quatre vis, plaque rivée, boîte à bornes sur le dessus, pied arrière"""
    p = an(_profil_alternateur(), [(0, -96), (0, 23)], AILE, AXE_ALT, bouts=(False, False)) + _flasque(-103, -94.6, (True, True)) + _flasque(21.6, 30, (True, True)) + somme([v_hex(5.4, h=.8).T(AXE_ALT @ rp((x, y, 30), AVANT)) for x in (-84, 84) for y in (-64, 64)])
    p = p + bo(-98.2, -96.8, 257, 293, -78, -14, "plaque_alu") + somme([rv([(0, 2), (.9, 1.4), (.9, 0)], 5, "alu_brut", rp((-98.2, h, a), DROITE)) for h in (260.4, 289.6) for a in (-74.6, -17.4)])      # plaque signalétique
    p = p + bo(-34, 46, 358, 377, -92, -20, "alu_coule") + bo(-36, 48, 376.8, 380.5, -94, -18, "alu_coule", 1.0) + pose(v_hex(3.6, h=.7), [((x, 380.4, a), HAUT) for x in (-31, 43) for a in (-89, -23)])
    return p + bo(-86, 86, 157, 162, -101, -68, ALU) + bo(-72, 72, 161.6, 180, -102.4, -95.2, ALU) + somme([ex(cd([(-95.6, 161.8), (-70, 161.8), (-95.6, 176)]), s * 58 - 3, s * 58 + 3, ALU, M=FD) for s in (-1, 1)])


def cloche():
    """couronne ajourée du ventilateur d'alternateur et cloche d'accouplement boulonnée sur le couvercle arrière du moteur"""
    n = 12; th = [30 * i + d for i in range(n) for d in (-10, 10)]; A = [30.0, 36.0, 57.0, 63.0]; r, r1 = 97.0, 88.0; V, F, U = [], [], []; N = 2 * n
    for q in (r, r1):
        for a in A: V += [(q * math.cos(math.radians(t)) * m, q * math.sin(math.radians(t)) * m, a * m) for t in th]
    for k in range(3):
        for j in range(N):
            if k == 1 and j % 2 == 0: continue                                    # ouïe
            i = (j + 1) % N; F.append((k * N + j, k * N + i, (k + 1) * N + i, (k + 1) * N + j)); u0, u1 = [(th[q % N] + 360 * (q // N)) * PI / 180 * r * m + 30 * (j // 8) for q in (j, j + 1)]; U.append([(u0, A[k] * m), (u1, A[k] * m), (u1, A[k + 1] * m), (u0, A[k + 1] * m)])
    o = 4 * N
    for j in range(0, N, 2):                                                      # tranches des ouïes
        a, b, c, d = N + j, N + j + 1, 2 * N + j + 1, 2 * N + j
        for s, (e, f) in enumerate(((b, a), (c, b), (d, c), (a, d))): w = math.dist(V[e], V[f]); F.append((f, e, e + o, f + o)); U.append([(100 + 3 * s, j * .4), (100 + 3 * s + w, j * .4), (100 + 3 * s + w, j * .4 + .27), (100 + 3 * s, j * .4 + .27)])
    for j in range(N):                                                            # face avant de la couronne, fermée jusqu'au tambour
        i = (j + 1) % N; F.append((3 * N + j, 3 * N + i, o + 3 * N + i, o + 3 * N + j)); u0, u1 = [(th[q % N] + 360 * (q // N)) * PI / 180 * r * m + 30 * (j // 8) for q in (j, j + 1)]; U.append([(u0, 63 * m), (u1, 63 * m), (u1, 72 * m), (u0, 72 * m)])
    p = B.propre(garde_sens(Piece().ajoute(V, F, U, ALU))) + rv([(31, 91.5), (62, 91.5)], 18, "noir_mat")
    p = p + rv([(62.5, 90), (103, 90), (107, 105), (118.7, 105), (118.7, 0)], 26, ALU, seuil=50)
    for i in range(6): p = p + bo(86, 102, -2.5, 2.5, 62, 106, ALU, 0, rot("Z", 60 * i))
    return garde_sens((p + somme([v_hex(8).T(tra(97.5 * math.cos(math.radians(60 * i + 30)) * m, 97.5 * math.sin(math.radians(60 * i + 30)) * m, 106.6 * m) @ rot("Y", 180)) for i in range(6)])).T(AXE_ALT))


def etoupe(p, d, r, n=8):
    """presse-étoupe : six pans et écrou à dôme ; hauteur 19 mm"""
    return rv([(0, r + 5.4), (7, r + 5.4), (7, r + 3.6)], 6, PLAST, rp(p, d), seuil=20) + rv([(6.6, r + 4.2), (15, r + 4.2), (19, r + .3)], n, PLAST, rp(p, d), seuil=60)


def boitier():
    """boîte grise à l'arrière de l'alternateur : sur la joue droite, fente verticale noire et sa barrette claire, deux vis ; couvercle arrière vissé"""
    (x0, x1), (h0, h1), (a0, a1) = BOITE["x"], BOITE["h"], BOITE["a"]; f = [(FENTE["a"][0], FENTE["h"][0]), (FENTE["a"][1], FENTE["h"][0]), (FENTE["a"][1], FENTE["h"][1]), (FENTE["a"][0], FENTE["h"][1])]; C_ = [(a0 + 3, h0), (a1 - 5, h0), (a1, h0 + 5), (a1, h1 - 5), (a1 - 5, h1), (a0 + 3, h1), (a0, h1 - 3), (a0, h0 + 3)]
    p = bl(cd(C_), 90, -x0, 2.4, GRIS, trous=[f], M=FD) + an(cd(C_), [(2.4, -x1), (0, 2.4 - x1), (0, 90.6)], GRIS, FD, bouts=(True, False)) + bo(-92.4, -91.4, f[0][1] - 2, f[2][1] + 2, f[0][0] - 2, f[1][0] + 2, "noir_mat")
    p = p + bo(-102.4, -95, f[0][1] + 3, f[2][1] - 3, -132.4, -128.4, "gb_zingue") + pose(v_hex(7), [((x0, h, -134), DROITE) for h in (311, 163)])
    p = p + bl([(-x, h) for x, h in ((-94, 150), (88, 150), (88, 335), (-94, 335))][::-1], 0, 2.4, .8, GRIS, M=tra(0, 0, a0 * m) @ FAR) + pose(v_creuse(4, n=6), [((x, h, a0 - 2.3), ARRIERE) for x in (-88, 82) for h in (157, 270)])
    # coude orientable d'où part la gaine du courant alternatif
    q = (-82.0, h1, -134.0); return p + rv([(0, 17), (7, 17), (7, 14)], 6, PLAST, rp(q, HAUT), seuil=20) + balaye(coude(np.array([q, (-82, h1 + 28, -134), (-107, h1 + 28, -134)]) * m, 15 * m, 23), 13.0 * m, 10, PLAST, bouts=False) + rv([(0, 13), (0, 15.4), (9, 15.4), (12, 11)], 10, PLAST, rp((-104, h1 + 28, -134), DROITE), seuil=60)


def berceau():
    """cadre plat boulonné sur l'arrière de la platine : il porte le pied de l'alternateur"""
    return ex(ch([(-84, 128), (-84, -101), (84, -101), (84, 128), (50, 128), (50, -66), (-50, -66), (-50, 128)]), 130.4, 136, "gb_noir", M=FH)


def plots():
    """caoutchoucs : quatre cales sous les pieds du moteur, deux silentblocs sous le pied de l'alternateur"""
    p = somme([bo(s * 120 - 21, s * 120 + 9, 130.1, 135.9, a - 18, a + 18, "caoutchouc_noir") for s in (-1, 1) for a in G.PIEDS["a"]])
    return p + somme([rv([(136, 13.5), (139, 12), (154, 12), (157, 13.5)], 10, "caoutchouc_noir", rp((s * 66, 0, -84.5), HAUT)) for s in (-1, 1)])


# ================================================================== 10. platine
TUBE = (150.0, 280.0)                                                             # descente de l'échappement (x, a) : entre les deux dernières traverses du châssis, dans une échancrure de la platine
FIX_PLATINE = [(s * 152, a) for s in (-1, 1) for a in (105, 220, 340)]            # boulons au droit des trois traverses du module châssis


def platine():
    """platine d'acier sous le moteur, posée sur les trois traverses ; échancrure pour l'échappement, jour d'allègement devant"""
    (a0, a1), x, (h0, h1) = G.PLATINE["a"], G.PLATINE["x"], G.PLATINE["h"]; tx, ta = TUBE; r = 18.0
    C_ = [(-x, a0 + 14), (-x + 14, a0), (x - 14, a0), (x, a0 + 14), (x, ta - r)] + [(tx - r * math.sin(t), ta - r * math.cos(t)) for t in np.linspace(0, PI, 7)] + [(x, ta + r), (x, a1 - 14), (x - 14, a1), (-x + 14, a1), (-x, a1 - 14)]
    return bl(ch(C_), h0 + .3, h1, .8, "gb_noir", .8, trous=[ch(rect(150, 40, 9, 0, 386, 45))], M=FH)


def visserie_platine():
    return pose(v_bride(8), [((x, 130, q), HAUT) for x, q in FIX_PLATINE]) + pose(v_hex(8), [((s * 66, 136, q), HAUT) for s in (-1, 1) for q in (88, 118)]) + pose(v_hex(8), [((s * 66, 162, -84.5), HAUT) for s in (-1, 1)])


# ================================================================== 11. échappement
_s = np.array(SORTIE); _o = BOUT_POT + (0, G.MOTEUR["h_pieds"], G.MOTEUR["a"]); X_T = 184.3; R_ECH = 13.5
ECH = [tuple(_o + _s * 14), (X_T, _o[1] + _s[1] * (X_T - _o[0]) / _s[0], 187), (X_T, 262, 187), (TUBE[0], 178, TUBE[1]), (TUBE[0], 106, TUBE[1])]


def echappement():
    """tube d'inox court : de la sortie du pot vers le bas, derrière puis sous le solénoïde, enfin à travers l'échancrure de la platine ; embout biseauté ; collier du haut et bride sur le carter"""
    Q = coude(np.array(ECH) * m, [q * m for q in (26, 44, 40)], 25); p = balaye(Q, R_ECH * m, 12, "inox_bleui", bouts=False); (x, a), n, R = TUBE, 14, []
    for r, h, b in ((15.8, 116, 0), (15.8, 94, 1), (14.2, 94, 1), (14.2, 112, 0)): R.append([(x + r * math.cos(2 * PI * i / n), h + b * .55 * r * math.cos(2 * PI * i / n), a + r * math.sin(2 * PI * i / n)) for i in range(n)])
    p = p + peau(R, "inox_poli", bouts=(False, False)) + rv([(116, 15.8), (118, 14.8), (118, 13)], n, "inox_poli", rp((x, 0, a), HAUT))
    M = rp(_o + _s * 18, SORTIE, (0, 0, 1)); p = p + rv([(-5.5, 16), (-5.5, 17.8), (5.5, 17.8), (5.5, 16)], 14, "gb_zingue", M) + bo(16, 27, -5, 5, -5.5, 5.5, "gb_zingue", 0, M) + v_hex(5).T(M @ tra(22 * m, 5 * m, 0) @ rot("X", -90))
    i = int(np.argmax(Q[1:, 1] < 268 * m)); t = Q[i + 1] - Q[i]; c = (Q[i] + t * (268 * m - Q[i, 1]) / t[1]) / m; y, z = c[1], c[2]                                # bride basse : elle suit la pente du tube, une patte vissée sur le carter la tient
    return p + rv([(-5, 13.4), (-5, 15.2), (5, 15.2), (5, 13.4)], 12, "gb_zingue", rp(c, t, (-1, 0, 0))) + bo(129, c[0] - 13, y - 4, y + 4, z - 2.5, z + 2.5, "gb_zingue") + bo(126.6, 129.4, y - 10, y + 6, z - 17, z + 4, "gb_zingue") + v_hex(6).T(rp((129.4, y - 2, z - 9.5), GAUCHE))


def ecran():
    """écran thermique d'inox en demi-coque : il protège le solénoïde du démarreur et son câble, posé sur le tube par deux brides"""
    a, b = np.array(ECH[2], float), np.array(ECH[3], float); t = (b - a) / np.linalg.norm(b - a); M = rp(a, t, HAUT); L = np.linalg.norm(b - a); A = np.radians(np.linspace(-78, 78, 8)); C_ = [(21.5 * math.cos(q), 21.5 * math.sin(q)) for q in A] + [(20.3 * math.cos(q), 20.3 * math.sin(q)) for q in A[::-1]]
    return ex(C_, 26, L - 22, "isolant_alu", M=M) + somme([rv([(z, 13.5), (z, 20.5), (z + 9, 20.5), (z + 9, 13.5)], 8, "gb_zingue", M, ang0=-80, tour=160) for z in (36, L - 42)])


# ================================================================== 12. organes électriques
PLAN_EQ = 349.0                                                                   # dessus de l'équerre d'équipement


def equerre():
    """équerre zinguée vissée sur la boîte grise : elle porte le contacteur de batterie et la barre de masse, et derrière elle le redresseur (plan : tôle à h 350 et organe pendu entre a -207 et -165)"""
    C_ = [(-104, 346), (-104, 349), (-205.4, 349), (-207, 347.4), (-207, 288), (-204, 288), (-204, 346)]; return ex(cd(C_), -96, 62, "gb_zingue", M=FD) + pose(v_creuse(5, n=6), [((x, 349, a), HAUT) for x in (-54, 88) for a in (-112, -158)])


RED = dict(x=(-20.0, 74.0), h=(298.0, 332.0), a=(-237.0, -207.3)); X_RED = [-10 + 18.5 * i for i in range(5)]      # pont redresseur ; bornes : trois alternatives, plus, moins


def redresseur():
    """pont redresseur noir et ses cinq bornes, serré sur un radiateur à ailettes"""
    p = bo(*RED["x"], *RED["h"], *RED["a"], PLAST, 1.6) + pose(v_hex(5.4, CUIV, 1.0), [((x, 315, RED["a"][0]), ARRIERE) for x in X_RED]); n = 8; C_ = [(-203.8, 289)]
    for i in range(n): h = 290 + 7.2 * i; C_ += [(-198.5, h), (-170, h + .3), (-170, h + 1.9), (-198.5, h + 2.2)]
    return p + ex(cd(C_ + [(-198.5, 345), (-203.8, 345)]), -92, 58, "anodise_noir", M=FD)


CONT = (12.0, -136.0); BAR = (72.0, -182.0)                                       # contacteur (x, a) ; milieu de la barre de masse


def contacteur():
    """contacteur de batterie : bobine zinguée, tête isolante, deux gros goujons de cuivre et deux bornes de commande"""
    x, a = CONT; M = rp((x, PLAN_EQ, a), HAUT, (1, 0, 0)); p = rv([(0, 23), (2.4, 23), (2.4, 18.6), (37, 18.6)], 14, "gb_zingue", M, seuil=40) + rv([(36, 18.6), (36, 21), (48, 21), (50, 18.5), (50, 0)], 14, PLAST, M, seuil=50) + bo(-2, 2, -16, 16, 49.5, 58, PLAST, 0, M)
    p = p + somme([cable([(x + s * 7, 377, a + 23), (x + s * 6.6, 377, a + 32), (x + s * 5, 371, a + 40), (x + s * 4, 368, a + 46)], 1.9, "gb_rouge" if s > 0 else "gb_gaine", 5, 40) for s in (-1, 1)])      # commande de la bobine, depuis la boîte à bornes
    return p + somme([rv([(49, 4), (69, 4), (69, 0)], 7, CUIV, M @ tra(s * 11.5 * m, 0, 0)) for s in (-1, 1)]) + somme([bo(s * 7 - 2.5, s * 7 + 2.5, -25, -18, 24, 30, CUIV, 0, M) for s in (-1, 1)])


def barre_masse():
    """barre de masse en cuivre sur deux isolateurs"""
    x, a = BAR; return bo(x - 27, x + 23, 364, 368, a - 8, a + 8, CUIV) + somme([rv([(349, 6.4), (364, 6.4)], 7, "gb_rouge", rp((x + s, 0, a), HAUT)) for s in (-14, 14)]) + pose(v_hex(5), [((x + s, 368, a), HAUT) for s in (-14, 14)])


REG = dict(x=(-99.0, -53.0), h=(368.0, 403.0), a=(-96.0, -26.0))


def regulateur():
    """régulateur de tension RS525 dans son boîtier, posé sur l'alternateur par deux équerres ; son câble va à la boîte à bornes"""
    (x0, x1), (h0, h1), (a0, a1) = REG["x"], REG["h"], REG["a"]; p = bo(x0 + 1.4, x1, h0, h1, a0, a1, "gb_sombre", 1.4) + bo(x0 - .6, x0 + 1.6, h0 - .8, h1 + .8, a0 - .8, a1 + .8, "gb_sombre", .8)
    p = p + pose(v_hex(3.4, h=.6), [((x0 - .5, h, a), DROITE) for h in (h0 + 3.6, h1 - 3.6) for a in (a0 + 3.6, a1 - 3.6)]) + somme([bo(-92, -56, 360, 368.4, a - 7, a + 7, "gb_zingue") for a in (-84, -38)]) + etoupe((-74, 386, a1), AVANT, 3.6, 7)
    return p + cable([(-74, 386, -8), (-73.5, 385.5, 2), (-66, 383, 10.5), (-54, 379, 10.5), (-46.5, 375.5, 1), (-44.5, 372.6, -12), (-41, 371.6, -22), (-33, 371.4, -27.5)], 3.4, "gb_gaine", 7, 19) + rv([(-.4, 5.2), (3, 5.2), (4, 3)], 6, "caoutchouc_noir", rp((-34, 371.4, -26.8), DROITE), seuil=70)


# ================================================================== 13. faisceaux
R_C = 5.5                                                                         # gros câbles de 11 mm : ils passent dans les presse-étoupes de la batterie (alésage 11,2 mm au module châssis)


def _cosse(M, r, q, t, l=8.0):
    """cosse étamée : palette, écrou, douille sertie de q vers t ; rend la pièce et le départ du câble"""
    return ex([(-6, -7), (0, -8), (l + r, -r - .6), (l + r, r + .6), (0, 8), (-6, 7)], 0, 2.4, "visserie", M=M) + v_hex(6.6).T(M @ tra(0, 0, 2.4 * m)) + rv([(0, 0), (1.6, r + 1.4), (15, r + 1.4), (15.4, r - .3)], 7, "visserie", rp(q, t)), q + np.array(t, float) * 13


def cosse(o, n, d, r=R_C):
    """cosse droite ; o : pied sur la borne (mm), n : axe du goujon, d : direction du câble"""
    o, n, d = np.array(o, float), np.array(n, float), np.array(d, float); return _cosse(rp(o, n, d), r, o + d * 11 + n * r * .7, d)


def cosse_coudee(b, d, r=R_C):
    """cosse coudée à 90 degrés sur un goujon tourné vers l'arrière : la douille part vers l'arrière, décalée de d"""
    b, d = np.array(b, float), np.array(d, float); return _cosse(rp(b, ARRIERE, d), r, b + d * (r + 8), ARRIERE)


def cable(P, r, fin, n=7, ang=16.0): return balaye(allege(souple(np.asarray(P, float) * m, .08), ang, 5.0), r * m, n, fin, bouts=False)


def gaine(P, r, creux, pas_, n=8):
    """gaine annelée : anneaux de pas_ mm, rayon r au sommet"""
    Q = souple(np.array(P, float) * m, .02); L = float(B.longueur(Q)[-1]); k = 2 * max(2, round(L / m / pas_)); S = np.array([B.au_long(Q, L * i / k)[0] for i in range(k)] + [Q[-1]]); return balaye(S, np.where(np.arange(k + 1) % 2 == 0, r - creux, r) * m, n, "tuyau_annele", bouts=False)


def _en(P, a):
    """point et direction du câble P (tel que cable() le dessine) au premier passage à l'abscisse a"""
    Q = allege(souple(np.array(P, float) * m, .08), 16.0, 5.0); i = int(np.argmax((Q[:-1, 2] - a * m) * (Q[1:, 2] - a * m) <= 0)); t = Q[i + 1] - Q[i]; return (Q[i] + t * (a * m - Q[i, 2]) / t[2]) / m, t / np.linalg.norm(t)


def bride(P, Q, a, x):
    """bride de plastique qui serre deux câbles l'un sur l'autre et se visse sur l'alternateur en x"""
    (p, t), (q, _) = _en(P, a), _en(Q, a); c = (p + q) / 2; e = math.dist(p, q) / 2; M = rp(c, t, p - c)
    return ex(enveloppe([(e, 0, R_C + 2.6), (-e, 0, R_C + 2.6)], 6), -3, 3, PLAST, M=M) + bo(x, c[0], c[1] - 5, c[1] + 5, c[2] - 3, c[2] + 3, PLAST)


BAT = lambda x: [(x, 392, -366.4), (x, 391.6, -348)]                              # sortie des presse-étoupes de la batterie


def faisceaux():
    """rend {nom: (groupe, Piece)} ; chaque câble a deux bouts raccordés"""
    F = {}; h_c = PLAN_EQ + 60.0; cx, ca = CONT; bx, ba = BAR; a0 = RED["a"][0] - 5; bt = "gb_gaine"
    p, s = cosse((cx - 11.5, h_c, ca), HAUT, ARRIERE); F["CABLE_PLUS"] = "CHARIOT", p + cable(BAT(-60) + [(-57, 387, -310), (-46, 385, -262), (-18, 397, -204), tuple(s)], R_C, "gb_rouge")
    p, s = cosse((bx - 21, 368, ba), HAUT, ARRIERE); F["CABLE_MOINS"] = "CHARIOT", p + cable(BAT(60) + [(59, 382, -310), (54, 371, -262), tuple(s)], R_C, bt)
    # contacteur -> solénoïde et barre de masse -> bloc moteur, côte à côte sur le flanc gauche de l'alternateur
    p, s = cosse((cx + 11.5, h_c, ca), HAUT, GAUCHE); p2, s2 = cosse_coudee((SOL[0], G.MOTEUR["h_pieds"] + BORNE_B, G.MOTEUR["a"] - 13.3), DROITE); r = [tuple(s), (66, 411, -134), (88, 402, -122), (102, 383, -97), (108, 360, -68), (109.5, 341, -40), (109.5, 323, 8), (111, 306, 56), (121, 291, 108), (136, 284, 146), tuple(s2)]
    k, s = cosse((bx + 16, 368, ba), HAUT, GAUCHE); k2, s2 = cosse_coudee((113.0, G.MOTEUR["h_pieds"] + 134, G.MOTEUR["a"] - 93 - 5.0), BAS); q = [tuple(s), (128, 368, -177), (138, 357, -158), (133, 343, -126), (119, 332, -84), (109.5, 328.4, -42), (109.5, 309.6, 8), (111, 291, 50), (113, 268, 74), tuple(s2)]
    F["CABLE_DEMARREUR"] = "MOTEUR", p + p2 + cable(r, R_C, "gb_rouge") + bride(r, q, -40, 96) + bride(r, q, 25, 97); F["CABLE_MASSE"] = "MOTEUR", k + k2 + cable(q, R_C, bt)
    # gaines annelées vers les presse-étoupes du caisson du pupitre
    F["GAINE_ALTERNATIF"] = "CHARIOT", gaine([(-112, 373, -134), (-122, 374.5, -133), (-139, 385, -130), (-148.5, 402, -124), (-150, 413, -120), (-150, 424, -120)], 10.4, 1.8, 6.8)
    F["GAINE_COMMANDE"] = "CHARIOT", etoupe((6, 380.5, -56), HAUT, 10.4, 10) + gaine([(6, 393, -56), (6, 400, -56), (4, 407, -57.4), (.6, 415, -59.6), (0, 424, -60)], 10.4, 1.8, 6.8)
    # redresseur : arrivée alternative depuis la boîte grise, départs vers le contacteur et la masse
    F["CABLES_REDRESSEUR"] = "MOTEUR", etoupe((-62, 300, BOITE["a"][0] - 2.4), ARRIERE, 5.4) + cable([(-62, 300, -182), (-62, 300, -206), (-55, 302, -234), (-40, 307, -250), (-26, 311, -254)], 5.4, "cable_blanc") \
        + somme([cable([(-28, 311, -254), (x - 9, 314, -254), (x, 315, a0)], 2.3, bt, 5, 30) for x in X_RED[:3]]) + cable([(X_RED[3], 315, a0), (44, 318, -254), (32, 340, -254), (10, 364, -232), (-14, 377, -208), (-24, 390, -184), (-20, 400, -158), (-11, 403.5, -142), (cx - 12, 404, ca)], 4.4, "gb_rouge", 7, 24) \
        + cable([(X_RED[4], 315, a0), (66, 318, -254), (76, 338, -254), (76, 361, -224), (72, 369.5, ba - 12), (72, 370, ba)], 4.4, bt, 7, 24) + v_hex(5).T(rp((72, 368, ba), HAUT))
    # sécurité de température (thermocontact de la culasse) et arrêt du moteur (électro-aimant) : de la boîte à bornes, ils suivent le couvercle arrière du moteur
    t = (-42.0, 136 + 356, 212 - 52.6); F["CABLE_THERMOSTAT"] = "MOTEUR", rv([(-1, 7), (4, 7), (4, 4.6), (9, 4.6)], 6, CUIV, rp(t, ARRIERE), seuil=20) + rv([(8, 5.4), (17, 5.0), (20, 3)], 7, PLAST, rp(t, ARRIERE)) + cable([_dp(t, ARRIERE, 18), _dp(t, ARRIERE, 25), (-43, 476, 130), (-43, 430, 129), (-37, 394, 118), (-22, 380, 90), (-6, 374.5, 50), (0, 373.5, 24), (2, 369, -4), (2, 368, -22)], 3.2, bt) + rv([(0, 6.4), (3.4, 5.2), (3.4, 3)], 8, "caoutchouc_noir", rp((2, 368, -20), AVANT))
    s = (STOP[0], STOP[1] + 136, 212 - 58.0); F["CABLE_ARRET"] = "MOTEUR", etoupe((-20, 368, -20), AVANT, 3.4, 7) + cable([(-20, 368, -3), (-21, 370, 8), (-26, 374, 26), (-45, 372, 60), (-76, 361, 94), (-106, 340, 109), (-128, 304, 109), (-139, 270, 111), (-149, 246, 123), (-161, 231, 139), s], 3.4, bt)
    return F


def _dp(p, d, l): return tuple(np.array(p, float) + np.array(d, float) * l)


