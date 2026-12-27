# -*- coding: utf-8 -*-
"""Parois de la cabine, neuves, sur la peau commune de peau.py (S) : de la courbe `montant_arriere` a l'arche de la soute.
Meme interface que pieces_fus_* : DECORS, LIGNES, FEUX, pieces(). Se charge a la place de `pieces_fus_cabine_parois` (voir RETIRE, retire() et cale_meubles() pour les modules voisins).
Une seule regle : chaque panneau est une decoupe de S (K.decoupe), ses voisins suivent la meme courbe ; un jonc noir (K.gorge) ferme chaque joint par derriere.
La geometrie (geo_*) est en numpy seul et rend des listes [(Maille, finition)] ; pieces() en fait des objets Blender."""
import copy, importlib, importlib.util, math, os, sys
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path: sys.path.insert(0, ICI)
import peau as K

DECORS, LIGNES, FEUX = [], [], []
IN = 25.4
CREME, NOIR, GRIS, JONC = "z_sable", "noir_mat", "gris_boitier", "joint_noir"
# reglages de maille : (pas des bords, maille suivant s et a), en mm
PAS, MAILLE = 24.0, (18.0, 66.0)      # serre suivant s, ou S est courbe
LUMINANCE = {"TBM960_LAMPE_CABINE": 220.0}          # cd/m2, a reporter dans LAMPES de exporter_fus.py (il ecrit 4000 ; cahier : 150 a 300)
RETOMBEE = 7.0                                      # chant des panneaux : plus profond que le jonc noir (3 mm), il en cache les bords
E_VITRE = -13.0                                     # face de la vitre teintee sous S, constante : plus jamais en saillie (F1 et R1 sortaient de 2 a 5 mm)
N_ROND, N_BUSE = 92, 36                             # ronds du plafond : 3,9 degres entre deux segments sur chaque contour vu (cahier : moins de 4) ; petite buse orientable, 31 mm : 10 degres, fleche de 0,06 mm
R_BOUCHE, R_ANNEAU = 1.70, 1.93                     # aerateur ; anneau de lumiere autour : 98 mm hors tout [M] N960MR
BOUCHES = [(7.25, -184.4), (7.1, -217.2)]           # [M] REFERENCES.md
R_COURONNE = 1.05 + .3 / IN                         # plaque du bouton de fermeture de la porte (PC_COURONNE_CABINE), affleurante dans son trou
A_ARCHE_G = -239.6                                  # a gauche, le bout de la garniture passe sous la naissance du jonc de l'arche (a -239,15)
A_FOND = -268.0                                     # le panneau central file au-dessus de la soute, comme avant
HUBLOTS = ("F1", "F2", "R1", "R3", "R4")

# pieces des autres modules que celles-ci remplacent
RETIRE = {
    "cabine_parois": ["CABINE_GARNI_HAUT_G", "CABINE_GARNI_HAUT_D", "CABINE_PLAFOND", "CABINE_ARCHE", "CABINE_BOUCHES_AIR", "CABINE_PLAFONNIERS", "CABINE_TRAPPES_OXYGENE"],
    "vitrage": ["VITRE_HUBLOT_CADRE_FUS", "VITRE_HUBLOT_CADRE_R2"] + ["VITRE_HUBLOT_" + h for h in HUBLOTS + ("R2",)] + ["ISSUE_GARNITURE", "ISSUE_REBORD", "ISSUE_REBORD_CUIR", "ISSUE_CADRE"],
    "cabine_meubles": ["CABINE_MUR_BAS_G", "CABINE_MUR_BAS_D", "CABINE_PLINTHE", "CABINE_DOUBLURE", "CABINE_TABLETTES"],
}
RETIRE_DECORS = {"vitrage": ["issue_sortie"], "cabine_parois": ["cab_haut_parleur"]}      # les autres etiquettes partent avec leur piece


def retire(module, pieces_, decors=None):
    """pieces d'un module voisin, sans celles que ce module remplace ; decors (sa liste DECORS) est nettoyee sur place"""
    n = set(RETIRE.get(module, ()))
    if decors is not None: decors[:] = [d for d in decors if d["sur"] not in n and d["nom"] not in RETIRE_DECORS.get(module, ())]
    return [d for d in pieces_ if d["nom"] not in n]


# ================================================================== outils
def _u(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def grille(G, fin, ferme=True, vers=None, normales=None, dehors=None):
    """nappe d'une grille de points (rangs, m, 3) ; ferme : la derniere colonne rejoint la premiere (colonne doublee pour l'UV) ; vers : point que regarde la face vue ; dehors : point auquel elle tourne le dos"""
    G = np.asarray(G, float); T = np.concatenate([G, G[:, :1]], 1) if ferme else G; r, m, _ = T.shape
    du = np.gradient(T, axis=1); dv = np.gradient(T, axis=0) if r > 2 else np.broadcast_to(T[-1] - T[0], T.shape)
    if ferme: d = (G[:, 1] - G[:, -1]) / 2; du[:, 0] = d; du[:, -1] = d
    N = _u(np.cross(du, dv)) if normales is None else (np.concatenate([normales, normales[:, :1]], 1) if ferme else normales)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T[0], axis=0), axis=1))] * IN; t = np.concatenate([np.zeros((1, m)), np.cumsum(np.linalg.norm(np.diff(T, axis=0), axis=2), 0)]) * IN
    X, NN = T.reshape(-1, 3), N.reshape(-1, 3); U = np.stack([np.broadcast_to(s, (r, m)), t], 2).reshape(-1, 2); i, j = np.meshgrid(np.arange(r - 1), np.arange(m - 1), indexing="ij"); a = (i * m + j).ravel(); F = np.stack([a, a + 1, a + m + 1, a + m], 1)
    g = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]])
    if vers is not None and normales is None and ((np.asarray(vers, float) - X) * NN).sum() < 0: NN = -NN
    if dehors is not None and ((X - np.asarray(dehors, float)) * NN).sum() < 0: NN = -NN
    if (g * NN[F].sum(1)).sum() < 0: F = F[:, ::-1]; U = U * [-1, 1]
    return [(K.Maille(X, NN, F, U), fin)]


def _bouts_arche(p):
    """les deux bouts de l'arche suivent les joints du plafond, a 1 mm de leur axe : ils en restaient a 2,4 a 6,6 mm, d'ou un coin noir qui s'ouvrait vers l'arriere"""
    q, e = K.vers_carte(p.v)
    for x, c in (("plafond_g", 1), ("plafond_d", -1)):
        g = (q[:, 0] * c > 8.0) & (q[:, 0] * c < 10.3); a = q[g, 1]; d = K.C(x); i = np.argsort(d.q[:, 1]); q[g, 0] = np.interp(a, d.q[i, 1], d.q[i, 0]) + c * 1.0 / IN; p.v[g] = K.point(q[g], e[g])
    return p


