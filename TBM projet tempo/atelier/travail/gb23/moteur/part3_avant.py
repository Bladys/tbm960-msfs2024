# ================================================================== 9. alternateur, cloche, boîtier : ici (x, h, a) en mm dans le repère du chariot
HA = G.ALTERNATEUR["h_axe"]; AXE_ALT = tra(0, HA * m, 0); AILE, GRIS = "gb_alu_aillettes", "gb_gris"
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
    """alternateur 400 Hz : profilé à ailettes, flasques, quatre tirants, plaque rivée, boîte à bornes sur le dessus"""
    p = an(_profil_alternateur(), [(0, -96), (0, 23)], AILE, AXE_ALT, bouts=(False, False)) + _flasque(-103, -94.6, (False, True)) + _flasque(21.6, 30, (True, False))
    for x, y in ((93.4, -27), (-93.4, -27), (34.2, 91.6), (-34.2, 91.6)): p = p + rv([(-95, 3.2), (22, 3.2)], 6, "gb_zingue", AXE_ALT @ tra(x * m, y * m, 0)) + v_hex(5.4, h=.8).T(AXE_ALT @ rp((x, y, 30), AVANT))
    p = p + bo(-98.2, -96.8, 257, 293, -78, -14, "plaque_alu") + somme([rv([(0, 2), (.9, 1.4), (.9, 0)], 6, "alu_brut", rp((-98.2, h, a), DROITE)) for h in (260.4, 289.6) for a in (-74.6, -17.4)])      # plaque signalétique
    return p + bo(-34, 46, 358, 377, -92, -20, "alu_coule", 1.5) + bo(-36, 48, 377, 380.5, -94, -18, "alu_coule", 1.0) + pose(v_creuse(4, n=6), [((x, 380.4, a), HAUT) for x in (-31, 43) for a in (-89, -23)])


