# -*- coding: utf-8 -*-
"""Tour 1, peaux : maille en rangs reguliers et colonnes, normales exactes partout, boudins a 5 degres entre faces, plaques de visite d'une seule tenue avec la peau, joints, vis et rivets en bandes de la planche TOLE."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fonctions import change
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier", "aile"); essai = "essai" in sys.argv

EXACTE = '''

def exacte(nom, p, N, seuil=6.0):
    """Piece -> objet dont chaque sommet porte la normale N (n, 3) de la surface lisse ; une face qui s'en ecarte de plus de seuil degres (chant, biseau) garde la sienne. C'est ce qui donne des reflets continus, quelle que soit la maille"""
    V = np.asarray(p.v, float); NC = []; lim = math.cos(math.radians(seuil))
    for f in p.f:
        f = list(f); q = V[f]; m = sum(np.cross(q[i] - q[0], q[i + 1] - q[0]) for i in range(1, len(f) - 1)); m = m / max(np.linalg.norm(m), 1e-12); n = N[f]; c = n.sum(0); NC += list(n if np.isfinite(n).all() and m @ c > lim * np.linalg.norm(c) else np.repeat(m[None], len(f), 0))
    o = T._objet(nom, V, p.f, np.array(NC), np.array([c for u in p.uv for c in u], float), p.m); o["ouvert"] = 1; return o


def nappe_peau(nom, C, h, fin, vers, dec=0.0):
    """grille posee sur la peau, a la hauteur h : C (n, m, 2) dans la carte, normales de la surface"""
    P = np.asarray(C, float).reshape(-1, 2); return exacte(nom, nappe(PEAU.point(P, h).reshape(*np.shape(C)[:2], 3), fin, dec, vers=vers), PEAU.normale(P), 8.0)


def bandes(nom, lignes, vis=(), carte=PEAU, leve=.005):
    """joints, rivets et vis en bandes de la planche TOLE (rubans.py), posees sur la surface exacte de la carte, normales comprises. lignes : [(points (n, 2) de la carte, bande, ferme)] ; vis : [(points (n, 2), bande)], un motif isole par point"""
    Q, N = [], []
    for C, b, ferme in lignes: C = np.asarray(C, float); n = carte.normale(C); Q.append(RB.ruban(carte.point(C), n, b, ferme=ferme, leve=leve)); N.append(np.repeat(n, 2, 0))
    for C, b in vis: C = np.asarray(C, float); n = carte.normale(C); Q.append(RB.pastille(list(zip(carte.point(C), n)), b, leve=leve)); N.append(np.repeat(n, 4, 0))
    return exacte(nom, somme(Q), np.concatenate(N), 45.0)
'''

NEZ = '''BANDE = .72; X_LANG = 30.95      # BANDE : largeur de la bandelette des vis ; X_LANG : a l'emplanture, avant le bout du boudin, la peau fait le tour du bord d'attaque jusque la (cache sous le boudin)'''

V_DE = '''def v_de(f, x, face): return float(uv(float(x), float(f(x)), face)[0, 1])


_NEZ = {}
def nez(x, face):
    """rangs autour du bord d'attaque, du bord de la bandelette des vis au nez (sans lui), communs a la peau et au boudin : a angle tourne egal, 5 degres au plus entre deux rangs, et jamais loin l'un de l'autre la ou c'est plat"""
    k = (round(float(x), 4), face)
    if k not in _NEZ:
        v = lin(0, v_de(G.BOUDIN_H, x, "h") + BANDE if face == "h" else v_de(G.BOUDIN_B, x, "b") - BANDE, 301); N = PEAU.normale(np.stack([np.full(301, -float(x)), v], 1)); c = np.r_[0, np.cumsum(np.degrees(np.arccos(np.clip((N[1:] * N[:-1]).sum(1), -1, 1))))] + 2.0 * np.abs(v); n = 21 if face == "h" else 10; _NEZ[k] = np.interp(lin(c[-1], 0, n + 1)[:-1], c, v)
    return _NEZ[k]
'''

MAILLE = '''# ------------------------------------------------------------------ maille des peaux : rangs a fraction de corde constante, colonnes a x constant
COLS_H = (31.7, 34.0, 36.7, 39.9, 43.6, 48.0, 53.0, 59.0, 66.0, 74.0, 83.0, 92.5, 101.5, G.X_JOINT_PEAU, 122.0, 134.0, 145.0, 154.5, 165.0, 176.0, 187.0, 205.0, 214.0, 222.5, 229.2, 231.7, 233.4, 235.0, 236.4)
COLS_B = (31.7, 34.0, 36.7, 39.9, 43.6, 48.0, 53.0, 59.0, 66.0, 74.0, 83.0, 91.5, 100.0, 109.0, 122.0, 134.0, 145.0, 154.5, 165.0, 176.0, 187.0, 205.0, 214.0, 222.5, 229.2, 231.7, 233.4, 235.0, 236.4)
def _rangs(face, loin, x=90.0):
    """fractions de la corde visible (0 : bord cache sous le boudin, 1 : levre) : un rang tous les 32 mm au plus et 2,4 degres dans le quart avant, tous les 64 mm derriere, ou la peau est presque plate ; aucun rang ne longe de pres une decoupe (loin)"""
    f0, f1 = (av_h, G.LEVRE) if face == "h" else (av_b, G.LEVRE_B); P = uv(np.full(1500, x), lin(float(f0(x)), float(f1(x)), 1500), face); N = PEAU.normale(P); s, t = (np.r_[0, np.cumsum(q)] for q in (np.linalg.norm(np.diff(P, axis=0), axis=1), np.degrees(np.arccos(np.clip((N[1:] * N[:-1]).sum(1), -1, 1))))); R, k = [], 0
    while True:
        l = 1.25 if s[k] < .24 * s[-1] else 2.5; j = min(int(np.searchsorted(s, s[k] + l)), int(np.searchsorted(t, t[k] + 2.4)), 1499)
        if s[-1] - s[j] < .6 * l: return np.array([r for r in R if min([9.0] + [abs(r - q) for q in loin]) > .022])
        R.append(j / 1499.0); k = j


RANGS_H, RANGS_B = _rangs("h", (.741, .815, .824)), _rangs("b", (.8745,))      # decoupes : aerofrein (devant, derriere), aileron
def a_rang(r, x, face): f0, f1 = (av_h, G.LEVRE) if face == "h" else (av_b, G.LEVRE_B); return f0(x) + r * (f1(x) - f0(x))


def _dans_la_tole(Q, C, trous, marge=.42):
    """morceaux de la ligne de noeuds Q (carte) qui sont dans la tole. Une ligne qui coupe franchement un bord va jusqu'a lui ; une ligne qui le longe s'arrete avant : pas de triangle en aiguille"""
    B = [C] + list(trous); s = T.longueur(Q, False); n = int(s[-1] / .07) + 2; t = lin(0, s[-1], n); pt_ = lambda z: np.stack([np.interp(z, s, Q[:, i]) for i in (0, 1)], 1); P = pt_(t)
    def dans(P):
        g = T.dedans(P, C)
        for b in trous: g &= ~T.dedans(P, b)
        return g
    di = dans(P); ok = di & (np.min([T.distance(P, b) for b in B], 0) > marge); R = []; pas = t[1]
    if not ok.any(): return R
    for q in np.split(np.arange(n), np.nonzero(np.diff(ok.astype(int)))[0] + 1):
        if not ok[q[0]]: continue
        bouts = []
        for e, k in ((q[0], -1), (q[-1], 1)):
            j = e
            while 0 <= j + k < n and di[j + k] and abs(j + k - e) * pas < 2.4 * marge: j += k
            if 0 <= j + k < n and not di[j + k]:
                a, b = t[j], t[j + k]
                for _ in range(24): m = .5 * (a + b); a, b = (m, b) if dans(pt_(np.array([m])))[0] else (a, m)
                bouts.append(a)
            else: bouts.append(t[e])
        if bouts[1] - bouts[0] > .9: R.append(pt_(np.r_[bouts[0], s[(s > bouts[0] + .8 * marge) & (s < bouts[1] - .8 * marge)], bouts[1]]))
    return R


def grille(C, trous, rangs, cols, face):
    """lignes imposees au maillage d'une peau : rangs d'un bout a l'autre, colonnes du boudin a la levre ; leurs croisements sont des noeuds communs. Au-dela du boudin (x > 231) le bord avant de la tole recule"""
    f = lambda x, a: uv(float(x), float(a), face)[0]; av = lambda x: 99.0 if x < 231 else -139.7 - .53 * (x - 230.7); L = []; Z = {(i, j): f(x, a_rang(r, x, face)) for i, r in enumerate(rangs) for j, x in enumerate(cols) if a_rang(r, x, face) < av(x)}
    for i in range(len(rangs)):
        Q = [Z[i, j] for j in range(len(cols)) if (i, j) in Z]; Q = np.array(Q); d0, d1 = Q[0] - Q[1], Q[-1] - Q[-2]; L += _dans_la_tole(np.vstack([Q[0] + d0 / np.linalg.norm(d0) * 3.0, Q, Q[-1] + d1 / np.linalg.norm(d1) * 6.0]), C, trous)
    for j, x in enumerate(cols):
        Q = np.array([f(x, min(a_rang(-.02, x, face), av(x) + .8))] + [Z[i, j] for i in range(len(rangs)) if (i, j) in Z] + [f(x, a_rang(1.02, x, face))]); L += _dans_la_tole(Q, C, trous)
    return L