def uv_justes(p):
    """geo.Piece aux UV rendues a l'echelle (K.detend), faces et normales inchangees : le grain garde sa taille partout"""
    d = {}; F = []
    for f, u in zip(p.f, p.uv): F.append([d.setdefault((int(i), round(float(a), 4), round(float(b), 4)), len(d)) for i, (a, b) in zip(f, u)])
    k = list(d); V = np.asarray(p.v, float)[[x[0] for x in k]]; U = np.array([x[1:] for x in k]) * IN; Q = np.array([q[:4] + [-1] * (4 - len(q)) for q in F]); assert max(map(len, F)) <= 4
    U = K.detend(K.Maille(V, np.zeros_like(V) + [0, 0, 1.0], Q, U)).UV / IN; p.uv = [[tuple(U[i]) for i in q] for q in F]; return p


def tri(L): return sum(m.nb for m, _ in L)


ANGLE, CORDE, MINI, PENTE = 3.85, .09, 1.2, 1.0         # contours : degres et fleche (mm) au plus entre deux points, plus petit segment (mm), grossissement du pas en sortant d'un arrondi
_sta = {}
def stations(c, pas=None, angle=None, corde=CORDE):
    """abscisses (mm) le long d'une courbe : memes limites que Courbe.stations (4 degres, 0,1 mm), mais le pas regrandit des la sortie d'un arrondi. L'original resserre toute la longueur `pas` autour de chaque coin : 725 points au lieu de 430 sur une garniture haute"""
    pas = PAS if pas is None else pas; angle = angle or (2.5 if c.nom in ("F1", "R1") else ANGLE); k_ = (id(c), pas, angle, corde)
    if k_ in _sta: return _sta[k_][1]
    L = c.longueur_mm; n = max(24, int(L / .5)); x = np.linspace(0, L, n + 1); P = c.p(x); i = np.arange(n + 1); h = 3
    av, ar = ((i + h) % n, (i - h) % n) if c.ferme else (np.minimum(i + h, n), np.maximum(i - h, 0)); u, v = P[av] - P[i], P[i] - P[ar]; lu, lv = np.linalg.norm(u, axis=1), np.linalg.norm(v, axis=1); k = np.arccos(np.clip((u * v).sum(1) / np.maximum(lu * lv, 1e-12), -1, 1)) / np.maximum((lu + lv) / 2 * IN, 1e-6); k[(lu < 1e-9) | (lv < 1e-9)] = 0
    k = np.convolve(np.r_[k[-6:-1], k, k[1:6]] if c.ferme else np.pad(k, 5, mode="edge"), np.ones(11) / 11, "valid"); d = np.maximum(np.minimum(np.minimum(pas, math.radians(angle) / np.maximum(k, 1e-9)), np.sqrt(8 * corde / np.maximum(k, 1e-9))), MINI)
    D, X = (np.r_[d[:-1], d[:-1], d], np.r_[x[:-1] - L, x[:-1], x + L]) if c.ferme else (d, x); D = np.minimum.accumulate(D - PENTE * X) + PENTE * X; D = (np.minimum.accumulate((D + PENTE * X)[::-1])[::-1]) - PENTE * X; d = D[n:2 * n + 1] if c.ferme else D
    y = np.r_[0, np.cumsum((1 / d[1:] + 1 / d[:-1]) / 2 * np.diff(x))]; m = max(4, int(math.ceil(y[-1] - 1e-6))); s = np.interp(np.linspace(0, y[-1], m + 1), y, x); s = s[:-1] if c.ferme else s; _sta[k_] = (c, s); return s


def souple(c, *limites):
    """la meme courbe, dont panneau() et balayage() prennent les points de stations()"""
    c0 = K.C(c); c = copy.copy(c0); c.stations = lambda p=None, *a, **k: stations(c0, *(limites or (PAS if p is None else p,))); return c


def panneau(ext, trous=(), **k): return K.panneau(souple(ext), [souple(t) for t in trous], **k)


def chambres(L):
    """ecarte les UV des morceaux d'une meme piece : jamais deux morceaux l'un sur l'autre"""
    x = 0.0; R = []
    for m, f in L:
        u = m.UV - m.UV.min(0) + [x, 0]; x = u[:, 0].max() + 30.0; R.append((K.Maille(m.V, m.N, m.F, u, m.T), f))
    return R


def jonc(courbe, jeu=1.5, sous=5.0, pas=60.0, l=None, prof=3.0):
    """joint noir au fond d'un jeu fixe (comme K.gorge, a trois points de large) : 3 mm sous S au milieu, ses bords caches sous les deux panneaux"""
    w = jeu / 2 + sous; c = K.C(courbe) if isinstance(courbe, str) else courbe; return (K.balayage(c, [(-w, -prof - 1.6), (0, -prof), (w, -prof - 1.6)], pas, vive=80, l=stations(c, pas, 8.0, .3) if l is None else l), JONC)          # ses bords sont caches sous les panneaux : ce sont eux qui dessinent le joint


def pose(q, e=0.0, haut=(0, 0, 1)):
    """repere 4 x 4 sur S : origine a e mm devant, Z vers la cabine, X selon haut"""
    q = np.atleast_2d(np.asarray(q, float)); P = K.point(q, e)[0]; n = _u(K.normale(q)[0]); x = np.asarray(haut, float); x = _u(x - n * (x @ n)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(n, x), n, P; return M


def q_toit(x, a): return np.array([[float(np.atleast_2d(K.dessus(np.array([float(x)]), np.array([float(a)])))[0, 0]), float(a)]])
def q_flanc(y, a, c): return np.array([[float(np.atleast_2d(K.flanc(np.array([float(y)]), np.array([float(a)]), c))[0, 0]), float(a)]])
def _etiq(nom, sur, M, l, h, lib, ref, forme="rect", **k): DECORS.append(dict(nom=nom, sur=sur, o=tuple(map(float, M[:3, 3])), n=tuple(map(float, M[:3, 2])), x=tuple(map(float, M[:3, 0])), l=l, h=h, forme=forme, libelle=lib, ref=ref, **k))


def rond(q, r_mm, n=360):
    """cercle de rayon r_mm pose sur S, en courbe de carte"""
    M = pose(q); t = np.linspace(0, 2 * np.pi, n, endpoint=False); P = M[:3, 3] + r_mm / IN * (np.cos(t)[:, None] * M[:3, 0] + np.sin(t)[:, None] * M[:3, 1]); return K.Courbe(K.vers_carte(P)[0], True)


# ================================================================== decoupes
_memo = {}
def une(f):
    def g(*a):
        if (f.__name__, a) not in _memo: _memo[(f.__name__, a)] = f(*a)
        return _memo[(f.__name__, a)]
    return g


@une
def bord_porte_cabine():
    """bord de la garniture le long de la porte de cabine. En haut : la courbe `porte_cabine` elle-meme, a 2 mm (la garniture de la porte s'arrete a 2 a 4 mm de l'autre cote : vrai joint affleurant).
    Devant et derriere : sous le collet de l'encadrement existant (PC_HABILLAGE_*), dont l'aile couvre 70 a 73 mm au-dela de la courbe."""
    c = K.C("porte_cabine"); l = c.stations(8.0); q = c.a(l); x = np.clip((np.abs(q[:, 0]) - 14.0) / 3.2, 0, 1); o = 1.25 + 64.75 * x * x * (3 - 2 * x); return K.Courbe(q + c.normale(l) * (o / IN)[:, None], True)


def _polygone(P, R, n=60):
    """polygone (x, a) a coins arrondis de rayon R (pouces)"""
    P = np.asarray(P, float); L = []
    for i, r in enumerate(R):
        a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]; u, v = _u(a - b), _u(c - b); w = math.acos(np.clip(u @ v, -1, 1)); d = r / math.tan(w / 2); o = b + _u(u + v) * r / math.sin(w / 2); p, q = b + u * d - o, b + v * d - o
        t = math.acos(np.clip(p @ q / r / r, -1, 1)); L += [o + (p * math.sin(t * (1 - s)) + q * math.sin(t * s)) / math.sin(t) for s in np.linspace(0, 1, n)]
    return np.array(L)


