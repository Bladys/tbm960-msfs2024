# -*- coding: utf-8 -*-
"""bandeau.py : ce que porte le bandeau : GMC 711, MD302, MASTER, LVL, micro, plaquettes, logement de la tablette ; et la plaque HOMESAFE. En mm, plan « bandeau » (u, v) sauf mention."""
from outils2d import *
from ecrans import GMC, OB
import pieces as P

ZG = -.1; HT = 1.75                                     # face du GMC, a fleur de la tole ; saillie de ses touches (hauteurs relevees par balayage de plans entre 01b, 01c, 01a et 04a)
X_ = lambda pouces: -pouces * 25.4                     # x de l'avion (pouces) -> u (mm)
V_ = lambda y: (y - 19.15) * 25.4 / .994239            # y de l'avion (pouces) -> v (mm)
TOUCHES = {"CEN_008": ("HDG", 3.94, 19.61), "CEN_009": ("APR", 3.24, 19.61), "CEN_010": ("NAV", 2.45, 19.61), "CEN_011": ("FD", 1.60, 19.61), "CEN_012": ("AP", .86, 19.60), "CEN_013": ("YD", .16, 19.60), "CEN_014": ("ALT", -.71, 19.60), "CEN_015": ("VS", -1.57, 19.60), "CEN_016": ("FLC", -4.08, 19.61), "CEN_017": ("AT", .51, 19.04), "CEN_018": ("BC", 3.25, 18.50), "CEN_019": ("BANK", 1.60, 18.50), "CEN_020": ("XFR", .51, 18.51), "CEN_021": ("VNV", -1.57, 18.50)}
LG, HG, JG = 10.7, 6.9, .3
BOUTONS = {"CEN_022": (3.93, 18.87, 19.5, 13.5), "CEN_023": (2.44, 18.88, 19.4, 13.5), "CEN_024": (-.71, 18.88, 19.6, 13.5), "CEN_025": (-3.34, 18.92, 23.5, 27.4), "CEN_026": (-5.00, 18.87, 19.5, 13.5)}
ROUE = (X_(-2.28), V_(19.06), 7.5, 27.5, 15.9, -9.7 + ZG)       # u, v, fente (l, h), rayon, axe
TROUS_GMC = [(-112.8, 3.0, 1.85), (139.7, -2.3, 1.5)]; CELL_GMC = (-40.3, -2.3, 2.2)


def cont_gmc(d, k):
    x, y, l, h, r = GMC; return cadre(x - l / 2 + d, x + l / 2 - d, y - h / 2 + d, y + h / 2 - d, r - d, k, reparti(x - l / 2, x + l / 2, 9), reparti(y - h / 2, y + h / 2, 9), reparti(x + l / 2, x - l / 2, 9), reparti(y + h / 2, y - h / 2, 9))


COL_R, COL_H, COL_L = 9.75, 2.8, .8                    # collerette d'un bouton : rayon, hauteur, largeur (photos 01a, 01c, 04a, 04b)
COL_SPD, OUV_SPD = 11.75, 43.0                         # celle de SPD est ouverte en haut de +/- 43 degres : le bec de la couronne FMS / MAN y passe


def _bout(p, S, fin, debut):
    """Ferme le bout d'un bourrelet ouvert : section S, du pied dehors au pied dedans (5 points dans la forme basse)."""
    S = np.asarray(S, float); o = p.ilot(); m = len(S); L = [(0, 1, 3, 4), (1, 2, 3)] if m == 5 else [(0, i, i + 1) for i in range(1, m - 1)]; d = np.linalg.norm(S[:, :2] - S[0, :2], axis=1); w = [(o + a, float(z)) for a, z in zip(d, S[:, 2])]
    if not debut: L = [tuple(reversed(f)) for f in L]
    p.ajoute(S, L, [[w[i] for i in f] for f in L], fin)


def collerette(p, u, v, r, H=0, ouvert=0.0):
    """Bourrelet brillant au pied d'un bouton. ouvert : demi-ouverture en haut, en degres."""
    F = "collerette"; h, l = COL_H, COL_L; pr = [(r, .02), (r, h - .4), (r - .4, h), (r - l, h - .4), (r - l, .3)] if not H else [(r, .02)] + [(r - .4 + .4 * math.cos(t), h - .4 + .4 * math.sin(t)) for t in np.linspace(0, math.pi, 13)] + [(r - l, .3)]
    if not ouvert: n = 160 if H else 40; p.mur([en3(rond(u, v, q, n), ZG + z) for q, z in pr], F); return
    n = 144 if H else 32; T = np.radians(np.linspace(90 + ouvert, 450 - ouvert, n + 1)); A = [np.stack([u + q * np.cos(T), v + q * np.sin(T), np.full(n + 1, ZG + z)], 1) for q, z in pr]; p.mur(A, F, boucle=False); _bout(p, [a[0] for a in A], F, True); _bout(p, [a[-1] for a in A], F, False)


def joues(p, H=0):
    """Deux joues brillantes en croissant de part et d'autre de la molette : bord interieur droit, bord exterieur bombe."""
    u, v = ROUE[:2]; F = "collerette"; n = 64 if H else 14; b = 13.3
    for s in (1, -1):
        y = np.linspace(-b, b, n + 1); y = y if s > 0 else y[::-1]; k = 1 - (y / b) ** 2; w = .5 + 2.15 * k; h = .45 + 1.05 * k; x0 = 3.42
        pr = [(w, 0 * h + .02), (w - .12 - .10 * k, .62 * h), (.52 * w, h), (0 * w, .80 * h), (0 * w, 0 * h - .8)] if not H else [(w, 0 * h + .02)] + [(w * (.52 + .48 * math.cos(t) ** .7), h * math.sin(t) ** .8) for t in np.linspace(.35, math.pi / 2, 7)] + [(w * .52 * (1 - t), h * (1 - .20 * t * t)) for t in np.linspace(0, 1, 6)[1:]] + [(0 * w, 0 * h - .8)]
        A = [np.stack([u + s * (x0 + a), v + y, ZG + z], 1) for a, z in pr]; p.mur(A, F, boucle=False)
        for i, deb in ((0, True), (-1, False)): _bout(p, [a[i] for a in A], F, deb)