def peaux():
    C, tr = contour_extrados(), [ligne(trou_spoiler() + trou_spoiler()[:1], "h", 4.0)[:-1], rond(G.BOUCHON["x"], G.BOUCHON["a"], "h", G.BOUCHON["trou"], 48)]; m = dict(d0=-EPL, maille=(2000.0, 400.0), bord=(6.0, 2.4), dos=False)
    h = coupe_uv(T.tole("AILE_EXTRADOS", PEAU, C, tr, aretes=grille(C, tr, RANGS_H, COLS_H, "h"), **m), G.X_JOINT_PEAU)
    C, tr = contour_intrados(), [ligne(G.OUVERTURE_TRAIN + G.OUVERTURE_TRAIN[:1], "b", 2.5)[:-1]]
    b = coupe_uv(T.tole("AILE_INTRADOS", PEAU, C, tr, aretes=grille(C, tr, RANGS_B, COLS_B, "b"), **m), 109.0)
    sans_rainure(h); sans_rainure(b); chant_noir(h, G.AILERON_H); chant_noir(b, G.AILERON_B0)
    return [dict(p=h, nom="AILE_EXTRADOS", libelle="Peau d'extrados, mastiquée et peinte, avec le logement du spoiler et le trou du bouchon de carburant", ref="[M] plan d'usine, photos 900 à 980", eclate=(0, 12, 0), atlas="W", niv=5, ouvert=1),
            dict(p=b, nom="AILE_INTRADOS", libelle="Peau d'intrados, avec l'ouverture du train et les découpes des rails de volet ; les plaques de visite, à fleur, sont en bandes", ref="[M] RIAT 2019, D-FBNV", eclate=(0, -12, 0), atlas="W", niv=5, ouvert=1)]
