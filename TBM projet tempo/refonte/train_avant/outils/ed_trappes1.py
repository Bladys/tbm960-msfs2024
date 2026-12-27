# -*- coding: utf-8 -*-
"""Trappe droite, longue de 1,221 m, modelisee d'un seul tenant (plus de pli, plus de fente, plus d'allongement apres l'export)."""
import sys, os, py_compile; D = __file__.replace("\\", "/").rsplit("/", 1)[0]; sys.path.insert(0, D)
from edite import S
f = S + "pieces_train_trappes.py"; s = open(f, encoding="utf8").read()


def un(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:140]); s = s.replace(a, b)


# --- constantes
i = s.index("A0, A9, PLI = K.A_AVANT"); j = s.index("_f = [tuple(A0 - (A0 - A9)")
s = s[:i] + '''A0, A9 = K.A_AVANT, K.A_ARRIERE                                               # A9 : bout arriere de la vraie trappe ; il sert encore a placer les charnieres
A_BOUT = K.A_PUITS_AR + .12                                                    # bout arriere de la trappe du jeu : droite, a fleur du ventre, longue de 1,221 m, a 3 mm de la cloison (demande du joueur ; la vraie s'arrete 5,6 in plus tot, son bout plie vers le bas)
''' + s[j:]
un('LEVRE, PEAU, JEU = .14, .085, .03                                             # levre mince des panneaux, dont peau noire ; demi-jeu entre les deux bords libres [P]',
   'LEVRE, PEAU, JEU = .14, .100, .012                                            # levre mince des panneaux, dont peau noire [P] ; demi-jeu entre les deux bords libres : une ligne fine et sombre porte fermee [P] officiel_TBM960_Sirocco_dessous')
un('TAN = math.tan(math.radians(K.PLI_PORTE))\nBLANC, NOIR, ROUGE, LAQUE, BRUNI = "soute_blanc", "ventre_noir", "silicone_orange", "noir_brillant", "acier_chaud"\n',
   'BLANC, NOIR, ROUGE, LAQUE, BRUNI, SOMBRE = "soute_blanc", "ventre_noir", "silicone_orange", "noir_brillant", "acier_chaud", "joint_fond"\n')
un('i([46.9, 51.0, 57.0, 63.0, -PLI, 82.45], [1.47, 1.45, 1.57, 1.70, 1.74, 1.10])', 'i([46.9, 51.0, 57.0, 63.0, 80.70, 82.45], [1.47, 1.45, 1.57, 1.70, 1.74, 1.10])')
un('derriere le pli, l\'arete revient a 1,1 du bord [V]', 'derriere 80,7, l\'arete revient a 1,1 du bord [V]')