def cloche():
    """couronne ajourée du ventilateur d'alternateur et cloche d'accouplement boulonnée sur le couvercle arrière du moteur"""
    n = 12; th = [30 * i + d for i in range(n) for d in (-10, 10)]; A = [30.0, 36.0, 57.0, 63.0]; r, r1 = 97.0, 90.0; V, F, U = [], [], []; N = 2 * n
    for q in (r, r1):
        for a in A: V += [(q * math.cos(math.radians(t)) * m, q * math.sin(math.radians(t)) * m, a * m) for t in th]
    for k in range(3):
        for j in range(N):
            if k == 1 and j % 2 == 0: continue                                    # ouïe
            i = (j + 1) % N; F.append((k * N + j, k * N + i, (k + 1) * N + i, (k + 1) * N + j)); u0, u1 = [(th[q % N] + 360 * (q // N)) * PI / 180 * r * m + 30 * (j // 8) for q in (j, j + 1)]; U.append([(u0, A[k] * m), (u1, A[k] * m), (u1, A[k + 1] * m), (u0, A[k + 1] * m)])
    o = 4 * N
    for j in range(0, N, 2):                                                      # tranches des ouïes
        a, b, c, d = N + j, N + j + 1, 2 * N + j + 1, 2 * N + j
        for s, (e, f) in enumerate(((b, a), (c, b), (d, c), (a, d))): w = math.dist(V[e], V[f]); F.append((e, f, f + o, e + o)); U.append([(100 + 3 * s + w, j * .4), (100 + 3 * s, j * .4), (100 + 3 * s, j * .4 + .27), (100 + 3 * s + w, j * .4 + .27)])
    p = B.propre(garde_sens(Piece().ajoute(V, F, U, ALU))) + rv([(34, 78), (60, 78)], 16, "noir_mat")
    p = p + rv([(62.8, 97), (66, 90), (103, 90), (107, 105), (118.7, 105)], 28, ALU, seuil=50)
    for i in range(6): p = p + bo(86, 102, -2.5, 2.5, 64, 106, ALU, 0, rot("Z", 60 * i))
    return garde_sens((p + somme([v_hex(8).T(tra(97.5 * math.cos(math.radians(60 * i + 30)) * m, 97.5 * math.sin(math.radians(60 * i + 30)) * m, 105 * m) @ rot("Y", 180)) for i in range(6)])).T(AXE_ALT))


def etoupe(p, d, r, n=10):
    """presse-étoupe : six pans et écrou à dôme ; hauteur 19 mm"""
    return rv([(0, r + 5.4), (7, r + 5.4), (7, r + 3.6)], 6, PLAST, rp(p, d), seuil=20) + rv([(6.6, r + 4.2), (15, r + 4.2), (19, r + .3)], n, PLAST, rp(p, d), seuil=60)


def boitier():
    """boîte grise à l'arrière de l'alternateur : sur la joue droite, fente verticale noire et sa barrette claire, deux vis ; couvercle arrière vissé"""
    (x0, x1), (h0, h1), (a0, a1) = BOITE["x"], BOITE["h"], BOITE["a"]; f = [(FENTE["a"][0], FENTE["h"][0]), (FENTE["a"][1], FENTE["h"][0]), (FENTE["a"][1], FENTE["h"][1]), (FENTE["a"][0], FENTE["h"][1])]; C_ = [(a0 + 3, h0), (a1 - 5, h0), (a1, h0 + 5), (a1, h1 - 5), (a1 - 5, h1), (a0 + 3, h1), (a0, h1 - 3), (a0, h0 + 3)]
    p = bl(cd(C_), 90, -x0, 2.4, GRIS, trous=[f], M=FD) + an(cd(C_), [(2.4, -x1), (0, 2.4 - x1), (0, 90.6)], GRIS, FD, bouts=(True, False)) + bo(-92.4, -91.4, f[0][1] - 2, f[2][1] + 2, f[0][0] - 2, f[1][0] + 2, "noir_mat")
    p = p + bo(-102.4, -95, f[0][1] + 3, f[2][1] - 3, -132.4, -128.4, "gb_zingue") + pose(v_hex(7), [((x0, h, -134), DROITE) for h in (311, 163)])
    p = p + bl([(-x, h) for x, h in ((-94, 150), (88, 150), (88, 335), (-94, 335))][::-1], 0, 2.4, .8, GRIS, M=tra(0, 0, a0 * m) @ FAR) + pose(v_creuse(4, n=6), [((x, h, a0 - 2.3), ARRIERE) for x in (-88, 82) for h in (157, 270)])
    # coude orientable de la gaine alternative, départ du câble du thermostat
    q = (-82.0, h1, -134.0); return p + rv([(0, 17), (7, 17), (7, 14)], 6, PLAST, rp(q, HAUT), seuil=20) + tb([q, (-82, h1 + 28, -134), (-107, h1 + 28, -134)], 13.0, 12, PLAST, R=15) + rv([(0, 15.4), (9, 15.4), (12, 12)], 12, PLAST, rp((-104, h1 + 28, -134), DROITE), seuil=50) + etoupe((60, h1, -120), HAUT, 4)


def berceau():
    """cadre plat boulonné sur l'arrière de la platine : il porte le pied arrière de l'alternateur"""
    return ex(ch([(-84, 128), (-84, -101), (84, -101), (84, 128), (50, 128), (50, -66), (-50, -66), (-50, 128)]), 130.4, 136, "gb_noir", M=FH) + bo(-88, 88, 157, 162, -101, -68, ALU) + bo(-72, 72, 161.6, 178, -102.4, -95.2, ALU) + somme([ex(cd([(-95.4, 161.8), (-70, 161.8), (-95.4, 184)]), s * 58 - 3, s * 58 + 3, ALU, M=FD) for s in (-1, 1)])


def plots():
    """caoutchoucs : quatre cales sous les pieds du moteur, deux silentblocs sous le pied de l'alternateur"""
    p = somme([bo(s * 120 - 21, s * 120 + 9, 130.1, 135.9, a - 18, a + 18, "caoutchouc_noir", 1.2) for s in (-1, 1) for a in G.PIEDS["a"]])
    return p + somme([rv([(136, 13.5), (139, 12), (154, 12), (157, 13.5)], 12, "caoutchouc_noir", rp((s * 66, 0, -84.5), HAUT)) for s in (-1, 1)])


# ================================================================== 10. platine
TROU_ECH = (141.0, 331.0, 21.0); FIX_PLATINE = [(s * 152, a) for s in (-1, 1) for a in (92, 238, 404)]


def platine():
    """platine d'acier sous le moteur, percée pour la sortie d'échappement et pour la vidange"""
    (a0, a1), x, (h0, h1) = G.PLATINE["a"], G.PLATINE["x"], G.PLATINE["h"]; C_ = [(-x, a0 + 14), (-x + 14, a0), (x - 14, a0), (x, a0 + 14), (x, a1 - 14), (x - 14, a1), (-x + 14, a1), (-x, a1 - 14)]; tx, ta, r = TROU_ECH
    trous = [ch([(tx + r * math.cos(2 * PI * i / 16), ta + r * math.sin(2 * PI * i / 16)) for i in range(16)]), ch([(-70, 316), (70, 316), (70, 392), (-70, 392)])]
    return bl(ch(C_), h0, h1, .8, "gb_noir", .8, trous=trous, M=FH)


# ================================================================== 11. échappement
_s = np.array(SORTIE); _o = BOUT_POT + (0, G.MOTEUR["h_pieds"], G.MOTEUR["a"])
ECH = [tuple(_o + _s * 14), tuple(_o + _s * 34), (175, 338, 187), (175, 262, 187), (150, 165, 318), (TROU_ECH[0], 122, 330.5), (TROU_ECH[0], 104, 331)]; R_ECH = 13.5


def echappement():
    """tube d'inox court : de la sortie du pot vers le bas, passe derrière le solénoïde et sous lui, puis traverse la platine ; embout biseauté"""
    p = balaye(coude(np.array(ECH) * m, [q * m for q in (24, 30, 44, 40, 10)], 26), R_ECH * m, 12, "inox_bleui", bouts=False)
    x, a, _ = TROU_ECH; n = 14; R = []
    for r, h, b in ((16.0, 118, 0), (16.0, 92, 1), (14.4, 92, 1), (14.4, 114, 0)): R.append([(x + r * math.cos(-2 * PI * i / n), h + b * .55 * r * math.cos(-2 * PI * i / n), a + r * math.sin(-2 * PI * i / n)) for i in range(n)])
    return p + peau([[q for q in c[::-1]] for c in R], "inox_poli", bouts=(False, False)) + rv([(116.6, 16), (119, 14.8), (119, 13)], n, "inox_poli", rp((x, 0, a), HAUT))


def collier_echappement():
    """collier de serrage du tube sur la sortie du pot, bride du tube sur le carter"""
    M = rp(_o + _s * 19, SORTIE, (0, 0, 1)); p = rv([(-6, 16.2), (-6, 17.8), (6, 17.8), (6, 16.2)], 14, "gb_zingue", M) + bo(16, 27, -5, 5, -6, 6, "gb_zingue", 0, M) + v_hex(5).T(M @ tra(22 * m, 5 * m, 0) @ rot("X", -90))
    return p + rv([(-5, 13.6), (-5, 15.2), (5, 15.2), (5, 13.6)], 12, "gb_zingue", rp((175, 285, 187), BAS, (-1, 0, 0))) + bo(128, 161.4, 282, 288, 184, 190, "gb_zingue")


def ecran():
    """écran thermique d'inox en demi-coque : il protège le solénoïde du démarreur et le vérin du capot, posé sur le tube par deux brides"""
    a, b = np.array(ECH[3], float), np.array(ECH[4], float); t = (b - a) / np.linalg.norm(b - a); M = rp(a, t, HAUT); L = np.linalg.norm(b - a); A = np.radians(np.linspace(-78, 78, 8)); C_ = [(21.5 * math.cos(q), 21.5 * math.sin(q)) for q in A] + [(20.3 * math.cos(q), 20.3 * math.sin(q)) for q in A[::-1]]
    p = ex(C_, 34, L - 30, "isolant_alu", M=M)
    return p + somme([rv([(z, 13.5), (z, 20.5), (z + 9, 20.5), (z + 9, 13.5)], 8, "gb_zingue", M, ang0=-80, tour=160) for z in (46, L - 52)])


# ================================================================== 12. organes électriques
PLAN_EQ = 349.0                                                                   # dessus de l'équerre d'équipement


def equerre():
    """équerre zinguée vissée sur la boîte grise : elle porte le contacteur de batterie et la barre de masse, et derrière elle le redresseur (plan : tôle à h 350 et organe pendu entre a -207 et -165)"""
    C_ = [(-104, 346), (-104, 349), (-205.4, 349), (-207, 347.4), (-207, 288), (-204, 288), (-204, 346)]; return ex(cd(C_), -96, 62, "gb_zingue", M=FD) + pose(v_creuse(5, n=6), [((x, 349, a), HAUT) for x in (-54, 88) for a in (-112, -158)])


RED = dict(x=(-20.0, 74.0), h=(298.0, 332.0), a=(-237.0, -207.3)); X_RED = [-10 + 18.5 * i for i in range(5)]      # pont redresseur ; bornes : trois alternatives, plus, moins


def redresseur():
    """pont redresseur noir et ses cinq bornes, serré sur un radiateur à ailettes"""
    p = bo(*RED["x"], *RED["h"], *RED["a"], PLAST, 1.6) + pose(v_hex(5.4, "cuivre", 1.0), [((x, 315, RED["a"][0]), ARRIERE) for x in X_RED]); n = 8; C_ = [(-203.8, 289), (-198.5, 289)]
    for i in range(n): h = 290 + 7.2 * i; C_ += [(-198.5, h), (-170, h + .3), (-170, h + 1.9), (-198.5, h + 2.2)]
    return p + ex(cd(C_[:1] + C_[2:] + [(-198.5, 345), (-203.8, 345)]), -92, 58, "anodise_noir", M=FD)


CONT = (12.0, -136.0); BAR = (72.0, -182.0)                                       # contacteur (x, a) ; milieu de la barre de masse


def contacteur():
    """contacteur de batterie : bobine zinguée, tête isolante, deux gros goujons de cuivre et deux bornes de commande"""
    x, a = CONT; M = rp((x, PLAN_EQ, a), HAUT, (1, 0, 0)); p = rv([(0, 23), (2.4, 23), (2.4, 18.6), (37, 18.6)], 16, "gb_zingue", M, seuil=40) + rv([(36, 18.6), (36, 21), (48, 21), (50, 18.5), (50, 0)], 16, PLAST, M, seuil=50) + bo(-2, 2, -16, 16, 49.5, 58, PLAST, 0, M)
    return p + somme([rv([(49, 4), (69, 4), (69, 0)], 7, "cuivre", M @ tra(s * 11.5 * m, 0, 0)) for s in (-1, 1)]) + somme([bo(s * 7 - 2.5, s * 7 + 2.5, -25, -18, 24, 30, "cuivre", 0, M) for s in (-1, 1)])


def barre_masse():
    """barre de masse en cuivre sur deux isolateurs"""
    x, a = BAR; return bo(x - 27, x + 23, 364, 368, a - 8, a + 8, "cuivre") + somme([rv([(349, 6.4), (364, 6.4)], 6, "gb_rouge", rp((x + s, 0, a), HAUT)) for s in (-14, 14)]) + pose(v_hex(5), [((x + s, 368, a), HAUT) for s in (-14, 14)])


REG = dict(x=(-99.0, -53.0), h=(368.0, 403.0), a=(-96.0, -26.0))


def regulateur():
    """régulateur de tension RS525 dans son boîtier, posé sur l'alternateur par deux équerres"""
    (x0, x1), (h0, h1), (a0, a1) = REG["x"], REG["h"], REG["a"]; p = bo(x0 + 1.4, x1, h0, h1, a0, a1, "gb_sombre", 1.4) + bo(x0 - .6, x0 + 1.6, h0 - .8, h1 + .8, a0 - .8, a1 + .8, "gb_sombre", .8)
    return p + pose(v_creuse(3.4, n=6), [((x0 - .5, h, a), DROITE) for h in (h0 + 3.6, h1 - 3.6) for a in (a0 + 3.6, a1 - 3.6)]) + somme([bo(-92, -56, 360, 368.4, a - 7, a + 7, "gb_zingue") for a in (-84, -38)]) + etoupe((-74, 386, a1), AVANT, 3.6, 8)


# ================================================================== 13. faisceaux
CUIV, NEUTRE = "cuivre", "visserie"


def cosse(o, n, d, r, manchon):
    """cosse étamée sertie, manchon de couleur et écrou ; o : pied sur la borne (mm), n : axe du goujon, d : direction du câble. Rend la pièce et le départ du câble."""
    o, n, d = np.array(o, float), np.array(n, float), np.array(d, float); M = rp(o, n, d); R_ = r + 1.2
    p = ex(enveloppe([(0, 0, 8.0), (15, 0, 7.0)], 7), 0, 2.4, NEUTRE, M=M) + v_hex(6.6).T(M @ tra(0, 0, 2.4 * m))
    q, t = o + d * 13 + n * r * .7, d; p = p + rv([(0, r * .8), (2, R_), (14, R_)], 8, NEUTRE, rp(q, t)) + rv([(12, R_ + .5), (30, R_ + .5), (30.5, r - .2)], 8, manchon, rp(q, t))
    return p, q + t * 26


def serre(P, d, r, fin="nylon_noir"):
    """collier de câblage : anneau mince et sa tête"""
    a, t = B.au_long(souple(np.array(P, float) * m, .1), d * m); M = repere(a, t, (0, 1, .01)); return rv([(-2.2, r - .2), (0, r + 1.3), (2.2, r - .2)], 8, PLAST, M) + bo(r + .4, r + 4.4, -2.6, 2.6, -2.4, 2.4, PLAST, 0, M)


def cable(P, r, fin, n=8, ang=24.0): return fil(P, r, n, fin, ang, 4.0)


def gaine(P, r, creux, pas_, n=10):
    """gaine annelée : anneaux de pas_ mm, rayon r au sommet"""
    Q = souple(np.array(P, float) * m, .02); L = float(B.longueur(Q)[-1]); k = 2 * max(2, round(L / m / pas_)); S = np.array([B.au_long(Q, L * i / k)[0] for i in range(k)] + [Q[-1]]); return balaye(S, np.where(np.arange(k + 1) % 2 == 0, r - creux, r) * m, n, "tuyau_annele", bouts=False)


def _dp(p, d, l): return tuple(np.array(p, float) + np.array(d, float) * l)


def faisceaux():
    """rend {nom: Piece} ; chaque câble a deux bouts raccordés"""
    F = {}; h_c = PLAN_EQ + 60.0; cx, ca = CONT; bx, ba = BAR
    # câble rouge : batterie -> contacteur
    p, s = cosse((cx - 11.5, h_c, ca), HAUT, ARRIERE, 8.0, "silicone_rouge"); Q = [(-60, 392, -379), (-60, 391.5, -352), (-52, 382, -308), (-26, 386, -250), (-4, 404, -205), tuple(s)]; F["CABLE_PLUS"] = p + cable(Q, 8.0, "gb_rouge")
    # câble rouge : contacteur -> solénoïde du démarreur, le long du flanc gauche de l'alternateur
    p, s = cosse((cx + 11.5, h_c, ca), HAUT, GAUCHE, 8.0, "silicone_rouge"); b = (SOL[0], G.MOTEUR["h_pieds"] + BORNE_B, G.MOTEUR["a"] - 15.6); p2, s2 = cosse_coudee(b, 8.0, "silicone_rouge")
    Q = [tuple(s), (66, 411, -134), (96, 398, -112), (117, 366, -62), (121, 326, 6), (122, 294, 76), (128, 283, 130), tuple(s2)]; F["CABLE_DEMARREUR"] = p + p2 + cable(Q, 8.0, "gb_rouge"); QR = Q
    # câble noir : batterie -> barre de masse -> bloc moteur
    p, s = cosse((bx - 21, 368, ba), HAUT, ARRIERE, 8.0, "gaine_noire"); Q = [(60, 392, -379), (60, 391, -352), (58, 378, -308), (53, 370, -262), tuple(s)]; F["CABLE_MOINS"] = p + cable(Q, 8.0, "gb_gaine")
    p, s = cosse((bx + 16, 368, ba), HAUT, GAUCHE, 8.0, "gaine_noire"); b = (113.0, G.MOTEUR["h_pieds"] + 134, G.MOTEUR["a"] - 93 - 5.0); p2, s2 = cosse_coudee(b, 8.0, "gaine_noire", BAS)
    Q = [tuple(s), (121, 366, -166), (124, 338, -118), (118, 306, -50), (112, 275, 10), (112, 256, 62), tuple(s2)]; F["CABLE_MASSE"] = p + p2 + cable(Q, 8.0, "gb_gaine"); QN = Q
    F["COLLIERS_CABLES"] = serre(QR, 150, 8.0) + serre(QR, 262, 8.0) + serre(QN, 120, 8.0) + serre(QN, 210, 8.0)
    # gaines annelées vers le pupitre (presse-étoupes du module pupitre)
    F["GAINE_ALTERNATIF"] = gaine([(-112, 373, -134), (-122, 374.5, -133), (-139, 385, -130), (-148.5, 402, -124), (-150, 415, -120.5), (-150, 424, -120)], 10.4, 1.7, 5.6)
    F["GAINE_COMMANDE"] = etoupe((6, 380.5, -56), HAUT, 10.4, 12) + gaine([(6, 395, -56), (4.6, 402, -57), (1.2, 412, -59.4), (0, 424, -60)], 10.4, 1.7, 5.6)
    # redresseur : arrivée alternative depuis la boîte grise, départs vers le contacteur et la masse
    a0 = RED["a"][0] - 5; F["CABLES_REDRESSEUR"] = etoupe((-62, 300, BOITE["a"][0] - 2.4), ARRIERE, 5.4, 8) + cable([(-62, 300, -180), (-62, 300, -204), (-50, 302, -238), (-30, 306, -256), (-14, 313, -250), (X_RED[0], 315, a0)], 5.4, "gb_gaine", 7) \
        + cable([(X_RED[3], 315, a0), (44, 317, -254), (36, 342, -262), (24, 384, -236), (10, 402, -196), (cx - 11.5, h_c - 2, ca - 14)], 5.0, "gb_rouge", 7) + cable([(X_RED[4], 315, a0), (66, 318, -254), (78, 340, -258), (90, 362, -226), (90, 366.5, ba - 6)], 5.0, "gb_gaine", 7)
    # sécurité de température : thermocontact de la culasse -> boîte grise ; arrêt du moteur : boîte à bornes -> électro-aimant ; régulateur -> boîte à bornes
    t = (-30.0, 136 + 392, 212 - 56.0); F["CABLE_THERMOSTAT"] = rv([(-4, 7), (4, 7), (4, 4.6), (12, 4.6), (12, 0)], 6, CUIV, rp(t, ARRIERE), seuil=20) + rv([(10, 5.2), (24, 4.6), (27, 3)], 8, PLAST, rp(t, ARRIERE)) + cable([_dp(t, ARRIERE, 22), _dp(t, ARRIERE, 40), (-34, 486, 100), (-40, 432, 74), (-46, 401, 30), (-20, 396, -4), (30, 394, -30), (58, 390, -76), (60, 380, -112), (60, 362, -120)], 3.6, "cable_blanc", 6)
    s = (STOP[0], STOP[1] + 136, 212 - 58.0); F["CABLE_ARRET"] = etoupe((14, 368, -20), AVANT, 3.6, 8) + cable([(14, 368, -4), (12, 367, 14), (-20, 374, 38), (-72, 362, 60), (-112, 318, 84), (-142, 262, 112), (-160, 232, 132), s], 3.6, "gb_gaine", 6)
    F["CABLE_REGULATEUR"] = cable([(-74, 386, -10), (-74, 385, 2), (-60, 380, 9), (-42, 374, 2), (-38, 370, -14), (-32, 368, -30)], 3.6, "gb_gaine", 6)
    return F


def cosse_coudee(b, r, manchon, d=DROITE):
    """cosse coudée à 90 degrés sur un goujon tourné vers l'arrière : la douille part vers l'arrière, décalée de d"""
    b, d = np.array(b, float), np.array(d, float); M = rp(b, ARRIERE, d); R_ = r + 1.2; p = ex(enveloppe([(0, 0, 8.0), (r + 5, 0, 8.0)], 7), 0, 2.4, NEUTRE, M=M) + v_hex(6.6).T(M @ tra(0, 0, 2.4 * m)); q = b + d * (r + 8)
    return p + rv([(0, R_), (14, R_)], 8, NEUTRE, rp(q, ARRIERE)) + rv([(12, R_ + .5), (30, R_ + .5), (30.5, r - .2)], 8, manchon, rp(q, ARRIERE)), q + np.array(ARRIERE) * 26