def anneaux_lum():
    """Jour lumineux au pied des boutons et a droite de la molette (photo de nuit 04e) : noir de jour, blanc la nuit avec l'eclairage du poste."""
    p = Piece(); uv = [(.5, .5)] * 4
    for c, (x, y, D, h) in BOUTONS.items():
        u, v = X_(x), V_(y); spd = c == "CEN_025"; a, b, z, n = (9.4, 10.93, .75, 48) if spd else (8.02, 8.93, 1.7, 40); A, B = rond(u, v, b, n), rond(u, v, a, n); V = np.vstack([en3(A, ZG + z), en3(B, ZG + z)]); p.ajoute(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [uv] * n, "CKP_VOYANTS")
    u, v = ROUE[:2]; y = np.linspace(-9.8, 9.8, 13); V = np.vstack([np.stack([np.full(13, u + 3.40), v + y, np.full(13, ZG + .25)], 1), np.stack([np.full(13, u + 3.12), v + y, np.full(13, ZG + .25)], 1)]); return p.ajoute(V, [(i, i + 1, 14 + i, 13 + i) for i in range(12)], [uv] * 12, "CKP_VOYANTS")


def gmc(H=0):
    p = Fab(); F = "platine_gmc"; k = 10 if H else 4; e = .55; gr = lambda x, y: 0 if x < -38 else 1 if x < 62 else 2; kt = 6 if H else 2
    p.mur([en3(cont_gmc(0, k), -.3), en3(cont_gmc(0, k), -6.0), en3(cont_gmc(.6, k), -6.0)], "fond_joint")                     # joint noir entre tole et platine
    C = cont_gmc(.6, k); pr = conge(.6, ZG - e, .6 + e, ZG, 6 if H else 1); p.mur([en3(C, -6.0), en3(C, ZG - e)], F); A = [en3(cont_gmc(d, k), z) for d, z in pr]; p.plan(A, F, groupe=gr); T = []
    for n, (t, x, y) in TOUCHES.items(): a, b = LG / 2 + JG, HG / 2 + JG; T.append(cadre(X_(x) - a, X_(x) + a, V_(y) - b, V_(y) + b, 1.1, kt))
    u, v, l, h, r, za = ROUE; f = cadre(u - l / 2, u + l / 2, v - h / 2, v + h / 2, 1.0, kt, dr=[v - 5, v + 5], ga=[v + 5, v - 5]); V = [rond(x, y, q, 32 if H else 10) for x, y, q in TROUS_GMC]; B = [A[-1], f] + T + V
    if H: x, y, q = CELL_GMC; c = rond(x, y, q, 48); B.append(c); p.mur([en3(c, ZG), en3(rond(x, y, q - .1, 48), ZG - .2), en3(rond(x, y, q - .25, 48), ZG - .2), en3(rond(x, y, q - .3, 48), ZG + .02)], ["fond_joint", "fond_joint", "cellule"]); p.region([rond(x, y, q - .3, 48)], ZG + .02, "cellule", 0, (0, 900))
    p.region(B, ZG, F, 9.0 if not H else 26.0, groupe=gr)
    for c in T: p.trou(c, ZG, ZG - 2.6, "fond_joint", bord=.2 if H else 0, seg=3)
    for c in V: p.trou(c, ZG, ZG - 3.0, "noir_mat")
    f2 = cadre(u - l / 2, u + l / 2, v - h / 2 - 1.0, v + h / 2 + 1.0, 1.0, kt, dr=[v - 5, v + 5], ga=[v + 5, v - 5]); p.mur([en3(f, ZG), en3(f2, ZG - 1.2)], "fond_joint"); b = cadre(u - 4.6, u + 4.6, v - 18, v + 18, .5, kt, dr=[v - 5, v + 5], ga=[v + 5, v - 5]); p.mur([en3(b, ZG - 1.4), en3(b, za - 17.4)], "fond_joint"); p.fond(b, za - 17.4, "fond_joint")
    for c, (x, y, D, h_) in BOUTONS.items(): collerette(p, X_(x), V_(y), COL_SPD if c == "CEN_025" else COL_R, H, OUV_SPD if c == "CEN_025" else 0)
    joues(p, H); return p


def touche_gmc(H=0):
    k = 10 if H else 2; p = [(0, -1.6), (0, HT - .65), (.55, HT - .05), (.75, HT)] if not H else [(0, -1.8), (0, HT - .7)] + conge(0, HT - .7, .6, HT - .02, 5)[1:] + [(.95, HT + .02)]; H_ = HG / 2
    return P.coussin(LG, HG, .8, p, k, "touche_gmc", bombe=(lambda x, y: -.10 * max(0.0, 1 - (y / (H_ - .9)) ** 2)) if H else None)


def _entaille(t, r, e, rho=4.2, k=3, doux_=0.0):
    """Rayon a l'angle t d'un cylindre de rayon r entame par k gouges de rayon rho dont le fond est a e de l'axe. doux_ : arete adoucie (forme haute)."""
    d = (t - math.pi / 2 + math.pi / k) % (2 * math.pi / k) - math.pi / k; c = e + rho; s = c * math.sin(d)
    if abs(s) >= rho or math.cos(d) <= 0: return r
    q = max(c * math.cos(d) - math.sqrt(rho * rho - s * s), .5); return min(r, q) - (max(doux_ - abs(r - q), 0) ** 2 / (4 * doux_) if doux_ else 0)