@une
def trappe(c):
    """contour d'une trappe de masques, releve sur p17, porte sur S"""
    P, R = (([(11.9, -186.0), (16.35, -185.2), (16.5, -194.2), (12.0, -194.7)], [1.0, 1.1, .9, .7]), ([(-16.25, -211.9), (-11.9, -211.4), (-11.55, -218.9), (-16.05, -219.6)], [1.0, .55, .55, 1.0]))[0 if c > 0 else 1]
    L = _polygone(P, R); return K.Courbe(np.array([q_toit(x, a)[0] for x, a in L]), True)


@une
def boite_masque(c):
    """trou de la petite boite du tuyau de masque : le tour de sa collerette (SIE_023), a 1 mm. Mesure sur le poste monte ; la courbe commune `boite_masque` tombe 68 mm plus bas, a cote de la boite (COURBES_A_VOIR.md)"""
    P = np.array([(18.787, -158.157), (18.603, -161.556), (22.034, -160.838), (22.219, -157.434)]); return K.Courbe(_polygone(P * [c, 1], [.65] * 4), True).decale(1.0)


@une
def haut(c):
    """(contour, trous) de la garniture haute d'un cote"""
    ext, tr = K.decoupe("cabine_haut_" + ("g" if c > 0 else "d")); tr = [t for t in tr if not t.nom.startswith("boite_masque")] + [boite_masque(c)]
    if c > 0:
        ext = K.contour([("montant_arriere_g", (15, -151.6)), ("masque_g", (23, -154.2)), ("montant_arriere_g", (30, -151.6)), ("ceinture_g", (42, -170)), (bord_porte_cabine(), (12.9, -218)), K.ligne([(4, A_ARCHE_G), (9, A_ARCHE_G), (15, A_ARCHE_G), (22, A_ARCHE_G)]), ("plafond_g", (10, -170))], (30, -172), 1.5, 5.0)
        tr = list(tr) + [rond(q_flanc(15.80, -192.10, 1), R_COURONNE * IN)]
    return ext, list(tr) + [trappe(c).decale(.75)]


# ================================================================== garnitures hautes, plafond
def geo_haut(c):
    ext, tr = haut(c); ra = dict(pas_mm=PAS, maille_mm=MAILLE, garde_mm=0.0, n_arc=1, bord_mm=1.5, retombee_mm=RETOMBEE)
    return [(panneau(ext, tr, bord_trous_mm=0.0, retombee_trous_mm=0.0, **ra), CREME)]


def geo_trappe(c):
    t = trappe(c); return [(panneau(t.decale(-.75), (), bord_mm=1.0, retombee_mm=5.0, garde_mm=0.0, n_arc=1, pas_mm=PAS, maille_mm=(60, 110)), CREME), (K.balayage(t, sorted([(x * (1 if t.proche(t.q.mean(0)[None])[1][0] < 0 else -1), e) for x, e in ((-5.5, -3.4), (0, -1.6), (5.5, -.6))]), vive=80, l=stations(t, 40.0, 8.0, .3)), JONC)]          # la garniture n'a pas de chant ici : le jonc remonte sous elle, sinon on voyait dehors en rasant


@une
def contour_plafond(): return K.contour(["plafond_g", K.ligne([(-20, A_FOND + .3), (0, A_FOND + .3), (20, A_FOND + .3)]), "plafond_d", "joint_plafond"], (0, -200), 1.5, 4.0)


def geo_plafond():
    return [(panneau(contour_plafond(), (), bord_mm=1.5, retombee_mm=RETOMBEE, garde_mm=0.0, n_arc=1, pas_mm=40.0, maille_mm=(24.0, 130.0)), CREME)]


def morceau(nom, a0, a1):
    """portion d'une courbe ouverte comprise entre deux abscisses de l'avion"""
    c = K.C(nom); l = np.linspace(0, c.longueur_mm, 2000); a = c.a(l)[:, 1]; g = l[(a <= max(a0, a1)) & (a >= min(a0, a1))]; return c.portion(g[0], g[-1])


def pan(s0, s1, a0, a1, e, fin=NOIR):
    """petit fond pose dans la carte, a e mm de S"""
    S_, A_ = np.meshgrid(np.linspace(s0, s1, max(2, int(abs(s1 - s0) / 3) + 1)), np.linspace(a0, a1, 3), indexing="ij"); Q = np.stack([S_.ravel(), A_.ravel()], 1); return grille(K.point(Q, e).reshape(*S_.shape, 3), fin, False, vers=[0, 5, (a0 + a1) / 2])


def cuve(c, e0, t, fond=-53.5, lim=(40.0, 12.0, .5)):
    """creux noir ferme sous l'ouverture c : paroi a t mm en dehors d'elle, de la hauteur e0 au fond (la tole passe a 57 mm au moins)"""
    l = stations(c, *lim); q = c.a(l) + c.normale(l) * (t / IN) * (1 if c.proche(c.q.mean(0)[None])[1][0] < 0 else -1); m = len(q); o = q.mean(0)[None]; P = np.r_[K.point(q, fond), K.point(o, fond)]; N = K.normale(np.r_[q, o]); F = np.array([(i, (i + 1) % m, m, -1) for i in range(m)])
    if np.cross(P[1] - P[0], P[m] - P[0]) @ N[0] < 0: F = F[:, [1, 0, 2, 3]]
    return grille(np.stack([K.point(q, e0), K.point(q, fond)]), NOIR, vers=K.point(o, fond / 2)[0]) + [(K.Maille(P, N, F, np.r_[q, o] * IN), NOIR)]


