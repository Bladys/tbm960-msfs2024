

# ================================================================== petits assemblages de faces
def tourne2(P, a):
    c, s = math.cos(a * RAD), math.sin(a * RAD); return [(x * c - y * s, x * s + y * c) for x, y in P]


def bande_ouverte(A, B, fin, dec=0.0, ferme=False):
    """Bande entre deux lignes de points 3D de meme longueur ; les faces nulles sont sautees."""
    A, B = np.asarray(A, float), np.asarray(B, float); n = len(A); u = np.r_[0, np.cumsum(np.linalg.norm(np.roll(A, -1, 0) - A, axis=1))]; h = float(np.linalg.norm(A - B, axis=1).max()); F, UV = [], []
    for i in range(n if ferme else n - 1):
        j = (i + 1) % n; q = [(i, u[i], 0.0), (j, u[i + 1], 0.0), (n + j, u[i + 1], h), (n + i, u[i], h)]; P = [(A[k] if k < n else B[k - n]) for k, _, _ in q]; g = [k for k in range(4) if np.linalg.norm(P[k] - P[k - 1]) > 1e-6]
        if len(g) > 2: F.append(tuple(q[k][0] for k in g)); UV.append([(dec + q[k][1], q[k][2]) for k in g])
    return propre(Piece().ajoute(np.vstack([A, B]), F, UV, fin))


def polygone(P, fin, dec=0.0):
    """Face plane quelconque, donnee par son contour 3D."""
    P = np.asarray(P, float); o = P.mean(0); n = np.zeros(3)
    for a, b in zip(P, np.roll(P, -1, 0)): n += np.cross(a - o, b - o)
    n = norme(n); x = norme(P[1] - P[0]); y = np.cross(n, x); q = [((v - o) @ x, (v - o) @ y) for v in P]; return Piece().ajoute(P, [tuple(range(len(P)))], [[(a + dec, b) for a, b in q]], fin)


def decale(C, w):
    """Contour ferme (sens direct) agrandi de w, une largeur par sommet."""
    P = np.asarray(C, float); e = np.roll(P, -1, 0) - P; e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]; n = np.stack([e[:, 1], -e[:, 0]], 1); m = n + np.roll(n, 1, 0); m /= np.maximum((m * n).sum(1), .45)[:, None]
    return [tuple(q) for q in P + m * np.broadcast_to(np.asarray(w, float), len(P))[:, None]]


def z3(P, z): z = np.broadcast_to(z, len(P)); return [(x, y, float(h)) for (x, y), h in zip(P, z)]
def sym(P): return [(x, -y) for x, y in P[::-1]] + [(x, y) for x, y in P if y > 1e-9]                      # demi-contour donne depuis l'axe de la fenetre -> contour entier, dans le sens direct


# ================================================================== 1. pneu
_c = np.array(courbe([(w, r) for r, w in G.PNEU[::-1]], 14, ferme=False))                                   # G.PNEU lisse : (demi-largeur, rayon) du milieu de la bande au talon
_k = int(np.argmin(np.abs(_c[:, 1] - 8.1))); r_bande = lambda w: float(np.interp(w, _c[:_k, 0], _c[:_k, 1])); w_flanc = lambda r: float(np.interp(r, _c[_k - 14:, 1][::-1], _c[_k - 14:, 0][::-1]))
RAINURES, CREUX = ((.53, .135), (1.63, .125)), .27        # quatre rainures : milieu, demi-largeur ; profondeur [P] bande deroulee de la photo b
NB, NF, NT = 60, 40, 24                                   # segments : bande de roulement, flancs, talons et cavite


def profil_pneu():
    """Demi-section du pneu gonfle, rond : [(demi-largeur, rayon, segments)] du milieu de la bande a la pointe du talon, puis la cavite [E]"""
    P = []
    for m, e in RAINURES: P += [(m - e, r_bande(m - e), NB), (m - e + .035, r_bande(m) - CREUX, NB), (m + e - .035, r_bande(m) - CREUX, NB), (m + e, r_bande(m + e), NB)] + ([(1.08, r_bande(1.08), NB)] if m < 1 else [])
    P += [(w, r_bande(w), NB) for w in (2.05, 2.32)] + [(w_flanc(r), r, n) for r, n in ((8.10, NB), (7.82, NF), (7.60, NF))] + [(w_flanc(7.5) + .032, 7.50, NF)] + [(w_flanc(r), r, NF) for r in (7.40, 6.9, 6.3, 5.85, 5.4, 5.05)]      # cordon du flanc a 7,5 [P]
    return P, [(2.095, 4.72, NF), (2.11, 4.42, NT), (2.08, 4.15, NT), (1.96, 4.05, NT), (1.25, 4.045, NT)], [(1.80, 4.95, NT), (2.36, 6.6, NT), (1.90, 8.02, NT)]