def bouton_gmc(code, H=0):
    """Boutons du GMC, 13,5 mm de haut, 15,9 mm au pied et 15 au bout (photos 01b, 01c). CRS lisses ; HDG a trois gouges en cuillere ; ALT SEL a dix petites cannelures. Le pied tourne dans la collerette fixe."""
    h = BOUTONS[code][3]; F = "bouton_gmc"; hdg, alt = code == "CEN_022", code == "CEN_024"; cote = lambda z: 7.95 - .45 * max(0.0, (z - 4.0) / (h - 4.8)); c = 1.0
    if not H: Z_ = [1.0] + ([4.2, 5.4, 7.4, 10.4] if hdg else [4.0]) + [h - .8]; q = [(cote(z), z, 0.0) for z in Z_] + [(6.75, h, .35)]
    else: Z_ = [1.0] + (list(np.linspace(4.0, h - c, 34)) if hdg else [3.2, 3.6, h - c] if alt else [4.0, h - c]); q = [(cote(z), z, 0.0) for z in Z_] + [(7.5 - c + c * math.cos(t), h - c + c * math.sin(t), .55 * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 7)[1:]]
    if hdg: q += [(2.3, h + (.06 if H else .03), 0.0)]
    elif H: q += [(4.0, h + .08, 0.0), (1.6, h + .11, 0.0)]
    elif alt: q += [(4.9, h + .05, 0.0)]                # le fond plat reste un disque : pas de face en etoile
    z0 = 4.3; fond = lambda z: 8.2 - 4.1 * math.sin(math.pi / 2 * min(1.0, max(0.0, (z - z0) / (h - z0))) ** .7)

    def ray(t, i, r):
        _, z, x = q[min(i, len(q) - 1)]
        if hdg and z > z0 and r > 3.0: return _entaille(t, r, fond(min(z, h)) - x, doux_=.35 if H else 0.0)
        if alt and z > 3.3 and r > 5.0:
            d = ((t + math.pi / 10) % (math.pi / 5) - math.pi / 10) * 7.6; return r - (.62 * math.sqrt(max(0.0, 1 - (d / 1.2) ** 2)) if H else .62 * (abs(d) < .1))
        return r
    n = (240 if hdg else 240 if alt else 112) if H else (60 if hdg else 40 if alt else 32); p = P.tour([(a, z) for a, z, _ in q], n, F, a0=0 if hdg or alt else None, rayon=ray)
    if hdg:                                            # les colonnes de sommets a 30 degres du milieu de chaque gouge suivent son arete : arete nette, sans dents
        k = math.pi / 3
        for i, (r, z, x) in enumerate(q):
            zc = min(z, h); e = fond(zc) - x; c = e + 4.2; r0 = q[-2][0] if r < 3 else r; e_ = fond(h) - q[-2][2] if r < 3 else e; c = e_ + 4.2; cs = (r0 * r0 + c * c - 4.2 ** 2) / (2 * r0 * c); dc = math.acos(min(1.0, cs)) if e_ < r0 else 0.0; dc = max(dc, math.radians(12)) if z > 2 else math.pi / 6
            for s in range(n):
                t = 2 * math.pi * s / n; d = (t - math.pi / 2 + k) % (2 * k) - k; a = abs(d); w = a * dc / (k / 2) if a <= k / 2 else dc + (a - k / 2) * (k - dc) / (k / 2); t2 = t + math.copysign(w, d) - d; r2 = ray(t2, i, r); p.v[i * n + s] = (r2 * math.cos(t2), r2 * math.sin(t2), z)
    return p


H_COUR, H_SPD = 13.0, 27.4                             # hauteurs de la couronne et du bouton SPD au-dessus de la platine (photo 01b, de cote)