# --- bout() et porte()
i = s.index("def bout(a):"); j = s.index("def panneau(c, nom):")
s = s[:i] + r'''def porte(c):
    """Panneau d'un seul tenant : peau exterieure lisse a fleur du ventre, levre mince a bords ronds, plateau a pans inclines, nez a alveoles, passages des charnieres."""
    m1, m2, q1, q2 = CH[1][0] + .025, CH[1][1] - .025, CH[2][0] + .025, CH[2][1] - .025; b = lambda x: A0 - x

    def passage(a1, a2, p=0.0):                                                                                  # encoche de la charniere ; deux crans, aussi hauts que les jours entre les noeuds, laissent passer les bouts de l'axe [V]
        return [(a1 + .24, .03, a1 + .19, 1, 0), (a1 + .12, .30, a1 + .19, 1, 0), (a1 + .03, .30, a1, 1, 0), (a1 - .055, .795 - p, a1, 1, 0), (a1 - .18, .975 - p, None, 1, 0), (a2 + .18, .975 - p, None, 1, 0), (a2 + .055, .795 - p, a2, 1, 0), (a2 - .03, .30, a2, 1, 0), (a2 - .12, .30, a2 - .19, 1, 0), (a2 - .24, .03, a2 - .19, 1, 1)]
    # files transversales : (abscisse, u du bord cote charniere, abscisse de ce bord, part de hauteur du plateau, file entiere ou limitee a la bande de charniere)
    L = [(b(.06), .21, None, 0, 1), (b(1.14), .21, None, 0, 1), (b(1.19), .21, None, .040, 1), (b(1.80), .21, None, .968, 1), (b(1.87), .21, None, 1, 1), (-47.60, .21, -47.65, 1, 0), (-47.70, .03, -47.65, 1, 0)]
    L += [(a, .03, None, 1, 1) for a in ((-52.4, -56.5, -60.2, -62.6) if c > 0 else (-51.0, -57.0))] + passage(m1, m2) + [(a, .03, None, 1, 1) for a in (-67.10, -67.32, -67.5, -71.0, -71.25, -71.5, -71.8, -76.6, -80.70)]
    g3 = passage(q1, q2, .04); L += g3[:5] + [(-82.66, .935, None, 1, 1)] + g3[5:] + [(A_BOUT + e, .03, A_BOUT + .10 if e == 0 else None, g, 1) for e, g in ((.80, 1), (.74, .9), (.48, .1), (.42, 0), (0, 0))]          # la rampe arriere est raide et courte [V]
    nl, NC = len(L), 15; der = nl - 1; PL = [i for i, q in enumerate(L) if q[4]]; sommets, G = [], {}                # G[(file, colonne)] : indice

    def som(cle, u, a, v): G[cle] = len(sommets); sommets.append((u, a, v))
    for i, (a, u0, a_, g, plein) in enumerate(L):
        f1, r_, h, hf, x1, x2 = profil_porte(c, a); uf = xch(a) - JEU; e2, p2 = xch(a) - x2, xch(a) - x1; H = h - LEVRE; Hf = hf - LEVRE; s1 = .05 / (r_ - f1); s2, s3 = .03 / (p2 - e2), .025 / (p2 - e2)          # du cote du bord libre, l'arete et le pied sont vifs [P]
        S_ = max(.55, u0 + .055); T_ = (u0 + S_) / 2
        u = [u0, T_, S_, f1 - .07, f1 + .05, r_ - .05, r_ + .07, 2.95, 3.65, e2 - .045, e2 + .03, p2 - .025, p2 + .035, uf - .13, uf]; hh = [0, 0, 0, 0, s1 * Hf, (1 - s1) * Hf, Hf, Hf, H, H, (1 - s2) * H, s3 * H, 0, 0, 0]
        for k in range(NC if plein else 3):
            uk, ak = u[k], a_ if k == 0 and a_ is not None else a
            if k == 14: ak += -.13 if i == 0 else .15 if i == der else 0                                  # coins du bord libre
            if k == 1 and i == der: uk = .13                                                               # petit pan coupe au coin arriere
            if i in (3, 4) and 5 <= k <= 10: ak += biais(uk)
            som((i, k), uk, ak, LEVRE + min(hh[k], g * (Hf if k < 8 else H)))
    bord = [G[(0, k)] for k in range(NC)] + [G[(i, 14)] for i in PL[1:]] + [G[(der, k)] for k in range(13, -1, -1)] + [G[(i, 0)] for i in range(nl - 2, 0, -1)]
    # gaufrage mou de la rampe avant : vagues couchees dans la largeur de la porte, au pas moyen de 0,375 (autocorrelation de la photo d'un 960, 3l95vt), festonnees et inegales, marge plate de 0,2 du cote du bord avant [P] ; hauteur des vagues estimee [E]
    ia = 2; tour = [G[(ia, k)] for k in range(4, 12)] + [G[(ia + 1, k)] for k in range(10, 4, -1)]; a2, a3 = L[ia][0], L[ia + 1][0]; v2, v3 = sommets[G[(ia, 7)]][2], sommets[G[(ia + 1, 7)]][2]; sl = math.hypot(a2 - a3, v3 - v2); pente = ((v3 - v2) / sl, (a2 - a3) / sl)
    C2 = np.array([(sl * (n > 7), sommets[j][0]) for n, j in enumerate(tour)]); tour, C2 = (tour, C2) if aire(C2) > 0 else (tour[::-1], C2[::-1]); E2 = np.roll(C2, -1, 0) - C2; E2 /= np.linalg.norm(E2, axis=1, keepdims=True)
    marge = lambda x, y: float(np.min(E2[:, 0] * (y - C2[:, 1]) - E2[:, 1] * (x - C2[:, 0]))); pas = .375; pts, nt = [], len(tour)

    def point(x, y, d):                                                                                   # sommet du relief, unique ; None trop pres du bord de la rampe
        e = marge(x, y); deja = [k for k, q in enumerate(pts) if math.dist(q[:2], (x, y)) < .01]
        if e <= .034: return None
        if not deja: deja = [len(pts)]; pts.append((x, y, d * min(1.0, (e - .02) / .16)))
        return nt + deja[0]
    for j in range(int((C2[:, 1].max() - C2[:, 1].min()) / pas) + 1):
        h1, h2, h3 = (math.sin(12.9 * j + 4.1 * k + 2.3 * (c > 0)) for k in (1, 2, 3))              # hasard fige : hauteur, decalage et festons propres a chaque vague
        for m in range(10):                                                                           # d'un bord a l'autre de la rampe ; six files par vague
            x = MARGE_G + (sl - .045 - MARGE_G) * m / 9; w = min(1.0, .15 + m / 2.2) * (1 + .20 * h1) * (.74 + .26 * math.cos(2 * math.pi * x / .29 + 2.2 * h3)); y = C2[:, 1].min() + .06 + (j + .10 * h2) * pas + .036 * math.sin(2 * math.pi * x / .235 + 1.7 * h1) + .03 * math.sin(2 * math.pi * x / .62 + 3 * h2)
            for n, q in enumerate((-1.0, -.55, .45, .90, .45, -.55)): point(x, y + n * pas / 6, VAGUE * w * q)
    base = len(sommets); sommets += [np.array([y, a2 - x * pente[1] + x / sl * biais(y), v2 + x * pente[0]]) - q * np.array([0, pente[0], pente[1]]) for x, y, q in pts]; no_ = tour + list(range(base, base + len(pts)))
    r_ = delaunay_2d_cdt([tuple(map(float, q)) for q in C2] + [(float(x), float(y)) for x, y, _ in pts], [], [list(range(nt))], 1, 1e-6); NID = [tuple(no_[r_[3][j][0]] for j in f)[::-1] for f in r_[2]]
    Q = np.array(sommets); ns = len(Q); plan = Q[:, :2]; F = list(NID)
    for i in range(nl - 1):                                                                              # bande de charniere, toutes les files
        for k in (0, 1): F.append((G[(i, k)], G[(i, k + 1)], G[(i + 1, k + 1)], G[(i + 1, k)]))
    for i, j in zip(PL[:-1], PL[1:]):                                                                     # corps du panneau, entre files entieres
        F += couture([G[(r, 2)] for r in range(i, j + 1)], [G[(i, 3)], G[(j, 3)]], plan)
        for k in range(3, NC - 1):
            q = (G[(i, k)], G[(i, k + 1)], G[(j, k + 1)], G[(j, k)])
            if i == ia and 4 <= k <= 10:                                                                    # la rampe avant est au nid d'abeilles ; il reste le triangle de chaque onglet
                if k in (4, 10): F.append((q[0], q[2], q[3]) if k == 4 else (q[1], q[2], q[3]))
                continue
            coin = 0 if 3 <= k < 6 else 1 if 9 <= k < 12 else None; avant = 1 <= i <= 3; arriere = der - 4 <= i < der - 1
            if coin is not None and (avant or arriere): F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if (coin == 0) == avant else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
            else: F.append(q)
    # contour rentre : les faces s'arretent la, le chant porte les arrondis
    B2 = [tuple(Q[j, :2]) for j in bord]; rentre_ = lambda d: np.array(rentre(B2, d)) if aire(B2) > 0 else np.array(rentre(B2[::-1], d))[::-1]; I1, I2, I3 = rentre_(.020), rentre_(.030), rentre_(.009); P = lambda u, a, v: pt(c, u, v, a)
    W, We = Q.copy(), Q.copy()
    for j, q, e in zip(bord, I1, I2): W[j, :2] = q; We[j, :2] = e
    ile = lambda a: int(np.searchsorted([52.45, 62.65, 71.85, 80.75] if c > 0 else [57.05, 61.75, 71.85, 80.75], -a)); piece = Piece()

    def deroule(u, a):
        """Place dans la texture d'un point de la face interieure : les rampes y gardent leur vraie longueur."""
        f1, r1, h, hf, x1, x2 = profil_porte(c, a); q = lambda l, dz: (math.hypot(l, dz) / l - 1); w1, w2, z = r1 - f1, x2 - x1, h - LEVRE; lim = lambda t, l: min(max(t, 0.0), l)
        return u + q(w2, z) * lim(u - (xch(a) - x2), w2) - q(w1, z) * lim(r1 - u, w1), q(.60, z) * lim(1.80 - (A0 - a), .60) - q(.38, z) * lim(A_BOUT + .80 - a, .38)

    def nappe(F, V, fin, dec, W, plat=False):
        T = {j: (W[j, 0], 0.0) if plat else deroule(W[j, 0], W[j, 1]) for f in F for j in f}; UV = [[(T[j][0] + 60 * ile(np.mean([W[t, 1] for t in f])), dec - W[j, 1] - T[j][1]) for j in f] for f in F]; u_ = sorted({j for f in F for j in f}); n_ = {j: i for i, j in enumerate(u_)}; return [V[j] for j in u_], [[n_[j] for j in f] for f in F], UV, fin
    V = [P(*W[j]) for j in range(ns)]; piece.ajoute(*nappe(F, V, ["nez_laque"] * len(NID) + [BLANC] * (len(F) - len(NID)), 0, W))
    # peau exterieure : memes bords, trois files suffisent au milieu
    Fe = []; cols = lambda i: list(range(3, NC)) if i in (0, der) else [3, 8, 14]; Ve = [P(We[j, 0], We[j, 1], 0.0) for j in range(ns)]
    for i in range(nl - 1): g0, g1 = ([G[(r, k)] for k in ((0, 1, 2) if r in (0, der) else (0, 2))] for r in (i, i + 1)); Fe += couture(g0, g1, plan) if len(g0) != len(g1) else [(g0[0], g0[1], g1[1], g1[0])]
    for i, j in zip(PL[:-1], PL[1:]):
        Fe += couture([G[(r, 2)] for r in range(i, j + 1)], [G[(i, 3)], G[(j, 3)]], plan); d0, d1 = [G[(i, k)] for k in cols(i)], [G[(j, k)] for k in cols(j)]
        Fe += couture(d0, d1, plan) if len(d0) != len(d1) else [(d0[n], d0[n + 1], d1[n + 1], d1[n]) for n in range(len(d0) - 1)]
    piece.ajoute(*nappe(Fe, Ve, NOIR, 200, We, True))
    # chant : bord exterieur arrondi en deux pans, peau noire, ame blanche, bord interieur casse ; du cote de la charniere tout est sombre, on le voit de dehors par la fente
    m = len(bord); an = [[Ve[j] for j in bord], [P(u, a, .009) for u, a in I3]] + [[P(*Q[j, :2], h) for j in bord] for h in (.030, PEAU, LEVRE - .020)] + [[V[j] for j in bord]]; dz = [0, .023, .046, .046 + PEAU - .030, .046 + LEVRE - .050, .046 + LEVRE - .022]
    charn = {G[(i, 0)] for i in range(nl)}; Fc, Uc, Mc = [], [], []; arc, dec = 0.0, 3000.0
    for i in range(m):
        j = (i + 1) % m; l = max(math.dist(an[2][i], an[2][j]), 1e-4)
        if arc > 9.5 or (l > 9 and arc > 0): arc = 0.0; dec += 40.0
        for r in range(5): Fc.append((r * m + i, r * m + j, (r + 1) * m + j, (r + 1) * m + i)); Uc.append([(dec + arc, dz[r]), (dec + arc + l, dz[r]), (dec + arc + l, dz[r + 1]), (dec + arc, dz[r + 1])]); Mc.append(NOIR if r < 3 else SOMBRE if {bord[i], bord[j]} <= charn else BLANC)
        arc += l
    piece.ajoute(np.vstack([np.array(q) for q in an]), Fc, Uc, Mc)
    q = lisse(piece.T(ouvre(c)), 40); q.nid = [K._pt(ouvre(c), V[j]) for j in range(base, base + len(pts))]; return q


''' + s[j:]
s = s.replace("e = lambda a: xch(-a); P = [[pt(c, e(a) - d + u, LEVRE + v, -a)", "e = lambda a: xch(-a); P = [[pt(c, e(a) - d + u, LEVRE + v, -a)")