def geo_joints():
    """jonc noir au fond de chaque joint fixe, et retour ferme contre le montant arriere : une joue noire, de S a la tole, sur toute la hauteur"""
    L = []; g = lambda c: L.append(jonc(c))
    for x in ("g", "d"):
        k = 1 if x == "g" else -1; L += cuve(boite_masque(k), 0.0, .5, lim=(40.0, 3.6, .1)) + cuve(K.C("masque_" + x), -7.6, 2.5)          # boite du tuyau et grande coupe du masque : creux noirs et fermes derriere les cuvettes du poste
        c = K.C("masque_" + x); L.append((K.balayage(c, sorted([(t * (1 if c.proche(c.q.mean(0)[None])[1][0] < 0 else -1), e) for t, e in ((-2.5, -3.6), (0, -3.0), (6.5, -4.6))]), vive=80, l=stations(c, 30.0, 8.0, .3)), JONC))          # cache par la collerette du masque
        m = K.C("montant_arriere_" + x); b = np.array([K.C("masque_" + x).q[:, 0].min(), K.C("masque_" + x).q[:, 0].max()]); q = m.q; e = 2.5 / IN; dl = np.linspace(0, m.longueur_mm, 6000); sq = m.a(dl)[:, 0]          # le joint et la joue s'arretent de part et d'autre de la coupe
        for z in (sq < b[0], sq > b[1]): jj = dl[z]; g(m.portion(jj.min(), jj.max()))
        for z in (sq < b[0] - e, sq > b[1] + e):
            jj = dl[z]; p = m.portion(jj.min(), jj.max()); q = p.a(stations(p, 45.0)); D = K.epaisseur(q); G = np.stack([K.point(q, -4.0), np.array([K.point(q[i:i + 1], -(D[i] - 4.0))[0] for i in range(len(q))])]); L += grille(G, NOIR, False, vers=[0, 8, -91.6])          # joue vue du poste seulement
        g(morceau("plafond_" + x, -151.6, A_FOND + .5)); g(morceau("ceinture_" + x, -151.6, -196.5 if x == "g" else -173.5))
    g(morceau("ceinture_d", -191.6, -242.4)); g(K.C("joint_plafond"))
    c = K.C("porte_cabine"); l = c.stations(40.0, 7.0, .35); _x, _a = c.a(l).T; h = np.flatnonzero(np.abs(_x) < np.where(_a > -203, 13.05, 15.5)); i = int(np.flatnonzero(np.diff(h) > 1)[0]) + 1 if (np.diff(h) > 1).any() else 0; h = np.r_[h[i:], h[:i]]; o = K.Courbe(c.a(l[h]), False)          # joint du haut de la porte de cabine : a l'avant il s'arrete avant l'arrondi, ou il passait devant la garniture de la porte (26/12) ; rien sous la garniture de la porte, qui s'ouvre vers le dehors
    t = 1.0 if c.proche(o.a([o.longueur_mm / 2]) + o.normale([o.longueur_mm / 2]) * .2)[1][0] > 0 else -1.0; L.append((K.balayage(o, sorted([(-1.5 * t, -5.5), (0, -4.2), (7.0 * t, -5.0)]), 40.0, vive=80), JONC))
    L += pan(41.0, 66.5, -240.6, -238.3, -9.0) + pan(66.0, 71.0, -243.4, -239.6, -8.0)          # derriere la porte de cabine : fond sombre entre le cuir et l'encadrement existant, et au pied
    L += _tour(pose(q_flanc(15.80, -192.10, 1), -2.2), [(1.20, 0), (.80, 0)], N_ROND, JONC)          # sous la plaque du bouton de fermeture
    G = _baie_issue()[0]; a = G[2][0]; c = K.Courbe(np.array([q_flanc(y, a, -1)[0] for y in np.linspace(5.6, 8.6, 9)]), False); L.append((K.balayage(c, [(-12, -11.0), (0, -10.0), (12, -11.0)], vive=80, l=stations(c, 40.0)), NOIR))      # derriere la couture qui descend de l'arrondi de l'issue
    L.append(jonc("issue", 4.0)); return L


# ================================================================== hublots
@une
def vitre(h):
    """bord de la vitre teintee, station par station le long de la courbe du hublot : 23 mm d'ebrasement partout, moins en haut de F1 et de R1 ou la courbe se resserre"""
    c = K.C(h); l = stations(c); q, n = c.a(l), c.normale(l); g = K.verre(h).proche(q)[1]; o = -5.0 + np.clip(g - 2.0, 0, 31) * 15.0 / 31.0; r = q - n * ((g - o) / IN)[:, None]
    return l, q, n, r


def geo_hublot(h, rangs=5):
    """de la garniture a la glace : ebrasement clair tangent a S, cordon noir, gradins sombres"""
    l, q, n, r = vitre(h); P0, N0 = K.point(q), K.normale(q); P1 = K.point(r, E_VITRE); N1 = K.normale(r); W = _u(P1 - P0); W0 = _u(W - (W * N0).sum(1)[:, None] * N0); W1 = _u(.35 * _u(W - (W * N1).sum(1)[:, None] * N1) - N1); d = np.linalg.norm(P1 - P0, axis=1)[:, None]
    t = np.linspace(0, 1, rangs + 1)[:, None, None]; H = (1 + 2 * t) * (1 - t) ** 2 * P0 + t * (1 - t) ** 2 * d * 1.15 * W0 + t * t * (3 - 2 * t) * P1 + t * t * (t - 1) * d * .9 * W1
    dv = ((6 * t * t - 6 * t) * P0 + (3 * t * t - 4 * t + 1) * d * 1.15 * W0 + (6 * t - 6 * t * t) * P1 + (3 * t * t - 2 * t) * d * .9 * W1); du = np.roll(H, -1, 1) - np.roll(H, 1, 1); N = _u(np.cross(du, dv)); N *= np.sign((N[0] * N0).sum()); N[0] = N0
    L = [(K.detend(m), f) for m, f in grille(H, CREME, normales=N)]          # le tour interieur est plus court : sans cela le grain y serre de 15 %
    c = K.Courbe(r, True); w = c.normale(c.proche(r)[0]) / IN; anneau = lambda t_, e: K.point(r - w * t_, E_VITRE + e)
    pr = [(-1.0, -1.5), (1.5, 1.0), (3.8, -2.0)]; L += grille(np.stack([anneau(a, b) for a, b in pr]), JONC, vers=K.point(r.mean(0)[None], 120)[0])
    v = K.verre(h); kv = v.proche(r)[0]; b, nb = v.a(kv), v.normale(kv) / IN; o = K.point(r.mean(0)[None], 0)[0]
    L += grille(np.stack([K.point(r, E_VITRE - 1.8), K.exterieur(b - nb * 1.0, 10.5)]), GRIS, vers=o); return L


def geo_vitre(h):
    """les deux faces de la vitre teintee, 2,5 mm"""
    r = vitre(h)[3]; c = K.Courbe(r, True).decale(-2.0); c = souple(c, 40.0, 9.0, .4); f = lambda e: K.panneau(c, (), bord_mm=0.0, retombee_mm=0.0, garde_mm=0.0, pas_mm=30.0, maille_mm=(80.0, 110.0), e_mm=E_VITRE + e, tendre=False); return [(f(-1.2), "vitre_cabine"), (f(-3.7).retourne(), "vitre_cabine")]