def pneu():
    e, t, c = profil_pneu(); D = [(q, 0) for q in e + t] + [(q, 1) for q in c]; D += [((-w, r, n), z) for (w, r, n), z in D[::-1]]; k = len(D); P = [(w, r) for (w, r, _), _ in D]; N = [n for (_, _, n), _ in D]; fins = []
    for i in range(k):
        (x0, r0), (x1, r1) = P[i], P[(i + 1) % k]; xm, rm = abs(x0 + x1) / 2, (r0 + r1) / 2; creux = any(abs(xm - m) < b + .001 for m, b in RAINURES)
        fins.append("interieur_noir" if D[i][1] or D[(i + 1) % k][1] else "pneu_use" if rm > 8.38 and (not creux or i == k - 1) else "pneu")
    return tournee(P, N, fins, ferme=True, repet=2, uniques=("pneu", "pneu_use")).T(tra(0, 0, ZR))


FLANC = _surface([(w_flanc(r), r) for r in (4.9, 5.4, 5.85, 6.3, 6.6, 6.9, 7.4)])


def lettres_pneu(c):
    """GOODYEAR en lettres penchees, places et hauteurs relevees sur le flanc deroule de la photo b [P] ; petit texte : place [P], teneur [O] ; cote exterieur identique [E]"""
    R = Relief(FLANC, "pneu"); H, rc, pente = .60, 6.80, .27
    for ch, d in zip("GOODYEAR", (13.0, 23.0, 32.0, 41.0, 50.5, 59.5, 69.0, 78.0)):
        ext, trous = GRASSES[ch]; w = max(x for x, _ in ext); m = lambda P: [((x - w / 2 + pente * (y - .5)) * H * .92, (y - .5) * H) for x, y in P]; R.plate(m(ext), [m(t) for t in trous], d, rc, .028)
    R.traits("18 X 5.5", .21, 6.86, -48.5, -33.0, .022, .020); R.traits("10 PR", .19, 6.42, -58.0, -48.0, .021, .019); R.traits("TUBELESS", .19, 6.42, -43.5, -27.5, .021, .019)
    return R.p.T(tra(0, 0, ZR) @ FACE[c])


# ================================================================== 2. demi-jante cote fuselage (161/162 : celle qui porte la valve)
F = "jante_argent"; LV = "alu_poli_ext"                   # peinture argent ; levre polie [P]
ZS, ZPO, ZL, ZF, RH = -.25, -.83, -.80, -1.16, 1.72       # face des bras cote joint, fond du moyeu, fond des petites poches, face du voile cote fuselage, pied du moyeu [O]
COTE = [(2.60, 1.005), (2.27, 1.10), (2.08, 1.03), (1.95, .985)]; PIED = [(1.80, .86), (1.68, .75)]; BOUT, POINTE = (1.86, 1.005), 2.096      # bord d'un bras, repere de la fenetre (axe x au milieu) [O] contour superpose des trois secteurs
GRANDE, GRANDE_F = [(3.41, 0), (3.375, .45), (3.30, .77), (3.15, .925), (2.90, .945)], [(3.505, 0), (3.465, .47), (3.385, .80), (3.21, .965), (2.92, .985)]      # fenetre a 45, 165, 285 deg : cote joint, cote fuselage
PETITE, PETITE_F = [(3.005, 0), (2.985, .30), (2.955, .53), (3.035, .66), (3.005, .87), (2.87, .985)], [(2.42, 0), (2.39, .45), (2.30, .83), (2.19, .975)]      # a 105, 225, 345 deg : poche, puis trou plus court [O] [P]
moyeu_pt = lambda a, r=RH: polaire(r, a)