def spd_couronne(H=0):
    """Couronne FMS / MAN : embase plate de 18,4 mm avec un bec qui porte l'index, puis corps de 14,4 mm sur 13 de haut."""
    F = "bouton_gmc"; h = H_COUR; B = 11.9 - 9.2
    q = [(9.2, 1.0, 0), (9.2, 1.75, 1), (9.2, 2.3, 1), (8.85, 2.65, 1), (7.75, 2.65, 0), (7.25, 3.1, 0), (7.15, h - .8, 0), (6.45, h, 0), (5.45, h, 0), (5.45, h - 3.5, 0), (3.4, h - 3.5, 0)] if not H else [(9.2, 1.0, 0), (9.2, 1.7, 1)] + [(9.2 - d, z, 1) for d, z in conge(0, 2.2, .45, 2.65, 5)] + [(7.95, 2.65, 0)] + [(7.95 - .7 * math.sin(t), 2.65 + .7 * (1 - math.cos(t)), 0) for t in np.linspace(0, math.pi / 2, 6)[1:]] + [(7.15, h - .9, 0)] + [(7.15 - d, z, 0) for d, z in conge(0, h - .9, .9, h, 6)][1:] + [(5.65, h, 0), (5.45, h - .2, 0), (5.45, h - 3.5, 0), (3.4, h - 3.5, 0)]
    demi = lambda d: 1.0 if d < 2.35 else 0.0 if d > (3.0 if H else 2.6) else (3.0 - d) / .65

    def ray(t, i, r):
        a = abs((t - math.pi / 2 + math.pi) % (2 * math.pi) - math.pi)
        if not q[min(i, len(q) - 1)][2]: return r
        return r + B * (demi(a * 10.6) if H else (1.0 if a < math.radians(8) else 0.0))
    p = P.tour([(a, z) for a, z, _ in q], 48 if not H else 288, F, dessus=False, a0=0, rayon=ray); t = math.radians(ANGLE_SPD); R_ = np.eye(4); R_[:2, :2] = [[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]; return p.T(R_)      # livree sur FMS : l'index vise la gauche


ANGLE_SPD = 25.0                                       # de chaque cote du haut : FMS a gauche, MAN a droite


def spd_bouton(H=0):
    h = H_SPD; F = "bouton_gmc"; b = H_COUR - 1.8; q = [(5.0, b), (5.0, h - .8), (4.3, h)] if not H else [(5.0, b), (5.0, h - 1.0)] + [(5.0 - d, z) for d, z in conge(0, h - 1.0, 1.0, h, 6)][1:] + [(2.4, h + .08)]; return P.tour(q, 28 if not H else 112, F)


def roue(H=0):
    """Molette DN / UP, autour de l'axe X local (l'axe passe par l'origine). Bande de 6,1 mm striee, avec une rainure tous les 4,5 mm (photo 04a) ; flancs droits."""
    r = ROUE[4]; w = 3.05; q = [(w, 5.0), (w, r - .35), (w - .35, r), (-w + .35, r), (-w, r - .35), (-w, 5.0)]; n = 48 if not H else 660; K = 22; N = 110
    V, F, U, M = [], [], [], []; A = np.linspace(0, 2 * np.pi, n, endpoint=False); g_ = lambda a: .13 * abs(math.cos(a * N / 2)) ** .7 + .42 * math.exp(-((((a + math.pi / K) % (2 * math.pi / K)) - math.pi / K) * r / .30) ** 2)
    for i_, (x, z) in enumerate(q):
        for a in A: d = g_(a) if H and i_ in (2, 3) else 0; V.append((x, (z - d) * math.sin(a), (z - d) * math.cos(a)))
    for i in range(5):
        for s in range(n):
            t = (s + 1) % n; g = (i * n + s, i * n + t, (i + 1) * n + t, (i + 1) * n + s); F.append(g); l0, l1 = s * 2 * math.pi * r / n, (s + 1) * 2 * math.pi * r / n; M.append("molette")
            if i in (0, 4): o = 100.0 + 50 * i; e = 1 if i else -1; U.append([(o + e * V[a][2], V[a][1]) for a in g])            # flancs : projetes de cote
            else: o = 40.0 + [0, 0, .5, 6.0][i]; e = [0, .5, 5.5, .5][i]; U.append([(o, l0), (o, l1), (o + e, l1), (o + e, l0)])
    return Piece().ajoute(V, F, U, M)


# ------------------------------------------------------------------ MD302 : plan officiel 6420302
MD = (X_(9.28) - .15, V_(19.37) + .15, 139.7, 60.2, 8.4); MDX = 32.0; MD_IMG = (48.8, 36.6)
ZMD = -7.9; JMD, JMD_BAS = .8, .6                      # l'instrument est encastre : sa face depasse de 0,5 mm (vis triangulees sur 01a, 01b, 01c et 04a) ; jour noir autour, plus etroit en bas contre le pli


def _tour_md(H=0):
    """Contours du cadre du MD302, memes rangs : N avec les encoches d'angle, D sans. Rend (N, D, E, quarts, cotes)."""
    l, h = 69.85, 30.1; mx = reparti(-62.0, 62.0, 11); my = reparti(-22.0, 22.0, 11); BO = [(x, -h) for x in mx]; DR = [(l, y) for y in my]; HA = [(-x, h) for x in mx]; GA = [(-l, -y) for y in my]; k = 8 if H else 3; a, b, r, rn = 7.4, 7.2, 2.0, 3.7; kn = 10 if H else 4

    def encoche(sx, sy):
        x, y = sx * (l - a), sy * (h - b); return np.array([(sx * l, y), (x + sx * rn, y)] + [(x + sx * rn * (1 - math.sin(t)), y + sy * rn * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, kn + 1)[1:-1]] + [(x, y + sy * rn), (x, sy * h)])
    E = [encoche(-1, -1), encoche(1, -1)[::-1], encoche(1, 1), encoche(-1, 1)[::-1]]; D = []
    for i, (sx, sy, t0) in enumerate(((-1, -1, 180), (1, -1, 270), (1, 1, 0), (-1, 1, 90))): D.append(np.vstack([[E[i][0]], [(sx * (l - r) + r * math.cos(math.radians(t0 + 90 * j / k)), sy * (h - r) + r * math.sin(math.radians(t0 + 90 * j / k))) for j in range(k + 1)], [E[i][-1]]]))
    t = lambda C: np.vstack([C[0], BO, C[1], DR, C[2], HA, C[3], GA]); return t(E), t(D), E, D, (BO, DR, HA, GA)


def cont_md(d, H=0, u=None, v=None):
    """Ouverture de la tole autour du MD302, reduite de d ; dans le plan « bandeau » (ou autour de l'origine si u = v = 0)."""
    C = decale(_tour_md(H)[1], d - JMD); C[:, 1] = np.maximum(C[:, 1], d - 30.1 - JMD_BAS); return C + ((MD[0], MD[1]) if u is None else (u, v))


def md302(H=0):
    """Cadre 139,7 x 60,2 : quatre pattes d'angle noires en retrait de 3,3 mm sous des encoches rondes, deux fenetres biseautees, cellule en haut. Origine au milieu ; face a z = 8,4, tole a z = 7,9 (l'instrument est encastre), joint noir autour."""
    p = Fab(); F = "alu_noir_md"; e = 8.4; c = .4; zp = e - 3.3; zg = zp - 1.7; ZT = -ZMD; N, C, E, D, (BO, DR, HA, GA) = _tour_md(H); O = cont_md(0, H, 0, 0)
    p.mur([en3(O, ZT - .3), en3(O, zg), en3(C, zg)], "fond_joint"); A = [en3(decale(N, d), z) for d, z in conge(0, e - c, c, e, 5 if H else 1)]; p.mur([en3(C, zg), en3(C, zp)], "noir_mat"); p.plan(A, F)
    for i in range(4): p.mur([en3(E[i], zp), en3(E[i], e - c)], F, boucle=False)      # flancs des encoches
    for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):       # flancs droits entre deux encoches, dans le prolongement de la paroi basse
        m = {0: BO, 1: DR, 2: HA, 3: GA}[i]; q = np.vstack([[E[i][-1]], m, [E[j][0]]]); p.mur([en3(q, zp), en3(q, e - c)], F, boucle=False)
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        lo = np.vstack([D[i], E[i][::-1][1:-1]]); x, y = sx * 66.3, sy * 26.55; o = (p.ilot(), 0)
        zv = zp + 2.4; hx = rond(x, y, 1.6, 6, .3 + i)
        if not H: t = rond(x, y, 2.85, 14); q = lambda R_, z: en3(rond(x, y, R_, 14), z); p.region([lo, t], zp, "noir_mat", 0, o); p.mur([en3(t, zp), q(2.7, zp + .05), q(2.7, zv - .45), q(2.25, zv)], ["fond_joint", "vis_acier", "vis_acier"]); p.region([rond(x, y, 2.25, 14), hx], zv, "vis_acier", 0, (p.ilot(), 0)); p.trou(hx, zv, zv - 1.3, "noir_mat"); continue
        t = rond(x, y, 2.9, 48); q = lambda R_, z: en3(rond(x, y, R_, 48), z); p.region([lo, t], zp, "noir_mat", 0, o); p.mur([en3(t, zp), q(2.85, zp - .3), q(2.7, zp - .3)] + [q(2.15 + .55 * math.cos(a), zv - .55 + .55 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 7)], ["fond_joint", "fond_joint"] + ["vis_acier"] * 7); p.region([rond(x, y, 2.15, 48), hx], zv, "vis_acier", 0, (p.ilot(), 0)); p.trou(hx, zv, zv - 1.4, "noir_mat")
    B = [A[-1]]; kf = 8 if H else 3; s = rond(0, 22.6, 2.5, 24 if H else 12); B.append(s)
    for x in (-MDX, MDX):
        g = lambda s: ([x + s * a for a in reparti(-24.25, 24.25, 11)], [s * a for a in reparti(-18, 18, 11)], [x + s * a for a in reparti(24.25, -24.25, 11)], [s * a for a in reparti(18, -18, 11)]); o = cadre(x - 28.25, x + 28.25, -22, 22, 4.0, kf, *g(1)); o1 = cadre(x - 27.95, x + 27.95, -21.7, 21.7, 3.7, kf, *g(1)); i1 = cadre(x - 25.2, x + 25.2, -19, 19, 1.5, kf, *g(.9)); q = cadre(x - 23.9, x + 23.9, -17.8, 17.8, .3, kf, *g(.85)); B.append(o); p.mur([en3(o, e), en3(o1, e - .3), en3(i1, 5.2), en3(i1, 4.9), en3(q, 4.9)], [F, F, "fond_joint", "dalle_eteinte"]); p.fond(q, 4.9, "dalle_eteinte")
    p.region(B, e, F, 0 if H else 10.0); p.trou(s, e, e - 1.2, "fond_joint", "cellule_rouge"); return p