# --- patin : le plateau n'est plus plie
un("f = lambda u, a, z: pt(c, u, profil_porte(c, a)[2] - TAN * (PLI - a) - .02 + z, a)", "f = lambda u, a, z: pt(c, u, profil_porte(c, a)[2] - .02 + z, a)")
un("plateau blanc dedans, bout arrière plié vers l'extérieur", "plateau blanc dedans, droit jusqu'à 3 mm de la cloison arrière")

# --- lattes et joint : jusqu'au bout arriere
un("LATTES = [(-47.47, CH[1][0] + .15), (CH[1][1] - .12, -73.60), (-73.70, CH[2][0] + .15)]                # la latte est coupee devant chaque charniere, et une fois au milieu de son troncon arriere [V]",
   "LATTES = [(-47.47, CH[1][0] + .15), (CH[1][1] - .12, -73.60), (-73.70, CH[2][0] + .15), (CH[2][1] - .12, A_BOUT + .30)]                # la latte est coupee devant chaque charniere, et une fois au milieu de son troncon arriere [V] ; le dernier troncon suit la rallonge demandee")
un("np.linspace(-74.05, LATTES[2][1] + .30, 6)]", "np.linspace(-74.05, LATTES[2][1] + .30, 6), np.linspace(LATTES[3][0] - .36, LATTES[3][1] + .30, 7)]")
i = s.index("def joint(c):"); j = s.index("def poutre(c):")
s = s[:i] + r'''def joint(c):
    """Joint tubulaire rouge, d'un seul tenant de la charniere avant au bout arriere : pince sous la latte, il se resserre et passe derriere les noeuds des charnieres ; ouvert a l'avant. Le dessous, qu'on verrait de dehors par la fente porte fermee, est noirci."""
    P = []; ang = (62, 95, 130, 165, 200, 235, 268, 300, 330, 0, 30); R_ = lambda r, z, u=.115, v=.385: [(u + r * math.cos(math.radians(t)), v + r * math.sin(math.radians(t)), z) for t in ang]; D_ = lambda z: R_(.155, z)[:7] + [(.215, .245, z), (.252, .282, z), (.232, .40, z), (.212, .519, z)]          # D : rond cote charniere, base plate contre l'aile de la latte [P]
    z = lambda a: le_long(c, a); a0, a1 = -47.33, A_BOUT + .16; q = [R_(.112, z(a0) - .6), R_(.112, z(a0)), D_(z(a0))]
    for k in (1, 2): q += [D_(z(CH[k][0] + .24)), R_(.120, z(CH[k][0] + .02), .240, .400), R_(.120, z(CH[k][1] - .02), .240, .400), D_(z(CH[k][1] - .22))]
    q = voile(q + [D_(z(a1))], ROUGE, dec=0.0); z0 = z(a0); peint(q, lambda x, y, z: z0 - .61 < z < z0 - .05 and math.hypot(x - .115, y - .385) < .122, "caoutchouc_noir")
    P.append(pose(noircit(q), c, A0, "UVD"))
    for i, (a0, a1) in enumerate(((-47.56, LATTES[0][1]),) + tuple(LATTES[1:])):
        z0, z1 = le_long(c, a0) + (0, -.06, .04, 0)[i], le_long(c, a1) + (.06, -.04, .06, .10)[i]; S_ = lambda um, z: [(0.03, .12, z), (um, .12, z), (um, .184, z), (.24, .184, z), (.10, .27, z)]
        P.append(pose(noircit(voile([S_(.80, z0), S_(.86, z0 - .05), S_(.875, z0 - .16), S_(.875, (z0 + z1) / 2), S_(.875, z1 + .24), S_(.82, z1 + .08), S_(.68, z1)], ROUGE, dec=300)), c, A0, "UVD"))          # la semelle depasse des lattes devant et a leur coupure [P] [V]
    return somme(P)


def noircit(p, v=.45):
    """Porte fermee, tout ce qui regarde vers le bas ou vers la fente de charniere, sous la hauteur v, prend le noir mat du fond de joint : de dehors la ligne reste sombre."""
    for i, f in enumerate(p.f):
        q = p.v[list(f)]; n = np.cross(q[1] - q[0], q[2] - q[0]); n = n / max(np.linalg.norm(n), 1e-12); g = q.mean(0)
        if g[1] < v and (n[1] < -.30 or n[0] < -.55) and p.m[i] in (ROUGE, BLANC): p.m[i] = SOMBRE
    return p


''' + s[j:]