def jante_int():
    N = 60; n0 = 28; p = tournee([(ZS, 3.594), (-JEU / 2, 3.76), (-JEU / 2, 3.862), (-1.08, 3.83), (-1.26, 3.925), (-1.60, 4.0), (-2.29, 4.025), (-2.39, 4.13), (-2.39, 4.45), (-2.465, 4.70), (-2.61, 4.845), (-2.78, 4.88), (-2.885, 4.88), (-2.93, 4.84), (-2.93, 4.74), (-2.875, 4.63), (-2.72, 4.32), (-2.54, 4.02), (-2.45, 3.89), (-2.21, 3.83), (-2.17, 3.77), (-1.36, 3.585), (ZF, 3.45)],
                                  [n0] * 8 + [N] * 15, [F] * 10 + [LV] * 5 + [F] * 7, seuil=40)
    p = p + tournee([(ZF, RH), (-1.28, 1.60), (-2.36, 1.50), (-2.41, 1.455), (-2.41, 1.345), (-2.08, 1.283), (-2.08, 1.197), (-1.95, 1.197), (-1.95, 1.072), (-1.16, 1.072), (-1.16, 1.38), (ZPO, 1.396)], [48] * 4 + [24] * 8, [F] * 4 + ["alu_brut"] * 7, seuil=40, dec0=20000)
    etoile, largeur, haut, fond = [], [], [], []
    for k in range(6):
        c = 45 + 60 * k; T = lambda P: tourne2(P, c); grand = k % 2 == 0; dec = 30000 + 200 * k; haut_, bas_ = (GRANDE, GRANDE_F) if grand else (PETITE, PETITE_F + COTE[-2:-1])
        demi = (bas_ + COTE if grand else bas_ + COTE[-1:]) + PIED; w = [.045] * (len(demi) - 2) + [.035, .018]; w = w[:0:-1] + w; C = T(sym(demi)); m0, m1, m2 = (moyeu_pt(c + a) for a in (-22.5, 22.5, 30))
        etoile += [m0] + C + [m1, m2]; largeur += [0] + w + [0, 0]; ha = T(sym(haut_ + COTE)); haut += ha + [T([BOUT])[0], polaire(POINTE, c + 30), tourne2([(BOUT[0], -BOUT[1])], c + 60)[0]]
        fond += [moyeu_pt(c + a) for a in np.arange(-22.5, 22.6, 7.5)] + T([PIED[1], PIED[0], COTE[-1], BOUT]) + [polaire(POINTE, c + 30)] + tourne2([(BOUT[0], -BOUT[1]), (COTE[-1][0], -COTE[-1][1]), (PIED[0][0], -PIED[0][1]), (PIED[1][0], -PIED[1][1])], c + 60)
        zb = [ZF + v for v in w]; n = len(ha); b = z3(C, zb); h = z3(ha, ZS); q = len(b)                    # parois
        if grand:
            p = p + bande_ouverte(h[1:n - 1], b[3:q - 3], F, dec)
            for h0, h1, b0, b1 in ((h[1], h[0], b[3], b[2]), (h[-2], h[-1], b[-4], b[-3])): p = p + polygone([h0, h1, (*h1[:2], ZPO), b1, b0], F, dec + 60)
        else:
            i0, i1 = 1, n - 1; o = h[i0:i1]; L_ = z3([x[:2] for x in o], ZL); d = b[3:q - 3]; p = p + bande_ouverte(o, L_, F, dec) + bande_ouverte(z3([x[:2] for x in d], ZL), d, F, dec + 30) + plan([[x[:2] for x in L_] + [x[:2] for x in d[::-1]][1:-1]], ZL, F, dec + 90)
            for h0, h1, b0, b1 in ((h[1], h[0], b[3], b[2]), (h[-2], h[-1], b[-4], b[-3])): p = p + polygone([h0, h1, (*h1[:2], ZPO), b1, b0, (*b0[:2], ZL)], F, dec + 60)
        for a in ([m0, *C[:3]], [*C[-3:], m1]):                                                             # pied du bras, sous le fond du moyeu
            zz = [ZF, zb[0], zb[1], zb[2]] if a[0] is m0 else [zb[-3], zb[-2], zb[-1], ZF]; p = p + bande_ouverte(z3(a, ZPO), z3(a, zz), F, dec + 70)
        A = [moyeu_pt(c + a) for a in np.arange(-22.5, 22.6, 7.5)]; p = p + bande_ouverte(z3(A, ZPO), z3(A, ZF), F, dec + 80)
        e = [T(COTE[-1:])[0], T([BOUT])[0], polaire(POINTE, c + 30), *tourne2([(BOUT[0], -BOUT[1]), (COTE[-1][0], -COTE[-1][1])], c + 60)]; p = p + bande_ouverte(z3(e, ZS), z3(e, ZPO), F, dec + 85)
    ch = decale(etoile, largeur); p = p + bande_ouverte(z3(ch, ZF), z3(etoile, [ZF + v for v in largeur]), F, 32000, True)
    bos = [boucle(.41, 14, *polaire(RT, t)) for t in T_TIRANTS]; trou = [boucle(.195, 10, *polaire(RT, t)) for t in T_TIRANTS]
    p = p + plan([boucle(3.45, N), ch] + bos, ZF, F, 34000) + plan([boucle(3.594, n0), haut] + trou, ZS, F, 35000) + plan([fond, boucle(1.396, 24)], ZPO, F, 36000)
    for i, t in enumerate(T_TIRANTS):
        c = polaire(RT, t); s = boucle(.375, 14, *c); p = p + paroi(bos[i], ZF, s, -1.36, F, 37000 + 20 * i) + plan([s, trou[i]], -1.36, F, 38000 + 5 * i) + paroi(trou[i], -1.36, trou[i], ZS, "alu_brut", 39000 + 20 * i)
    return lisse(p, 40)