def md_bouton(H=0):
    """Molette du MD302 : 15,7 mm au pied, 12,7 au bout, 16,3 de long, cannelee. z = 0 sur le cadre."""
    h = 16.3; F = "noir_satin"
    if not H: return P.tour([(4.0, .02), (4.0, 1.0), (7.85, 1.2), (6.5, h - .7), (5.9, h)], 32, F, fins=[F, F, F, F, "md_face"])
    m = 24 * 10; can = lambda t, i, r: r - (.36 * abs(math.cos(t * 12)) ** .7 if 2 <= i <= 5 else 0); return P.tour([(4.0, 0.0), (4.0, 1.0), (7.85, 1.1), (7.75, 2.2), (7.1, 8.5), (6.6, h - 1.2)] + [(6.45 - d, z) for d, z in conge(0, h - .8, .7, h, 5)] + [(3, h - .1)], m, F, fins=[F] * 10 + ["md_face"] * 2, a0=0, rayon=can)


# ------------------------------------------------------------------ MASTER WARNING, MASTER CAUTION, LVL
MW = [("GAU_005", X_(14.28), V_(18.80)), ("GAU_006", X_(13.08), V_(18.80))]; LM, HM, SM = 23.4, 17.8, 10.7


def master_boitier(H=0):
    """Boitier noir, bague claire et entretoise des deux alarmes. Origine : milieu du voyant de gauche ; z = 0 sur la tole."""
    p = Fab(); k = 6 if H else 2; du = MW[1][1] - MW[0][1]
    for x in (0.0, du):
        c = lambda d: cadre(x - LM / 2 + d, x + LM / 2 - d, -HM / 2 + d, HM / 2 - d, max(.9 - d, .15), k, [x - 4, x + 4], [0], [x + 4, x - 4], [0]); pr = [(0, 0), (0, 9.0)] + ([(0, 9.35), (.25, 9.6)] if not H else [(0, 9.3)] + conge(0, 9.3, .3, 9.6, 5)[1:]) + [(.55, 9.6), (.7, 9.4), (.7, 6.6)]; fn = ["noir_satin"] + ["bague_master"] * (len(pr) - 3) + ["fond_joint"]
        p.mur([en3(c(d), z) for d, z in pr], fn); p.fond(c(.7), 6.6, "fond_joint")
    e = cadre(LM / 2 + .15, du - LM / 2 - .15, -HM / 2 + .6, HM / 2 - .6, .4, k); q = lambda d: cadre(LM / 2 + .15 + d, du - LM / 2 - .15 - d, -HM / 2 + .6 + d, HM / 2 - .6 - d, .4 - min(d, .3), k); p.mur([en3(q(0), 0), en3(q(0), 7.4), en3(q(.3), 7.7)], "planche"); p.fond(q(.3), 7.7, "planche"); return p