'''

PLAQUES = '''PLAQUE_RADAR = int(np.argmin([math.hypot(x - 177.2, a + 153.0) for x, a, d, nv in G.TRAPPES_RONDES]))      # la plaque sous la queue du radar : aucun anneau a cet endroit sur l'aile gauche de N850BN, ou les autres se voient ; elle n'existe que sur l'aile droite


def _corde(x0, a0, x1, a1, face):
    """ligne d'avant en arriere, un point a chaque rang du maillage : la bande suit la peau sans s'en ecarter"""
    R = RANGS_H if face == "h" else RANGS_B; x = lambda a: x0 + (x1 - x0) * (a - a0) / (a1 - a0); A = [a0] + [a for r in R for a in [float(a_rang(r, x0, face))] if a1 + .35 < a < a0 - .35] + [a1]; return uv(np.array([x(a) for a in A]), np.array(A), face)


def _envergure(x0, a0, x1, a1, face):
    """ligne d'un bout a l'autre de l'aile ; plus serree pres du fuselage, ou la peau se tord"""
    X = np.unique(np.r_[x0, [x for x in (COLS_H if face == "h" else COLS_B) if min(x0, x1) + 1 < x < max(x0, x1) - 1], x1]); return uv(X, a0 + (X - x0) * (a1 - a0) / (x1 - x0), face)


# joints et rivets releves sur l'aile demontee de N101NX (700C2, peinture usee, photos redressees a .1 - .6 in pres) ; la voilure du 960 est la meme, mastiquee et peinte : a peine marques [M]
JOINTS_H = [("c", 110.3, -134.22, 110.3, -168.48), ("e", 29.75, -171.9, 110.3, -168.6)]
JOINTS_B = [("c", 108.1, -131.85, 109.83, -166.4), ("c", 81.4, -165.0, 81.4, -172.75), ("e", 33.4, -167.9, 50.35, -166.55), ("e", 29.8, -145.8, 37.2, -145.4)]
RIVETS_H = [("e", 31.0, -169.55, 109.6, -166.3), ("e", 74.0, None, 109.9, None), ("c", 80.55, -135.2, 80.55, -139.2), ("c", 81.45, -135.2, 81.45, -139.2), ("c", 81.0, -155.0, 81.0, -166.2), ("c", 73.0, -135.2, 73.0, -141.0)]
RIVETS_B = [("e", 30.4, -142.8, 78.0, -142.8), ("e", 62.0, -145.1, 80.0, -145.1)]