# ================================================================== 3. demi-jante cote frein, sa couronne a dix-huit tenons
ZW, ZB, R_E, R_I = .671, ZS + JEU, 4.84, 4.65             # face du voile, dos du voile (emboite dans l'autre moitie), rayons de la couronne [O]
FENETRE = [(3.505, 0), (3.47, .50), (3.40, .90), (3.28, 1.12), (3.10, 1.155), (2.90, 1.055), (2.60, .98), (2.28, 1.01), (2.15, .96), (2.14, .80), (2.08, .45), (2.06, 0)]      # six fenetres pareilles [O]
TENONS = [(-20, 2.46), (-15.5, 2.47), (-12.9, 2.56), (-11.5, 2.72), (-10.74, 2.90), (-4.71, 2.90), (-4.71, 2.35), (4.71, 2.35), (4.71, 2.90), (10.74, 2.90), (11.5, 2.72), (12.9, 2.56), (15.5, 2.47), (20, 2.46)]      # bord de la couronne autour d'une encoche : (degres, z) [O]


def jante_ext():
    N, n0, nb = 72, 28, 48; dph = T_CLES[0] % 5; M = rot("Z", dph)
    p = tournee([(ZB, 3.582), (JEU / 2, 3.748), (JEU / 2, 3.874), (.61, 3.89), (.75, 3.95), (1.05, 4.0), (1.76, 4.025), (1.86, 4.13), (1.86, 4.45), (1.93, 4.70), (2.04, R_E)], [n0] * 8 + [48, N, N], F, seuil=40).T(M)
    p = p + tournee([(2.30, R_I), (2.10, 4.53), (2.065, 4.39), (2.065, 4.18), (1.97, 4.06), (1.66, 3.80), (.84, 3.735), (.70, 3.64), (ZW, 3.54)], [N] + [nb] * 8, F, seuil=40, dec0=10000).T(M)
    p = p + tournee([(ZW, 1.98), (.73, 1.78), (.92, 1.60), (1.80, 1.515), (1.868, 1.45), (1.868, 1.334), (1.40, 1.30), (1.40, 1.194), (.85, 1.194), (.85, 1.073), (ZB, 1.073)], [nb] * 5 + [24] * 6, [F] * 5 + ["alu_brut"] * 5, seuil=40, dec0=20000)
    for k, t0 in enumerate(T_CLES):                                                                         # couronne : deux parois et une tranche par secteur de 40 degres
        for r, z0, dec in ((R_E, 2.04, 30000), (R_I, 2.30, 31000)):
            B = [(a, z0) for a in range(-20, 21, 5)] + TENONS[::-1]; plat = [(a * RAD * r, z) for a, z in B]; tri = tessellate_polygon([[Vector((x, y, 0)) for x, y in plat]])
            p = p + Piece().ajoute([(*polaire(r, t0 + a), z) for a, z in B], [tuple(t) for t in tri if len(set(t)) == 3], [[(dec + 40 * k + plat[i][0], plat[i][1]) for i in t] for t in tri if len(set(t)) == 3], F)
        p = p + bande_ouverte([(*polaire(R_E, t0 + a), z) for a, z in TENONS], [(*polaire(R_I, t0 + a), z) for a, z in TENONS], F, 32000 + 40 * k)
    W = [tourne2(FENETRE + [(x, -y) for x, y in FENETRE[-2:0:-1]], 45 + 60 * k) for k in range(6)]; C = [decale(w, .045) for w in W]; L = [boucle(.437, 14, *polaire(RT, t)) for t in T_TIRANTS]; T = [boucle(.195, 10, *polaire(RT, t)) for t in T_TIRANTS]
    p = p + plan([boucle(3.54, nb, t0=dph), boucle(1.98, nb)] + C + L, ZW, F, 40000) + plan([boucle(3.582, n0, t0=dph), boucle(1.073, 24)] + W + T, ZB, F, 41000)
    for k in range(6): p = p + bande_ouverte(z3(C[k], ZW), z3(W[k], ZW - .045), F, 42000 + 40 * k, True) + bande_ouverte(z3(W[k], ZW - .045), z3(W[k], ZB), F, 43000 + 40 * k, True) + paroi(L[k], ZW, L[k], .59, F, 44000 + 20 * k) + plan([L[k], T[k]], .59, "alu_brut", 45000 + 5 * k) + paroi(T[k], .59, T[k], ZB, "alu_brut", 46000 + 20 * k)
    return lisse(p, 40)