def geo_pave(h):
    """patte noire du reglage de teinte, en bas de la vitre : 98 x 59 mm, haut arrondi [M]"""
    r = vitre(h)[3]; c = 1 if h[0] == "F" else -1; P = K.point(r, E_VITRE); i = int(np.argmin(P[:, 1])); a0 = r[:, 1].mean(); g = np.abs(r[:, 1] - a0) < 2.0; b = P[g & (P[:, 1] < P[:, 1].mean())]; y0 = b[:, 1].mean() + 3.0 / IN; qb = q_flanc(y0, a0, c); M = pose(qb, E_VITRE - .8); v = M[:3, 1] * (1 if M[1, 1] > 0 else -1)
    t = np.linspace(0, math.pi / 2, 24); X = [(49.0, 0)] + [(29.0 + 18 * math.cos(x), 38 + 18 * math.sin(x)) for x in t] + [(-29.0 - 18 * math.sin(x), 38 + 18 * math.cos(x)) for x in t] + [(-49.0, 0)]
    X = np.array(X) / IN; Q = K.vers_carte(M[:3, 3] + X[:, :1] * M[:3, 0] + X[:, 1:] * v)[0]; m = len(Q); f = np.r_[Q, Q.mean(0)[None]]; V, N = K.point(f, E_VITRE - .8), K.normale(f); u = np.r_[X, X.mean(0)[None]] * IN; F = np.array([(i, (i + 1) % m, m, -1) for i in range(m)])
    if np.cross(V[1] - V[0], V[m] - V[0]) @ N[0] < 0: F = F[:, [1, 0, 2, 3]]
    return [(K.Maille(V, N, F, u), "ecran")], qb, v


# ================================================================== issue de secours, cote cabine
@une
def loge():
    """logement de la poignee interieure, sous son cache (cotes de pieces_fus_vitrage.LOGE), porte sur S"""
    V = _vitrage(); P = _polygone(np.array(V.LOGE) + [0, V.A_P], [.35, .35, .8, .8]); return K.Courbe(K.vers_carte(np.asarray(V.KI.point(P, -2.6)))[0], True)


def geo_issue():          # contour() recule encore de 0,75 mm : 1,25 + 0,75 = 2 mm, la moitie du jeu de 4 mm
    """panneau mobile : garniture claire jusqu'a la ceinture ; bords roules et chant court, pour glisser vers le toit en se levant ; dos leger, vu du dehors quand l'issue est deposee"""
    d = K.bord("issue", "dedans", 2.5); h = K.contour([(d, (-15, -182)), ("ceinture_d", (-42, -182))], (-30, -182), 1.5, 3.0); ra = dict(bord_mm=1.5, garde_mm=0.0, n_arc=1, pas_mm=PAS, maille_mm=MAILLE); m = panneau(h, [K.C("R2"), loge()], retombee_mm=4.0, bord_trous_mm=0.0, retombee_trous_mm=0.0, **ra)
    dos = panneau(h.decale(-1.0), [K.C("R2").decale(2.0), loge().decale(1.0)], bord_mm=0.0, retombee_mm=0.0, garde_mm=0.0, pas_mm=45.0, maille_mm=(120, 200), e_mm=-4.0, tendre=False).retourne()
    lo = loge(); return [(m, CREME), (dos, CREME), (K.balayage(lo, [(-.02, -8.0), (0, 0)], l=stations(lo), retourne=False), CREME)]


def geo_issue_cuir(cuir):
    d = K.bord("issue", "dedans", 2.5); b = K.contour([(d, (-45, -182)), ("ceinture_d", (-42, -182))], (-43.7, -182), 1.5, 6.0); m = panneau(b, (), bord_mm=3.0, retombee_mm=6.0, garde_mm=0.0, n_arc=2, pas_mm=PAS, maille_mm=(60, 95)); return [(m, cuir), jonc(morceau("ceinture_d", -172.9, -192.2))]


# ================================================================== lumieres
def geo_lumieres():
    """bandeau de lumiere sur chaque joint du panneau central, anneaux autour des aerateurs"""
    L = []
    for x in ("g", "d"): c = morceau("plafond_" + x, -173.0, -238.6); L.append((K.balayage(c, [(-3.6, -1.0), (-2.6, .8), (0, 1.35), (2.6, .8), (3.6, -1.0)], 120.0, vive=80, bouts=True), "eclairage"))
    for x, a in BOUCHES:
        for s in (1, -1): L += _anneau_feu(pose(q_toit(s * x, a)))
    for s in (1, -1): L += _lentille(pose(q_toit(s * 6.77, -165.3), 2.6), [(1.27, -.05), (1.15, .035), (0, .055)], "eclairage")          # diffuseurs des deux plafonniers ronds du plafond du poste (SUP_028, SUP_029)
    return L


def _anneau_feu(M):
    """anneau de lumiere autour d'un aerateur : de sa collerette a la garniture, qu'il touche partout (son bord exterieur suit S, 0,3 mm dessous)"""
    P = _cercle(M, R_BOUCHE, .07, N_ROND), K.point(K.vers_carte(_cercle(M, R_ANNEAU, 0, N_ROND))[0], -.3); return grille(np.stack(P), "eclairage", vers=M[:3, 3] + M[:3, 2] * 200)


def bouche(M, r, fond=.06):
    """aerateur orientable, meme dessin que pieces_fus_cabine.bouche_air (anneau brosse, cuvette noire, buse inclinee a volet), sans les faces cachees derriere la garniture ; contours vus a N_ROND points, fond de cuvette a la moitie"""
    c, s, u, v = (g(math.radians(k)) for k in (11, 8) for g in (math.cos, math.sin)); B = M @ np.array([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]]) @ np.array([[u, 0, v, 0], [0, 1, 0, 0], [-v, 0, u, 0], [0, 0, 0, 1]]); a = "anodise_gris"; t = lambda pr: _tour(B, [(k * r, z) for k, z in pr], N_BUSE, a)
    L = _tour(M, [(r, fond), (r * .94, .15), (r * .76, .16)], N_ROND, "alu_brosse") + _lentille(M, [(r * .76, .16), (r * .72, .03), (0, .03)], "noir_satin", vive=True)
    L += t([(.36, .02), (.36, .30)]) + t([(.36, .30), (.33, .38), (.27, .38)]) + t([(.27, .38), (.25, .15)]) + _lentille(B, [(r * .25, .15), (0, .15)], "noir_mat", n=N_BUSE)
    return L + _barre(B, r * .26, .045, .12, .34, a)


def _cercle(M, r, z, n):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)[:, None]; return M[:3, 3] + r * (np.cos(t) * M[:3, 0] + np.sin(t) * M[:3, 1]) + z * M[:3, 2]


def _lentille(M, pr, fin, n=None, vive=False):
    """disque ferme : pr = [(rayon, z)..., (0, z)]. A trois termes, la couronne passe de n points au bord a n/2 a l'interieur : le contour vu reste rond sans payer le milieu. vive : arete franche entre la couronne et le fond"""
    n = n or N_ROND; w = M[:3, 2]; L = []; k = n if len(pr) == 2 else n // 2; zc = pr[-1][1]; (r1, z1) = pr[-2]; C = _cercle(M, r1, z1, k); o = M[:3, 3] + zc * w; plan = lambda P: np.stack([(P - M[:3, 3]) @ M[:3, 0], (P - M[:3, 3]) @ M[:3, 1]], 1) * IN
    ec = lambda P, dr, dz: _u((lambda q: (q @ np.eye(3)) - (q @ w)[:, None] * w)(P - M[:3, 3]) / np.maximum(np.linalg.norm(P - M[:3, 3], axis=1), 1e-9)[:, None] * dz + w * dr)          # normale d'un cone : dz vers le dehors, dr vers la cabine
    V = np.r_[C, o[None]]; N = np.r_[ec(C, r1, zc - z1) if r1 else C, w[None]]; F = np.array([(i, (i + 1) % k, k, -1) for i in range(k)])
    L.append((K.Maille(V, N, F, plan(V)), fin))
    if len(pr) == 3:
        r0, z0 = pr[0]; A = _cercle(M, r0, z0, n); dr, dz = r0 - r1, z1 - z0; Ni = ec(C, dr, dz); Ni = Ni if vive else _u(Ni + N[:k]); V = np.r_[A, C]; F = [f for i in range(k) for f in ((2 * i, 2 * i + 1, n + i, -1), (2 * i + 1, n + (i + 1) % k, n + i, -1), (2 * i + 1, (2 * i + 2) % n, n + (i + 1) % k, -1))]
        U = plan(V); U = U / np.maximum(np.linalg.norm(U, axis=1), 1e-9)[:, None] * np.r_[np.full(n, r1 * IN + math.hypot(dr, dz) * IN), np.full(k, r1 * IN)][:, None]; L.append((K.Maille(V, np.r_[ec(A, dr, dz), Ni], np.array(F), U), fin))
    return L