def tole_peinte():
    """joints de tole, plaques de visite et rangs de rivets, en relief seul : leur couleur est celle de la peinture dessous"""
    f = lambda s, x0, a0, x1, a1, face: _corde(x0, a0, x1, a1, face) if s == "c" else _envergure(x0, a0, x1, a1, face); r1 = float(RANGS_H[int(np.argmin(np.abs(RANGS_H * (float(av_h(90.0)) - float(G.LEVRE(90.0))) - 1.1)))]); L = []      # r1 : le rang du maillage le plus proche de 1,1 in derriere le boudin
    def rg(q, face): s, x0, a0, x1, a1 = q; return f(s, x0, a0 if a0 is not None else float(a_rang(r1, x0, face)), x1, a1 if a1 is not None else float(a_rang(r1, x1, face)), face)
    def plaque(K):
        t = lin(0, 2 * np.pi, 41)[:-1]; c = np.stack([np.cos(t), np.sin(t)], 1); B, S = [], []
        for k in K: x, a, d, nv = G.TRAPPES_RONDES[k]; o = uv(x, a, "b"); B.append((o + c * d / 50.8, "joint_tole", True)); q = lin(0, 2 * np.pi, nv + 1)[:-1] + .13; S.append((o + .87 * d / 50.8 * np.stack([np.cos(q), np.sin(q)], 1), "vis_peinte_8"))
        return B, S
    k = dict(os_="AILE", atlas="H", niv=2, ouvert=1); r = "[M] N101NX, photos redressées ; places à .1 - .6 in près, pas des rivets [E] 28 mm"
    def add(nom, lig, vis, l, e, **o): L.append(dict(p=bandes(nom, lig, vis), nom=nom, libelle=l, ref=r, eclate=(0, e, 0), **k, **o))
    add("TOLE_EXTRADOS", [(rg(q, "h"), "joint_tole", False) for q in JOINTS_H] + [(rg(q, "h"), "rivets_peau_28", False) for q in RIVETS_H], [], "Joints de tôle et rangs de rivets de l'extrados, sous la peinture", 12)
    B, S = plaque([k_ for k_ in range(len(G.TRAPPES_RONDES)) if k_ != PLAQUE_RADAR]); add("TOLE_INTRADOS", B + [(rg(q, "b"), "joint_tole", False) for q in JOINTS_B] + [(rg(q, "b"), "rivets_peau_28", False) for q in RIVETS_B], S, "Bords et vis des plaques de visite, joints de tôle et rivets de l'intrados", -12)
    fin = float(G.LEVRE_B(171.0)) + .12; add("TOLE_INTRADOS_G", [(_corde(171.0, -147.0, 171.0, fin, "b"), "joint_tole", False)], [], "Joint de tôle de l'intrados, derrière la nacelle du radar", -12, cote="g")
    B, S = plaque([PLAQUE_RADAR]); add("TOLE_INTRADOS_D", B + [(_corde(171.0, float(G.BOUDIN_B(171.0)) - .2, 171.0, fin, "b"), "joint_tole", False)], S, "Joint de tôle et plaque de visite de l'intrados droit, là où l'aile gauche porte le radar", -12, cote="d"); return L
'''

RANGS = '''def rangs(x):
    """rangs (v) autour du bord d'attaque a l'abscisse x, du bord d'extrados du boudin (v < 0) a son bord d'intrados (v > 0)"""
    a, b = v_de(G.BOUDIN_H, x, "h") + _S, v_de(G.BOUDIN_B, x, "b") - _S; return np.r_[a, nez(x, "h")[1:], 0.0, nez(x, "b")[::-1][:-1], b[::-1]]