# --- lames et platines fixes : rien de clair dans la fente
un("A(bloc([(.21, .05), (.95, .05), (1.14, -.14), (1.14, .14 - l), (.95, -l - .05), (.21, -l - .05)], .128, .182, c=.018, fin=BLANC), a)          # son dos clair se voit de dehors, entre les noeuds de la porte : trois petites fenetres claires [V]",
   "A(peint(bloc([(.21, .05), (.95, .05), (1.14, -.14), (1.14, .14 - l), (.95, -l - .05), (.21, -l - .05)], .128, .182, c=.018, fin=BLANC), lambda x, y, z: z < .17, SOMBRE), a)          # dos et chant sombres : entre les noeuds on les voit de dehors, porte fermee")
i = s.index("            A(peint(bloc([(.21, .03), (.757, .03)"); j = s.index("        for x in (.385, l / 2, l - .385):")
s = s[:i] + "            A(peint(bloc([(.21, .03), (.757, .03), (.94, -.153), (.94, .153 - l), (.757, -l - .03), (.21, -l - .03)], .128, .182, c=.018, fin=BLANC), lambda x, y, z: z < .17, SOMBRE), a)\n" + s[j:]
un("        else:          # derriere, la plaque suit le bord de l'encoche : plus large, elle ressortait dans la fente et sous la peau, qui descend moins vite que l'axe ; dehors tout est noir, sauf les trois fenetres, tenues par une bande claire cachee aux deux bouts [V]\n",
   "        else:          # derriere, la plaque suit le bord de l'encoche ; dehors tout est noir\n")
un('A(bloc(q, e0, e1, c=.018, fin="interieur_noir" if k == 1 else BLANC), a)', 'A(peint(bloc(q, e0, e1, c=.018, fin="interieur_noir" if k == 1 else BLANC), lambda x, y, z: y < .24, SOMBRE), a)')
open(f + ".neuf", "w", encoding="utf8", newline="\n").write(s); py_compile.compile(f + ".neuf", cfile=f + ".c_", doraise=True); os.remove(f + ".c_"); os.replace(f + ".neuf", f); print("fait")