def master_cabochon(H=0, fin="verre_rouge"):
    """Cabochon translucide, z = 0 sur la tole ; il s'enfonce de 1 mm."""
    k = 8 if H else 2; p = [(0, 7.9), (0, 10.0), (.75, SM)] if not H else [(0, 7.8), (0, 9.7)] + conge(0, 9.7, .9, SM, 6)[1:] + [(1.9, SM), (1.95, SM - .02)]; q = P.coussin(LM - 2.5, HM - 2.5, .7, p, k, fin + "_bord", bombe=(lambda x, y: 0.0) if H else None)
    if H: a, b = (LM - 2.5) / 2 - 1.93, (HM - 2.5) / 2 - 1.93; q.m = [fin if all(abs(q.v[i, 0]) < a and abs(q.v[i, 1]) < b for i in f) else m for m, f in zip(q.m, q.f)]
    return q


LV = (X_(5.56), V_(18.75), 18.0)                       # u, v, cote de l'embase
LV_C, LV_Z, LV_F = 15.8, 5.0, 4.62                     # cote du cabochon, hauteur du liseret, hauteur de la face (photo 04a)


def lvl_cadre(H=0):
    """Embase noire du bouton LVL, posee sur la tole ; puits de 16,2 mm ou coulisse le cabochon."""
    p = Fab(); k = 6 if H else 2; a = LV[2] / 2; c = lambda d: cadre(-a + d, a - d, -a + d, a - d, max(1.3 - d, .3), k); pr = [(0, 0), (0, .7), (.25, .95), (.9, .95), (.9, -1.6)] if not H else [(0, 0)] + conge(0, .65, .3, .95, 5) + [(.8, .95), (.9, .85), (.9, -1.6)]; p.mur([en3(c(d), z) for d, z in pr], ["noir_satin"] * (len(pr) - 2) + ["fond_joint"]); return p.fond(c(.9), -1.6, "fond_joint")


def lvl_touche(H=0):
    """Cabochon : flancs noirs, liseret gris clair de 1 mm, face gris fonce en retrait de 0,4 mm."""
    p = Fab(); k = 8 if H else 2; a = LV_C / 2; z = LV_Z; f = LV_F; c = lambda d: cadre(-a + d, a - d, -a + d, a - d, max(1.1 - d, .25), k); B = "bague_lvl"
    if not H: p.mur([en3(c(0), -.6), en3(c(0), z - .25)], "noir_satin"); p.mur([en3(c(d), y) for d, y in [(0, z - .25), (.25, z), (1.1, z), (1.25, f)]], [B, B, "fond_joint"])
    else: p.mur([en3(c(0), -.6), en3(c(0), z - .3)], "noir_satin"); q = conge(0, z - .3, .3, z, 5) + [(1.0, z), (1.1, z - .08), (1.25, f)]; p.mur([en3(c(d), y) for d, y in q], [B] * (len(q) - 2) + ["fond_joint"])
    return p.region([c(1.25)], f, "touche_lvl", 0, (p.ilot(), 0))


def lvl_lettres():
    """Lettres LVL allumees : la maille suit les lettres, aucun rectangle autour. Capitales de 3,4 mm, mot de 5 mm de large, dans la moitie haute."""
    z = LV_F + .05; b, h = 1.5, 4.95; L = lambda x: [[(x, b), (x + .72, b), (x + .72, h), (x, h)], [(x + .72, b), (x + 1.38, b), (x + 1.38, b + .66), (x + .72, b + .66)]]; V = [[(-.97, h), (-.36, b), (0, b + 1.05), (-.27, h)], [(-.36, b), (.36, b), (0, b + 1.05)], [(.27, h), (0, b + 1.05), (.36, b), (.97, h)]]; p = Piece()
    for q in L(-2.55) + V + L(1.17): p.ajoute([(.3 + .94 * x, y, z) for x, y in q], [tuple(range(len(q)))], [[(.5 + x / 40, .5 + y / 40) for x, y in q]], "CKP_VOYANTS")
    return p


# ------------------------------------------------------------------ plaquettes et micro
IMMAT = (X_(.08), V_(20.36), 45.4, 17.4); ETIQ = (X_(2.56), V_(20.35), 69.0, 14.7); MICRO = (X_(5.57), V_(20.06)); HI = 4.8


IMMAT_L, IMMAT_H, IMMAT_PENTE, IMMAT_N = 36.0, 9.0, 12.0, .08      # image du jeu 2048 x 512 : capitales supposees sur 78 % de la hauteur (400 px sur 512), donc 7,0 mm


def immat():
    """Film ou le jeu ecrit l'immatriculation du joueur : un quadrilatere plat, penche de 12 degres vers la droite (la page ecrit droit), coordonnees 0 a 1."""
    a, b, d = IMMAT_L / 2, IMMAT_H / 2, IMMAT_H / 2 * math.tan(math.radians(IMMAT_PENTE)); return Piece().ajoute([(-a - d, -b, 0), (a - d, -b, 0), (a + d, b, 0), (-a + d, b, 0)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], "TBM960_IMMAT_POSTE")


def plexi(q, l, h):
    """Bloc transparent (photos 04a, 04b) : fond du gris de la tole, tranches claires a gauche et a droite, deux filets de lumiere au bord de la face, presque rien en haut et en bas."""
    L = []
    for f in q.f:
        P_ = np.array([q.v[i] for i in f], float); z = P_[:, 2].min(); x, y = np.abs(P_[:, :2].mean(0)); dx, dy = l / 2 - x, h / 2 - y; d = min(dx, dy); fil = d < .3 or d > 1.62
        L.append("plexi_fond" if z > HI - .02 else "plexi_flanc" if z < 2.9 else ("plexi_filet" if fil else "plexi_tranche") if dx < dy else ("plexi_filet_b" if fil else "plexi_flanc"))
    return L