'''

BOUDIN = '''def boudin(nom, x0, x1, coin0=None, coin1=None, pas=12.0, entaille=None, biais=(0.0, 0.0)):
    """caoutchouc colle autour du bord d'attaque entre x0 et x1, lisse et tendu : normales exactes de la surface, 5 degres au plus entre deux faces. coin0, coin1 : (rayon haut, rayon bas) des coins arrondis aux deux bouts. entaille : (xa, xb, va, vb) fenetre de la palette. biais : decalage en x du coin d'extrados de chaque bout"""
    X = np.r_[x0, x0 + .05, x0 + .70, x0 + .84, lin(x0 + 2.0, x1 - 2.0, max(3, int((x1 - x0) / pas) + 1)), x1 - .84, x1 - .70, x1 - .05, x1]
    if entaille: X = np.unique(np.round(np.r_[X[(X < entaille[0] - .5) | (X > entaille[1] + .5)], entaille[0] - .3, entaille[0], entaille[1], entaille[1] + .3], 4))
    n = len(X); Vv = np.array([rangs(x) for x in X]); m = Vv.shape[1]; Xg = np.repeat(X[:, None], m, 1); hr = np.r_[_HB, np.full(m - 8, .038), _HB[::-1]]
    for coin, xb, sens in ((coin0, x0, 1), (coin1, x1, -1)):
        if coin is None: continue
        s = Vv[0 if sens > 0 else -1]; s = s - s[0]; L = s[-1]; rr = np.where(s < L / 2, coin[0], coin[1]); d = np.minimum(s, L - s); e = np.where(d < rr, rr - np.sqrt(np.maximum(rr * rr - (rr - d) ** 2, 0)), 0); k = np.clip(1 - np.abs(X - xb) / (max(coin) * 1.4), 0, 1); Xg = Xg + sens * k[:, None] * e[None]
    for dx, xb in zip(biais, (x0, x1)):
        if dx: Xg = Xg + dx * np.interp(np.abs(X - xb), [.84, 2.0], [1, 0])[:, None] * np.clip((-Vv - 2.2) / (-Vv[:, :1] - 2.2), 0, 1) ** 1.4
    H = np.minimum(np.repeat(hr[None], n, 0), np.interp(np.minimum(np.abs(X - x0), np.abs(X - x1)), [0, .05, .70, .84], [.010, .019, .019, .038])[:, None])
    P = np.stack([-Xg.ravel(), Vv.ravel()], 1); C = PEAU.point(P, H.ravel()).reshape(n, m, 3); D = PEAU.point(P, -.05).reshape(n, m, 3)
    g = np.ones((n - 1, m - 1), bool)
    if entaille: xa, xb, va, vb = entaille; i0, i1 = int(np.argmin(np.abs(X - xa))), int(np.argmin(np.abs(X - xb))); j0, j1 = int(np.argmin(np.abs(Vv[i0] - va))), int(np.argmin(np.abs(Vv[i0] - vb))); g[i0:i1, j0:j1] = False
    p = coque(C, D, g, "degivreur"); N = PEAU.normale(P); return exacte(nom, p, np.concatenate([N, N])[p.places], 3.2)
'''

TOUR = '''def tour_c(xs):
    """la meme grille dans la carte"""
    return np.array([np.concatenate([autour(x, av_h, "h", -1), autour(x, av_b, "b")[1:]]) for x in xs])


def tour_ba(xs, d):
    """grille autour du bord d'attaque, du bord cache de la peau d'extrados a celui d'intrados, a la hauteur d"""
    C = tour_c(xs); return PEAU.point(C.reshape(-1, 2), d).reshape(*C.shape[:2], 3)