def _barre(M, x, y, z0, z1, fin):
    """petit volet : quatre flancs et un dessus, demi-cotes x et y"""
    P = lambda *q: M[:3, 3] + np.array(q, float) @ M[:3, :3].T; c = [(-x, -y), (x, -y), (x, y), (-x, y)]; L = [P(*[(*q, z1) for q in c])] + [P((*c[i], z0), (*c[(i + 1) % 4], z0), (*c[(i + 1) % 4], z1), (*c[i], z1)) for i in range(4)]; R = []
    for Q in L: n = _u(np.cross(Q[1] - Q[0], Q[2] - Q[0])); e = _u(Q[1] - Q[0]); R.append((K.Maille(Q, np.tile(n, (4, 1)), np.array([(0, 1, 2, 3)]), np.stack([(Q - Q[0]) @ e, (Q - Q[0]) @ np.cross(n, e)], 1) * IN), fin))
    return R


def _tour(M, pr, n, fin):
    """solide de revolution leger : pr = [(rayon, z)...] du dehors ou du dedans, face vue vers +Z"""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); G = np.array([[M[:3, 3] + r * (math.cos(x) * M[:3, 0] + math.sin(x) * M[:3, 1]) + z * M[:3, 2] for x in t] for r, z in pr]); return grille(G, fin, vers=M[:3, 3] + M[:3, 2] * 200)


# ================================================================== bas de paroi, tablettes : la decoupe mesuree des meubles, posee sur S
_VITR = []
def _vitrage():
    if not _VITR: _VITR.append(importlib.import_module("pieces_fus_vitrage"))
    return _VITR[0]


@une
def _table_x():
    a = np.arange(-262.0, -147.9, 2.0); y = np.linspace(-16.0, 12.5, 115); Y, A = np.meshgrid(y, a, indexing="ij"); s = np.atleast_2d(K.flanc(Y.ravel(), A.ravel(), 1)); return y, a, np.abs(K.point(s)[:, 0]).reshape(Y.shape)


def x_paroi(y, a):
    """|x| de S a la hauteur y et a l'abscisse a (table bilineaire, ecart < 0,05 mm) ; S est symetrique"""
    Y, A, X = _table_x(); u, v = min(max((float(y) - Y[0]) / (Y[1] - Y[0]), 0), len(Y) - 1.001), min(max((float(a) - A[0]) / 2.0, 0), len(A) - 1.001); i, j = int(u), int(v); u, v = u - i, v - j
    return float((X[i, j] * (1 - v) + X[i, j + 1] * v) * (1 - u) + (X[i + 1, j] * (1 - v) + X[i + 1, j + 1] * v) * u)


@une
def _baie_issue():
    """bord fixe de la baie de l'issue, sous la ceinture : [(a, y)...] de l'avant vers l'arriere, et ses deux abscisses a la hauteur des tablettes"""
    c = K.C("issue").decale(2.0); P = K.point(c.q); g = P[:, 1] < 11.0; L = P[g][:, [2, 1]]; L = L[np.argsort(-L[:, 0])]; f = [L[(np.abs(L[:, 1] - 9.0) < .2) & z, 0].mean() for z in (L[:, 0] > -182, L[:, 0] < -182)]; k = (L[:, 0] < f[0] - .04) & (L[:, 0] > f[1] + .04) & (L[:, 1] < 8.6); L = L[k]
    G = [L[0]]
    for p in L[1:]:
        if np.linalg.norm(p - G[-1]) > .45: G.append(p)
    return G, float(f[0]), float(f[1])


def cale_meubles(ME):
    """met un module pieces_fus_cabine_meubles sur S : parois, tablettes, et tout ce qui s'y accroche (accoudoirs, prises, pochette, table, creux). A appeler juste apres son import, avant pieces()."""
    G, t0, t1 = _baie_issue(); ME.mur[1] = ME.mur[-1] = x_paroi; ME.AV = -151.6 + .75 / IN; ME.y_tab = lambda a: float(K._y_ceinture(a)) - .02; ME.T0, ME.T1 = t0 + ME.J, t1 - ME.J; ME.Y_ISS = min(p[1] for p in G) - .02
    ME.NICHE = ME.X.adouci([(-194.72, 4.95), (-189.15, 5.65), (-189.0, 8.66), (-193.35, 8.52), (-193.72, 8.02), (-194.62, 7.92)], [.2, .3, .25, .40, .2, .2], 18)
    if not hasattr(ME, "_soute"): ME._soute = ME.soute; ME.soute = lambda: _soute_sous_plafond(ME._soute())
    return ME          # la ceinture passe a 9,45 : le haut du logement du porte-gobelet gauche baisse de 7 mm, sous la tablette


def _soute_sous_plafond(R):
    """la paroi de la soute passe sous le bord du plafond (2,5 mm derriere S) au lieu de le croiser : ses cordes le percaient en dents de scie, a |s| 9,4 a 10,5"""
    p = R[0]; v = np.asarray(p.v, float); q, e = K.vers_carte(v); g = (np.abs(q[:, 0]) > 9.8) & (np.abs(q[:, 0]) < 11.3) & (e > -2.5) & (e < 4) & (q[:, 1] < -240.5) & (q[:, 1] > -270); v[g] = K.point(q[g], -2.5); p.v = v; return R


def _meubles():
    """copie privee du module des meubles, deja calee : l'autre, celui de l'assemblage, n'est pas touche"""
    k = "_meubles_sur_S"
    if k not in sys.modules:
        s = importlib.util.find_spec("pieces_fus_cabine_meubles"); s = importlib.util.spec_from_file_location(k, s.origin); m = importlib.util.module_from_spec(s); sys.modules[k] = m; s.loader.exec_module(m); cale_meubles(m); m.rouleau.__defaults__ = (2,)          # bord roule de 3 mm : deux pans au lieu de trois
    return sys.modules[k]