# ================================================================== 4. tirants, cles, vis et fil a freiner
def etoile12(z0, z1, re, ri, fin, trou=None):
    """couronne a douze pointes"""
    C = [polaire(re if i % 2 == 0 else ri, 15 * i) for i in range(24)]; return paroi(C, z0, C, z1, fin) + plan([C] + ([trou] if trou else []), z1, fin, 5) + plan([C], z0, fin, 8)


def tirants():
    """Six tirants de 3/8 in : tete a douze pointes dans son lamage cote frein, ecrou dore cote fuselage, bout du filet a 1,1 in derriere la levre [O] [P]"""
    v, w = "visserie", "cadmium_jaune"; q = revolution([(.57, 0), (.57, .33), (.63, .33), (.70, .30), (.70, 0)], 12, v, seuil=30) + etoile12(.69, .955, .262, .222, v)
    q = q + revolution([(-1.34, 0), (-1.34, .325), (-1.415, .325), (-1.415, .30), (-1.50, .275), (-1.50, 0)], 12, w, seuil=30) + etoile12(-1.49, -1.775, .255, .216, w) + revolution([(-1.76, 0), (-1.76, .172), (-1.84, .172), (-1.865, .145), (-1.865, 0)], 10, w)
    q = q + tige(-1.45, .62, .183, 8, "acier_nu", .01); return somme([q.T(tra(*polaire(RT, t)) @ rot("Z", t + 8)) for t in T_TIRANTS])


EP_CLE, T_VIS = .125, 7.72                                # epaisseur d'une cle ; vis au milieu du tenon


def cles():
    """Dix-huit cles d'acier coiffant les tenons, de part et d'autre de chaque encoche [P] N101NX [O] ; la languette du disque (.51) y passe avec .012 de jeu"""
    e = .39; C = [(e - EP_CLE, 2.372), (e + .02, 2.372), (e + .02, 2.88), (.915, 2.88), (.915, 2.945), (.90, 2.965), (e - EP_CLE + .035, 2.965), (e - EP_CLE, 2.93)]; q = Piece()
    for s in (1, -1): q = q + extrusion([(s * y, z) for y, z in C], 4.615, 4.875, fin="inox").T(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    return somme([q.T(rot("Z", t)) for t in T_CLES])


def vis_cles():
    """Vis radiales des cles, tete six pans percee, tenues par un fil a freiner qui fait le tour [P] N101NX"""
    s = six_pans(.24, .115, fin="visserie", z0=.03) + revolution([(-.02, 0), (-.02, .165), (.032, .165), (.032, 0)], 8, "visserie"); q = Piece(); A = []
    for t in T_CLES:
        for a in (-T_VIS, T_VIS): q = q + s.T(repere((*polaire(R_E, t + a), 2.60), (*polaire(1, t + a), 0), (0, 0, 1)) @ rot("Z", 17 * a))
        for a, z, r in ((-T_VIS, 2.60, 4.985), (-T_VIS + 2.2, 2.47, 4.885), (0, 2.30, 4.862), (T_VIS - 2.2, 2.47, 4.885), (T_VIS, 2.60, 4.985), (T_VIS + 3, 2.50, 4.885), (20, 2.40, 4.862), (40 - T_VIS - 3, 2.50, 4.885)): A.append((*polaire(r, t + a), z))
    A = np.array(A + A[:1]); return q, balaye(A, .017, 3, "inox", bouts=False)