def plaquettes(H=0):
    """Immatriculation (bloc de plexiglas de 4,8 mm, photos 01b, 04a, 04b) et etiquette HOMESAFE (0,4 mm)."""
    p = Fab(); u, v, l, h = IMMAT; k = 8 if H else 2; q = P.coussin(l, h, 1.6, [(0, 0), (0, 3.2), (1.55, 4.72), (1.7, HI)] if not H else [(0, 0), (0, 3.0), (.05, 3.15)] + [(.05 + .15 * i, 3.15 + .157 * i) for i in range(1, 11)] + [(1.65, 4.765), (1.9, HI)], k, "plexi_fond"); q.m = plexi(q, l, h); p.pose(q, u, v); u, v, l, h = ETIQ; q = P.coussin(l, h, .8, [(0, 0), (0, .3), (.12, .4)], k, "etiquette_grise"); p.pose(q, u, v); return p


def micro_trous(H=1):
    """Sept trous de 2,8 mm au pas de 4 mm (forme haute seulement)."""
    u, v = MICRO; return [rond(u, v, 1.4, 32)] + [rond(u + 4.0 * math.cos(math.radians(60 * i)), v + 4.0 * math.sin(math.radians(60 * i)), 1.4, 32) for i in range(6)]


# ------------------------------------------------------------------ logement de la tablette (DRO_012)
def ouverture(H=0):
    """Bord interieur du logement, antihoraire vu de face (u = -x)."""
    k = 12 if H else 6; a = lambda cx, cy, r, t0, t1, m: [(cx + r * math.cos(math.radians(t0 + (t1 - t0) * i / m)), cy + r * math.sin(math.radians(t0 + (t1 - t0) * i / m))) for i in range(m + 1)]
    yb = -20.9; bas = a(168.8 + 8, yb + 8, 8, 180, 270, k) + [(x, yb) for x in (205, 235, 265, 295, 325, 355)] + a(387.5 - 9, yb + 9, 9, 270, 360, k); cr = [(387.5, -7.5), (384.6, -1.6), (376.7, 3.7), (360, 12), (343.3, 18.7), (326.7, 24.5), (310, 29), (293.3, 33.0), (276.7, 35.6), (260, 37.2), (243, 38)]
    cr = [tuple(q) for i, q in enumerate(lisse(cr, 6 if H else 4)) if H or i < 12 or i % 2 == 0]      # le coude de droite en quatre pans par intervalle, le reste en deux
    return np.array(bas + cr + [(215, 38)] + a(168.8 + 8, 30, 8, 90, 180, k) + [(168.8, 5)], float)


def bourrelet(H=0):
    """Tour du logement en plastique grene : 5,6 mm de large, 2,5 mm de saillie. Rend (piece, trou a faire dans la tole)."""
    O = ouverture(H); lar = np.where(O[:, 1] < -20.89, 4.15, np.where(O[:, 1] < -12, 4.9, 5.6)); p = Fab(); F = "bourrelet"; pr = [(1, 0), (1, .9), (.80, 2.2), (.50, 2.55), (.18, 2.2), (0, 1.0), (0, -1.5)] if not H else [(1, -.05), (1, .8)] + [(.5 + .5 * math.cos(t), .8 + 1.75 * math.sin(t)) for t in np.linspace(0, math.pi, 17)][1:-1] + [(0, .8), (0, -1.5)]
    p.mur([en3(decale(O, -lar * d), z) for d, z in pr], F); return p, decale(O, -lar * .55)


PENTE_TAB = .020121                                    # la tablette glisse a 5 degres sous l'horizontale : v monte de .020 mm par mm d'enfoncement
FOND_CASIER, RC = -254.5, 6.0                          # fond du casier (n, mm) : la tablette rangee s'arrete a -248,8 ; rayon du raccord entre parois et fond
PLAFOND_CASIER, JOUE_CASIER = .35, .25                 # la casquette plonge derriere : au fond, le plafond perd 35 % de sa hauteur et la joue droite rentre d'un quart de sa distance a u = 300 (5 mm de marge au moins, mesures sur l'avion assemble)


def section_casier(I, d):
    """Contour du casier a la profondeur d (mm) : plancher parallele a la course de la tablette, plafond qui s'abaisse en courbe sous la casquette, joue droite un peu rentree."""
    C = np.array(I, float); v = C[:, 1]; s = d / 250.0; C[:, 1] = v + PENTE_TAB * d * np.clip(-v / 16.0, 0, 1) - np.maximum(v, 0) * PLAFOND_CASIER * s * s; C[:, 0] -= np.maximum(C[:, 0] - 300.0, 0) * JOUE_CASIER * s; return C


def rentre_cadre(C, d):
    """Contour rentre de d sur ses quatre cotes, par mise a l'echelle : a la difference de decale, aucun petit arrondi ne se retourne."""
    lo, hi = C.min(0), C.max(0); m, k = (lo + hi) / 2, 1 - 2 * d / (hi - lo); return m + (C - m) * k