def bas_droit(ME):
    """paroi basse droite : la decoupe mesuree de `cabine_meubles`, avec le dessous de l'issue qui suit la courbe `issue` au lieu d'une encoche carree"""
    s, J, D = ME.y_cd, ME.J, -1; hb = lambda a: ME.Y_BAS; hs, bs = (lambda a: s(a) + J), (lambda a: s(a) - J); q = lambda *b, **k: ME.panneau(D, ME.contour(*b), **k); T1 = ME.T1; G = _baie_issue()[0]; e = .04; u = ME.suite
    T0 = G[2][0]; yj = G[2][1]; av = [tuple(p) for p in G[:2]][::-1]                   # la couture verticale descend du bas de l'arrondi de l'issue : pas de pointe de cuir entre l'arrondi et le joint
    P = q(u(hs, T0 + J, ME.AV), u(ME.y_haut, ME.AV, ME.T0 + J), av[::-1], [(T0 + J, yj + J)]) + q(u(hb, T0 + J, ME.AV), u(bs, ME.AV, T0 + J), pas=4.0)
    P += q(u(hs, ME.TAB1 + J, T0 - J), [(T0 - J, yj - .10)] + [tuple(p) for p in G[4:]] + [(T1, ME.y_haut(T1)), (ME.TAB1 + J, ME.y_haut(ME.TAB1))], pas=3.0, large=1.2)
    P += q(u(hs, ME.AR, ME.TAB0 - J), u(ME.y_haut, ME.TAB0 - J, ME.AR))
    return P + q(u(hb, ME.AR, T0 - J), u(bs, T0 - J, ME.TAB1 + J), [(ME.TAB1 + J, ME.P_POCHE), (ME.TAB0 - J, ME.P_POCHE)], u(bs, ME.TAB0 - J, ME.AR), trous=[ME.grandit(ME.VIDE_AV, e), ME.grandit(ME.VIDE_AR, e)], pas=3.6)


def tablettes(ME):
    """rebords de carbone : arete a |x| 21,5 a l'avant (cahier), dessus sur la ceinture ; a l'arriere droit, le renflement mesure du porte-gobelet"""
    T0 = ME.T0; return ME.tablette(-1, [(ME.AV, 21.5), (-161.0, 21.5), (T0, 21.35)], pas=12.0) + ME.tablette(-1, [(ME.T1, 19.45)] + ME.CH_D, trou=[(ME.GOBELET[0] + ME.R_GOB * math.cos(t), ME.GOBELET[1] + ME.R_GOB * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 32, endpoint=False)], pas=5.0) \
        + ME.tablette(1, [(ME.AV, 21.5), (-186.0, 21.5), (ME.PORTE, 21.5)], pas=12.0) + ME.tablette(1, [(-240.42, 20.35), (-243.9, 20.1)], pas=12.0)


def rebord_issue(ME):
    """troncon de tablette qui part avec l'issue : meme profil, coupe a 4 mm des voisins, arrete 5 mm derriere S"""
    d = 4.0 / IN; a0, a1 = ME.T0 + ME.J - d - .02, ME.T1 - ME.J + d; B = [(a, float(np.interp(a, [-193.15, -172.35], [19.4, 21.35]))) for a in np.linspace(a0, a1, 4)]; F_ = [(a, x_paroi(ME.y_tab(a) - .3, a) + 5 / IN) for a in np.linspace(a1, a0, 4)]
    E = ME.EP_TAB; Pr = [(.26, -E), (.17, -E), (.045, -E + .05), (0, -E + .17), (0, -.17), (.045, -.05), (.17, 0)]; return ME.coussin(-1, np.array(B + F_), Pr, lambda a, x, h: (-x, ME.y_tab(a) + h, a), fin=ME.CARBONE, pas=6.0, semer=False, dos=True)


# ================================================================== objets
def objet(nom, L):
    """objet Blender d'une liste [(Maille, finition)] : normales exactes, UV en pouces"""
    import tolerie as T
    V, F, N, U, M = [], [], [], [], []; o = 0
    for m, f in chambres(L):
        V.append(m.V)
        for q in m.F:
            i = [int(k) for k in q if k >= 0]; F.append([k + o for k in i]); N.append(m.N[i]); U.append(m.UV[i] / IN); M.append(f)
        o += len(m.V)
    return T._objet(nom, np.concatenate(V), F, np.concatenate(N), np.concatenate(U), M)


def _glace(h, nom):
    """vitre teintee neuve (dessinee d'abord) et glace exterieure inchangee"""
    V = _vitrage(); k, c = V.F.contour(h); L = []
    for i, (m, f) in enumerate(geo_vitre(h)): Fa = [[int(j) for j in q if j >= 0] for q in m.F]; L.append((m.V, Fa, np.concatenate([m.N[q] for q in Fa]), np.concatenate([m.UV[q] for q in Fa]) / IN + [2000.0 * i, 0], [f] * len(Fa)))
    return V.reunit(nom, L + [V.verre(k, V.leger(k, V.T.decale(c, -.10), .010, 3.5), -.33, -.030, (1.7, 3.4), 1)])