'''

BOUDINS = '''def boudins():
    b1, b2, b3 = G.BOUDINS; j = .03; V = rangs(174.0); va, vz = float(V[np.argmin(np.abs(V + 1.15))]), float(V[np.argmin(np.abs(V - 1.75))])
    L = [("AILE_BOUDIN_1", (b1[0], b1[1] - j, (.25, .25), None, 6.6), {}, "", "Boudin de dégivrage intérieur"), ("AILE_BOUDIN_2G", (b2[0] + j, RADAR_G[0]), dict(biais=(0, BIAIS_G)), "g", "Boudin de dégivrage médian gauche, arrêté devant la nacelle du radar"), ("AILE_BOUDIN_3G", (RADAR_G[1], b3[1] - j), dict(biais=(-BIAIS_G, 0)), "g", "Boudin de dégivrage extérieur gauche, après la nacelle du radar"),
         ("AILE_BOUDIN_2D", (b2[0] + j, b2[1] - j), {}, "d", "Boudin de dégivrage médian droit"), ("AILE_BOUDIN_3D", (b3[0] + j, b3[1] - j), dict(entaille=(*ENTAILLE, va, vz)), "d", "Boudin de dégivrage extérieur droit, entaillé pour le détecteur de décrochage")]
    r = [dict(p=boudin(n, *a, **o), nom=n, libelle=l, ref="[M] AOPA 980, N694PB, F-HAHF", eclate=(0, 0, 14), atlas="W", densite=.8, niv=5, ouvert=1, **({"cote": c} if c else {})) for n, a, o, c, l in L]
    r += [dict(p=nappe_peau("AILE_BA_RADAR", tour_c(lin(RADAR_G[0] - .4, RADAR_G[1] + .4, 4)), 0.0, PEINT, (0, 0, 1)), nom="AILE_BA_RADAR", libelle="Bord d'attaque peint sous la nacelle du radar", ref="[P] AOPA 980", eclate=(0, 0, 10), atlas="W", cote="g", ouvert=1),
          dict(p=nappe_peau("AILE_BA_PALETTE", tour_c(lin(ENTAILLE[0] - .3, ENTAILLE[1] + .3, 2)), -.01, PEINT, (0, 0, 1)), nom="AILE_BA_PALETTE", libelle="Bord d'attaque peint sous la platine du détecteur de décrochage", ref="[P] F-HAHF", eclate=(0, 0, 10), atlas="W", cote="d", ouvert=1),
          dict(p=fond_joint(b1[1]), nom="AILE_BOUDIN_FOND", libelle="Fond noir du joint entre les tronçons intérieur et médian du boudin", ref="[M] N694PB", eclate=(0, 0, 11), atlas="W", densite=.4, ouvert=1, niv=1),
          dict(p=fond_joint(b2[1]), nom="AILE_BOUDIN_FOND_D", libelle="Fond noir du joint entre les tronçons médian et extérieur du boudin droit", ref="[M] N694PB", eclate=(0, 0, 11), atlas="W", densite=.4, ouvert=1, niv=1, cote="d")]
    return r + vis_boudin()
'''

KARMAN = '''def joint_karman():
    """mastic peint au fond de la fente de 1 mm entre le bord du karman (x 29,60) et la peau : aucun jour"""
    hb = [autour(X0, av_h, "h", -1)[:-1], autour(X0, av_b, "b")]; ar = [uv(np.full(20, X0), lin(float(G.LEVRE(X0)) + .02, float(av_h(X0)), 20), "h")[:-1], uv(np.full(20, X0), lin(float(av_b(X0)), float(G.LEVRE_B(X0)) + .02, 20), "b")[1:]]; v = np.concatenate([ar[0], hb[0], hb[1], ar[1]])[:, 1]
    return [dict(p=nappe_peau("AILE_JOINT_KARMAN", np.stack([np.stack([np.full(len(v), -x), v], 1) for x in (29.588, 29.66)]), -.047, PEINT, (0, 0, 1)), nom="AILE_JOINT_KARMAN", libelle="Mastic peint entre le karman et la peau de l'aile", ref="[C] DGA 1372", eclate=(-2, 0, 0), atlas="W", densite=.5, ouvert=1)]
'''

change(A + "/pieces_aile_peau.py",
       neufs={"BANDE": NEZ, "v_de": V_DE, "nez": "", "refends": MAILLE, "longe": "", "X_REFENDS": "", "peaux": "", "PLAQUE_RADAR": PLAQUES, "plaques": "", "_disque": "", "_plaques": "", "tete_plate": "", "rangs": RANGS, "boudin": BOUDIN, "tour_ba": TOUR, "boudins": BOUDINS, "joint_karman": KARMAN, "_filet": "", "_seg": "", "LIGNES": ""},
       apres={"nappe": EXACTE},
       textes=[("import cotes_aile as G, tolerie as T\n", "import cotes_aile as G, tolerie as T, rubans as RB\n"),
               ("re[u] = np.arange(len(u)); return ouverte(Piece().ajoute(V[u], [tuple(int(re[i]) for i in f) for f in F], UV, fin))", "re[u] = np.arange(len(u)); p = ouverte(Piece().ajoute(V[u], [tuple(int(re[i]) for i in f) for f in F], UV, fin)); p.places = u; return p"),
               ("# ================================================================== lignes fines peintes : joints de tole mastiques\n", ""),
               ("L = peaux() + bord_train() + levre_spoiler() + plaques() + boudins()", "L = peaux() + bord_train() + levre_spoiler() + tole_peinte() + boudins()")],
       essai=essai)