def logement(H=0):
    """Casier a droite du bandeau (photos 01c, 05a du 960) : plancher, deux joues, plafond et fond ferme a 25 cm, tout en noir satine ; raccords arrondis. Plancher lisse : le tapis nervure lu sur 01c (pas de 6,2 mm), peint dans la carte de relief, faisait un moire vu en rasant depuis le siege. La tablette y glisse a plat, 5 mm au-dessus. En mm, plan « bandeau »."""
    p = Fab(); F = "casier"; O = ouverture(H); I = decale(O, -1.4); zr = FOND_CASIER + RC; S = lambda z: section_casier(I, -1.5 - z)
    pr = [(RC * (1 - math.cos(t)), zr - RC * math.sin(t)) for t in np.linspace(0, math.pi / 2, 9 if H else 4)[1:]]; pz = [-1.5] + ([-20.0 * k for k in range(1, 13)] if H else [-70.0, -125.0, -170.0, -212.0]) + [zr]
    A = [en3(O, -1.5)] + [en3(S(z), z) for z in pz] + [en3(rentre_cadre(S(zr), d), z) for d, z in pr]; p.mur(A, ["noir_mat"] + [F] * (len(A) - 2)); p.region([A[-1]], FOND_CASIER, F, 30.0 if H else 40.0, (p.ilot(), 0))
    return p


# ------------------------------------------------------------------ HOMESAFE, plan vertical a = -119.30, origine au milieu de l'anneau (x 0 ; y 22.66)
HS_Y = lambda y: (y - 22.66) * 25.4


def contour_hs(H=0):
    h = [(61.8, HS_Y(22.46)), (55, HS_Y(22.60)), (45, HS_Y(22.82)), (36, HS_Y(23.02)), (27, HS_Y(23.19)), (18, HS_Y(23.30)), (9, HS_Y(23.355)), (0, HS_Y(23.37))]
    m = 5 if H else 2; h = [tuple(q) for q in lisse(h + [(-9, h[-2][1])], m)][:7 * m + 1]
    k = 8 if H else 3; yb = HS_Y(22.03); b = [(-61.8 + 5 - 5 * math.cos(math.radians(90 * i / k)), yb + 5 - 5 * math.sin(math.radians(90 * i / k))) for i in range(k + 1)] + [(-28, yb), (0, yb), (28, yb)]; b += [(-x, y) for x, y in reversed(b[:k + 1])]; return np.array(b + h + [(-x, y) for x, y in reversed(h[:-1])], float)


VIS_HS = [(-54.5, HS_Y(22.30)), (54.5, HS_Y(22.30))]


def plaque_hs(H=0):
    C = contour_hs(H); p = Fab(); F = "planche"; pr = conge(0, -.5, .5, 0, 5 if H else 1); p.mur([en3(C, -1.6), en3(C, -.5)], F); A = [en3(decale(C, d), z) for d, z in pr]; p.plan(A, F); n = 84 if H else 28; w = rond(0, 0, 9.5, n, math.pi / n); V = [rond(x, y, 3.25, 48 if H else 16) for x, y in VIS_HS]; p.region([A[-1], w] + V, 0.0, F, 22.0)
    if H: p.mur([en3(w, 0)] + [en3(rond(0, 0, 9.5 - .5 * math.sin(t), n, math.pi / n), -.5 * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 5)[1:]] + [en3(rond(0, 0, 9.0, n, math.pi / n), -5.0), en3(rond(0, 0, 6.35, n, math.pi / n), -5.0), en3(rond(0, 0, 6.35, n, math.pi / n), -7.0)], [F] * 4 + ["noir_satin", "noir_satin", "fond_joint"])
    else: a = lambda r, z: en3(rond(0, 0, r, n, math.pi / n), z); p.mur([a(9.5, 0), a(9.1, -.45), a(9.0, -5.0), a(6.35, -5.0), a(6.35, -7.0)], [F, "noir_satin", "noir_satin", "fond_joint"])
    p.fond(rond(0, 0, 6.35, n, math.pi / n), -7.0, "fond_joint")
    for (x, y), c in zip(VIS_HS, V):                   # cuvette et vis bombee six pans creux
        m = len(c); a = lambda r, z: en3(rond(x, y, r, m), z)
        if H: p.mur([a(3.25, 0), a(3.05, .22), a(2.85, .22), a(2.55, -.25)] + [a(2.5 * math.cos(t), -.25 + 1.1 * math.sin(t)) for t in np.linspace(0, 1.05, 8)], ["acier_zingue"] * 2 + ["fond_joint"] + ["vis_acier"] * 8); r0 = 2.5 * math.cos(1.05); z0 = -.25 + 1.1 * math.sin(1.05); p.region([rond(x, y, r0, m), rond(x, y, .95, 6)], z0, "vis_acier"); p.trou(rond(x, y, .95, 6), z0, z0 - 1.2, "noir_mat")
        else: p.mur([a(3.25, 0), a(2.9, .2), a(2.45, 0.0), a(1.3, .70)], ["acier_zingue", "fond_joint", "vis_acier"]); p.fond(rond(x, y, 1.3, m), .70, "vis_acier")
    return p


def bouton_hs(H=0):
    """Bouton rouge orange bombe, trou noir au milieu. z = 0 sur la plaque ; il s'enfonce de 1,5 mm."""
    F = "orange_homesafe"; R0 = 6.0; h = -.8; dome = lambda r: h - 1.9 * (r / R0) ** 2
    if not H: return P.tour([(R0, -5.6), (R0, dome(R0) - .1), (R0 * .86, dome(R0 * .80)), (R0 * .5, dome(R0 * .5)), (1.70, dome(1.70)), (1.45, h), (1.45, h - 1.2)], 28, fins=[F, F, F, F, "bague_hs", "fond_joint"])
    pr = [(R0, -5.8), (R0, dome(R0) - .4)] + [(R0 * math.cos(t) if False else R0 - .5 * (1 - math.cos(t)), dome(R0) - .4 + .55 * math.sin(t)) for t in np.linspace(0, 1.3, 5)[1:]] + [(r, dome(r)) for r in np.linspace(5.3, 1.70, 10)] + [(1.52, h - .03), (1.45, h - .1), (1.45, h - 1.6)]; return P.tour(pr, 96, fins=[F] * (len(pr) - 4) + ["bague_hs", "bague_hs", "fond_joint"])