def pieces():
    import pieces_fus_cabine as CA; TA = importlib.import_module("dessins_fus_cabine").TAILLES
    V, ME = _vitrage(), _meubles(); L = []; DECORS[:] = []; LIGNES[:] = []; FEUX[:] = []
    def aj(p, nom, lib, ref="[M]", os_="FUSELAGE", ec=(0, 0, 0), atlas="C", **k): L.append(dict(p=p, nom=nom, os_=os_, libelle=lib, ref=ref, eclate=ec, atlas=atlas, **k))
    gr = dict(detail="GARNITURE", ouvert=1); cuir = dict(detail="CUIR", densite=1.0, atlas="G")
    for c, x, cote in ((1, "G", "gauche"), (-1, "D", "droite")): aj(objet("CABINE_GARNI_HAUT_" + x, geo_haut(c)), "CABINE_GARNI_HAUT_" + x, "Garniture haute %s, d'une seule piece du montant arriere du poste a l'arche" % cote, ec=(8 * c, 4, 0), densite=1.0, **gr)
    aj(objet("CABINE_PLAFOND", geo_plafond()), "CABINE_PLAFOND", "Panneau central du plafond, affleurant", ec=(0, 8, 0), densite=1.0, **gr); aj(objet("CABINE_JOINTS", geo_joints()), "CABINE_JOINTS", "Joncs noirs au fond des joints, et joues noires contre le montant arriere du poste", densite=.3, ouvert=1)
    aj(objet("CABINE_TRAPPES_OXYGENE", geo_trappe(1) + geo_trappe(-1)), "CABINE_TRAPPES_OXYGENE", "Trappes des masques a oxygene des passagers, affleurantes", ec=(0, 3, 0), densite=1.0, **gr)
    p = CA.arche(); p.m = [CREME if f == "garniture_claire" else f for f in p.m]; aj(uv_justes(_bouts_arche(p)), "CABINE_ARCHE", "Jonc de l'arche de la soute arriere : il couvre le bout des garnitures", ec=(0, 4, -4), densite=1.0, detail="GARNITURE")          # meme grain et meme finesse que les parois : meme matiere
    # hublots
    for noms, suf, os_, atl in ((HUBLOTS, "FUS", "FUSELAGE", "C"), (("R2",), "R2", "ISSUE", "D")):
        q = []; piece = "HUBLOT_JOINTS_" + suf
        for h in noms:
            pv, qb, v = geo_pave(h); q += geo_hublot(h) + pv; c = 1 if h[0] == "F" else -1; M = pose(qb, E_VITRE - .8, haut=(0, 0, c)); M[:3, 3] += v * 20 / IN; _etiq("pave_" + h.lower(), piece, M, 2.62, .68, "Reperes du reglage d'opacite du hublot", "[M] EB237652", plat="mediane")
        cl = "VITRE_HUBLOT_CADRE_" + suf; aj(objet(cl, [x for x in q if x[1] == CREME]), cl, "Encadrement de hublot : ebrasement clair tangent a la garniture, au meme grain", os_=os_, ec=(0, -8, 0), atlas=atl, densite=1.0, **gr)
        aj(objet(piece, [x for x in q if x[1] != CREME]), piece, "Hublot : cordon noir, gradins sombres, patte de reglage de la teinte (sans grain)", os_=os_, ec=(0, -8, 0), atlas=atl, densite=.8, ouvert=1)
    for h in HUBLOTS + ("R2",): aj(_glace(h, "VITRE_HUBLOT_" + h), "VITRE_HUBLOT_" + h, "Vitres du hublot %s : glace exterieure bombee et vitre interieure teintee, a opacite reglable" % h, "[M] [R]", "ISSUE" if h == "R2" else "FUSELAGE", (16 if h[0] == "F" else -16, 3, 0), "V", ouvert=1)
    # issue de secours
    aj(objet("ISSUE_GARNITURE", geo_issue()), "ISSUE_GARNITURE", "Habillage interieur du panneau, affleurant a la garniture fixe", "[M]", "ISSUE", (9, 0, 0), "T", densite=1.0, **gr); aj(objet("ISSUE_REBORD_CUIR", geo_issue_cuir(ME.CUIR)), "ISSUE_REBORD_CUIR", "Panneau de cuir sous la tablette, qui part avec l'issue", "[M]", "ISSUE", (13, -5, 0), "T", densite=.7, detail="CUIR", ouvert=1)
    p = V.issue_cadre(); q, e = K.vers_carte(p.v); g = (np.abs(p.v[:, 2] + 182) < 16) & (e > -6.0); p.v[g] = K.point(q[g], -6.0)          # ses joues noires depassaient de 13 mm devant la paroi : elles s'arretent 6 mm derriere
    aj(p, "ISSUE_CADRE", "Cadre fixe de l'issue : levre d'appui et paroi evasee vers le toit, ou glisse le panneau", "[E] deduit du mouvement", atlas="T", ec=(-5, 1.5, 0), densite=.7)
    aj(ME.fini(rebord_issue(ME), 40), "ISSUE_REBORD", "Troncon de tablette qui part avec l'issue", "[M]", "ISSUE", (13, -3, 0), **{k: v for k, v in ME.PLANCHE_TAB.items()})
    # plafond equipe
    b = []
    for x, a in BOUCHES:
        for s in (-1, 1): b += bouche(pose(q_toit(s * x, a)), R_BOUCHE)
    for s in (-1, 1): b += bouche(pose(q_toit(s * 6.6, -242.8)), 1.70, -.03)
    S6 = [(_pose_soute(CA, s), s) for s in (1, -1)]
    for m, s in S6: b += _tour(m, [(1.35, -.03), (1.19, .15), (1.0, .04)], N_ROND, "chrome")
    disques = [x for m, s in S6 for x in _lentille(m, [(1.03, .0), (.85, .10), (0, .14)], "eclairage")]
    aj(objet("CABINE_PLAFONNIERS", geo_lumieres() + disques), "CABINE_PLAFONNIERS", "Bandeaux de lumiere du plafond, anneaux des aerateurs, diffuseurs des plafonniers d'acces et de la soute", "[M] [O]", ec=(0, 2, 0), atlas="L", densite=.5, ouvert=1)
    aj(objet("CABINE_BOUCHES_AIR", b), "CABINE_BOUCHES_AIR", "Aerateurs orientables du plafond et cerclages des lampes de soute", ec=(0, 4, 0), densite=.8, ouvert=1)
    # bas de paroi
    for c, x, cote, q in ((1, "G", "gauche", ME.paroi(1)), (-1, "D", "droite", bas_droit(ME))): aj(ME.fini(q, 50), "CABINE_MUR_BAS_" + x, "Paroi basse %s : panneaux de cuir a bords roules" % cote, ec=(8 * c, 0, 0), **cuir)
    aj(ME.fini(ME.plinthe(), 50), "CABINE_PLINTHE", "Boudin de cuir au pied des parois", ec=(0, -3, 0), **cuir); aj(ME.fini(ME.doublure(), 30), "CABINE_DOUBLURE", "Fond sombre des joints et retours de fermeture contre la structure", "[E]", atlas="G", detail="GARNITURE", densite=.42)
    aj(ME.fini(tablettes(ME), 40), "CABINE_TABLETTES", "Tablettes en %s, dessus sur la ceinture" % ME.MAT_TAB, ec=(0, 5, 0), **ME.PLANCHE_TAB)
    # etiquettes
    for c, x, a in ((1, 13.42, -189.0), (-1, -12.53, -214.05)): _etiq("cab_masques_" + ("g" if c > 0 else "d"), "CABINE_TRAPPES_OXYGENE", pose(q_toit(x, a), 0.0, (0, 0, c)), *TA["masques_" + ("g" if c > 0 else "d")], "OXYGEN MASKS : plaquette n° 27", "[O] [P]")
    _etiq("cab_tablette", "CABINE_GARNI_HAUT_D", pose(q_flanc(10.83, -198.35, -1), 0.0, (0, 0, -1)), *TA["tablette"], "Tablette rangee au decollage et a l'atterrissage : plaquette n° 12", "[O]"); _etiq("issue_sortie", "CABINE_GARNI_HAUT_D", pose(q_toit(-11.40, -182.07), 0.0, (0, 0, -1)), 4.73, 2.65, "EXIT, SORTIE : plaquette n° 25", "[O] [M]")
    M = ME.m_mur(-1, -239.6, .6); _etiq("meu_filet", "CABINE_MUR_BAS_D", M, *ME.TAILLES["meu_filet"], "Limites de charge du petit filet a bagages", "[D] manuel 2.9")
    p = [("ACCES", pose(q_toit(s * 6.77, -165.3), 6.0), s) for s in (1, -1)] + [("SOUTE", m, s) for m, s in S6]
    for n, m, s in p: q = m @ np.array([0, 0, .4, 1.0]); FEUX.append(dict(nom="CABINE_FEU_%s_%s" % (n, "G" if s > 0 else "D"), genre="cabine", p=tuple(map(float, q[:3])), dir=tuple(map(float, m[:3, 2])), piece="CABINE_PLAFONNIERS"))
    return L


def _pose_soute(CA, s):
    """lampes de la soute, sur sa paroi : places inchangees"""
    a = np.array([-257.0]); y = np.array([17.5]); return CA.X.repere(np.asarray(CA.S.flanc(y, a, s, float(CA.d_soute(17.5, -257.0)))).reshape(3), -np.asarray(CA.S.normale(np.asarray(CA.S.theta_y(y, a, s)).reshape(1), a)).reshape(3), (0, 0, 1))
