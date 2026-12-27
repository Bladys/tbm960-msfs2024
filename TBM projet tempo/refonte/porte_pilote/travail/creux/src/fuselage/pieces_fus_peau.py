# -*- coding: utf-8 -*-
"""Peau du fuselage : neuf panneaux de tole (trois troncons x flanc gauche, flanc droit, ventre), panneau visse de droite, feuillure du joint de capot, joints et rangs de rivets.
Maille : une grille de quadrangles commune aux neuf panneaux (maille_peau.py), sur la surface sans defaut de reflet (surface_lisse.py). Joints et rivets : bandes de la planche commun/tole (bandes_lisses.py), plus rien n'est grave dans la peinture.
Les trous viennent de cotes_fuselage (portes, vitres) et des fichiers trous_fus_<module>.py : TROUS = [dict(nom=..., theta0=degres, contour=[(u, a), ...]), ...] (contour dans la Carte d'origine theta0)."""
import os, math, importlib
import numpy as np
import cotes_fuselage as F
import surface_fuselage as S
import tolerie as T
import cotes_train as KT                                                         # l'ouverture du puits est celle du train avant
import maille_peau as MP
from geo import *
ICI = os.path.dirname(os.path.abspath(__file__)); PI = math.pi
T0 = {"G": 80.0, "D": -80.0, "V": 180.0}; OUVERTURES = {"G": ["soute", "pilote", "cabine", "pare_brise_g", "F1", "F2"], "D": ["panneau_droit", "issue", "vitre_droite", "pare_brise_d", "R1", "R3", "R4"]}      # F3 et R2 sont dans la porte de cabine et l'issue


theta_joint = MP.theta_joint                                                     # angle (cote gauche) du joint longitudinal inferieur


def _pas_a(a0, a1, noeuds, pas):
    """abscisses de a0 vers a1, passant par les noeuds, au plus pas d'ecart."""
    N = sorted({a0, a1, *[n for n in noeuds if min(a0, a1) < n < max(a0, a1)]}, reverse=a0 > a1); L = []
    for p, q in zip(N, N[1:]): k = max(1, math.ceil(abs(q - p) / pas)); L += [p + (q - p) * i / k for i in range(k)]
    return np.array(L + [a1])


_BORDS = {}


def bord_transversal(a):
    """angles (0 a pi) des points communs du joint transversal a : pas de .9 po au plus, passant par les joints longitudinaux des troncons voisins."""
    if a not in _BORDS:
        R = [0.0, PI] + [float(theta_joint(t, a)) for t, (p, q) in F.STATIONS.items() if a in (p, q)]
        if a == F.A_JOINT: R.append(float(S.theta_x(F.PUITS_X(a), a, True)))
        R = sorted(R); r = float(T.demi(a)) / PI; L = []
        for p, q in zip(R, R[1:]): k = max(1, math.ceil((q - p) * r * 1.25 / .9)); L += [p + (q - p) * i / k for i in range(k)]
        _BORDS[a] = np.array(L + [PI])
    return _BORDS[a]


bord_avant = MP.bord_avant                                                       # abscisse a du bord avant de la peau aux angles t


def bord_puits():
    """bord gauche de l'ouverture du puits du train, (x, a), du joint du capot a l'axe de l'avion : cotes droits, echancrure devant la charniere arriere des trappes, coins arrieres arrondis."""
    q0, q1 = (KT.A_AVANT + f * (KT.A_ARRIERE - KT.A_AVANT) for f in KT.CHARNIERES[2]); a0, a9, R = float(bord_avant(PI)[0]), F.A_PUITS_AR, F.R_PUITS; xc = F.PUITS_X(-90) - R; w = np.radians(np.linspace(0, 90, 7))
    L = [(a, 0.0) for a in _pas_a(a0, q0 + .26, [], 1.6)] + [(q0 + .10, .20), ((q0 + q1) / 2, .20), (q1 - .10, .20)] + [(a, 0.0) for a in _pas_a(q1 - .26, a9 + R, [-87.30], 1.6)]
    return np.array([(F.PUITS_X(a) + d, a) for a, d in L[:-1]] + [(xc + R * math.cos(t), a9 + R - R * math.sin(t)) for t in w] + [(x, a9) for x in np.linspace(xc, 0, 8)[1:]])


PURGE = (11.0, -89.4, .93)                                                       # trou de la purge de carburant, a gauche du puits (piece VENTRE_PANNEAU_PURGE du train)


def contour_panneau(troncon, cote):
    """contour ferme (theta, a) d'un panneau : les bords communs a deux panneaux ont exactement les memes points."""
    a0, a1 = F.STATIONS[troncon]; B0, B1 = bord_transversal(a0), bord_transversal(a1); t0, t1 = float(theta_joint(troncon, a0)), float(theta_joint(troncon, a1)); av_ = bord_avant if troncon == "AV" else (lambda t: np.full(len(np.atleast_1d(t)), a0)); L = _pas_a(float(av_(t0)[0]), a1, [p[0] for p in F.JOINT_BAS[troncon]], 1.3); J = np.stack([theta_joint(troncon, L), L], 1)
    if cote in "GD":
        h = _pas_a(a1, float(av_(0.0)[0]), [float(S.a_couture(0.0))] if troncon == "AV" else [], 2.8); P = [np.stack([B0[B0 < t0 - 1e-9], av_(B0[B0 < t0 - 1e-9])], 1), J[:-1], np.stack([B1[B1 <= t1 + 1e-9][::-1], np.full((B1 <= t1 + 1e-9).sum(), a1)], 1), np.stack([np.zeros(len(h) - 2), h[1:-1]], 1)]; P = np.concatenate(P)
        return P if cote == "G" else P * (-1, 1)
    d0 = B0[B0 > t0 + 1e-9]; d1 = B1[B1 > t1 + 1e-9]; m = lambda d: np.r_[d, (2 * PI - d)[::-1][1:]]      # ventre : du joint gauche au joint droit par le dessous
    if troncon == "AV":                            # echancrure du puits du train avant
        tp = float(S.theta_x(F.PUITS_X(a0), a0, True)); d0 = d0[d0 <= tp + 1e-9]; C = bord_puits(); tc = S.theta_x(C[:, 0], C[:, 1], True); tc[-1] = PI
        g = np.stack([tc, C[:, 1]], 1); E = np.r_[g[1:], np.stack([2 * PI - g[:, 0], g[:, 1]], 1)[::-1][1:-1]]; av = np.r_[np.stack([d0, av_(d0)], 1), E, np.stack([(2 * PI - d0)[::-1], av_(d0)[::-1]], 1)]
    else:
        d = m(d0); av = np.stack([d, np.full(len(d), a0)], 1)
    ar = m(d1); Jd = np.stack([2 * PI - J[:, 0], J[:, 1]], 1)
    return np.concatenate([av, Jd, np.stack([ar, np.full(len(ar), a1)], 1)[::-1], J[::-1]])


def _trous_modules():
    L = []
    for f in sorted(os.listdir(ICI)):
        if f.startswith("trous_fus_") and f.endswith(".py"):
            try:
                for d in importlib.import_module(f[:-3]).TROUS: k = T.Carte(d["theta0"]); C = np.asarray(d["contour"], float); L.append((d["nom"], np.stack([T.tour(k.theta(C[:, 0], C[:, 1])), C[:, 1]], 1)))
            except Exception as x: print("trous de", f, "ignores :", repr(x)[:160])
    return L


JEU_DROIT = .02                                                                  # demi-jeu du joint du panneau visse de droite : trait de .04 po, plus fin que ceux des portes (.033 a .055 sur N961PG et F-HAHF) [M]


def trou_de(nom):
    """trou de la peau : celui de F.trou, sauf le panneau visse de droite (joint plus fin) et la porte du coffre (trou agrandi d'une encoche pour sa charniere a piano)."""
    if nom == "panneau_droit": return F.contour(nom, JEU_DROIT)
    if nom == "soute": import trous_fus_coffre as TC; return TC.trou_porte()
    return F.trou(nom)


DOS = ("soute", "pilote", "cabine", "issue", "porte_filtre", "trappe_elt", "ram_air")      # ouvertures dont le dos de la tole se voit, porte ouverte : il y reste sur 1,6 po


def trous_panneau(troncon, cote):
    """ouvertures d'un panneau : [(nom, contour ferme (theta, a))], les entailles des charnieres de la porte pilote reunies a sa baie."""
    k = T.Carte(T0[cote]); a0, a1 = F.STATIONS[troncon]; H, N = [], []; C = T.propre(T.direct(k.de_theta(contour_panneau(troncon, cote))))
    for n in OUVERTURES.get(cote, []):
        q, c = trou_de(n)
        if a1 < c[:, 1].mean() < a0: assert a1 < c[:, 1].min() and c[:, 1].max() < a0, n; H.append(k.de_theta(np.stack([T.tour(q.theta(c[:, 0], c[:, 1])), c[:, 1]], 1))); N.append(n)
    if troncon == "AV" and cote == "V": w = np.linspace(0, 2 * PI, 25)[:-1]; H.append(k.dessous(np.stack([PURGE[0] + PURGE[2] * np.cos(w), PURGE[1] + PURGE[2] * np.sin(w)], 1))); N.append("purge")
    for n, P in _trous_modules():
        c = k.de_theta(P)
        if a1 < c[:, 1].min() and c[:, 1].max() < a0 and T.dedans(c, C).all(): H.append(c); N.append(n); print("  trou", n, "dans", troncon, cote)
    L = []
    for m in importlib.import_module("trous_fus_porte_pilote").fusionne(H):
        i = [j for j, h in enumerate(H) if T.dedans(h.mean(0)[None], m)[0]]; L.append((N[max(i, key=lambda j: np.ptp(H[j], 0).prod())], np.stack([k.theta(m[:, 0], m[:, 1]), m[:, 1]], 1)))
    return L


def panneau_peau(nom, troncon, cote, maille=None, dos=True):
    """un des neuf panneaux. dos=False : aucun dos (essais)."""
    enc = ar = None
    if troncon == "AV" and cote == "V":            # echancrure du puits du train avant
        C = bord_puits(); t = S.theta_x(C[:, 0], C[:, 1], True); t[-1] = PI; enc = np.r_[np.stack([t, C[:, 1]], 1), np.stack([2 * PI - t, C[:, 1]], 1)[::-1][1:]]; enc[[0, -1], 1] -= MP.BISEAU
    if troncon == "AR":                            # le cone de queue part exactement de ces points
        b = bord_transversal(F.A_QUEUE); tj = float(theta_joint("AR", F.A_QUEUE)); ar = b[b <= tj + 1e-9] * (1 if cote == "G" else -1) if cote in "GD" else np.r_[b[b >= tj - 1e-9], (2 * PI - b[b >= tj - 1e-9])[::-1][1:]]
    o = MP.panneau(nom, troncon, cote, trous_panneau(troncon, cote), "ventre_ext" if cote == "V" else "fuselage_ext", dos=DOS if dos else (), encoche=enc, arriere=ar); reduit_dos(o); return o


def reduit_dos(o, k=.07):
    """la face interieure de la peau, unie, ne garde qu'une vignette dans l'atlas."""
    u = o.data.uv_layers[0].data; q = np.zeros(2 * len(u)); u.foreach_get("uv", q); q = q.reshape(-1, 2); m = (q[:, 0] > 1000) & (q[:, 0] < 5000)
    if m.any(): c = q[m].mean(0); q[m] = c + (q[m] - c) * k; u.foreach_set("uv", q.ravel())


def fond_purge():
    """cuvette noire derriere le trou de la purge : le ventre reste ferme quand le fuselage est vu sans le train. Elle entoure la cuvette de la piece du train (rayon .92, fond a -.48) sans la toucher [D]."""
    k = T.Carte(T0["V"]); M = T.reperes(k, k.dessous([PURGE[:2]]))[0]; r = PURGE[2] + .02; return revolution([(-.62, 0), (-.62, r + .06), (-.058, r + .06), (-.058, r), (-.58, r), (-.58, 0)], 24, "interieur_noir").T(M)


def vis_panneau_droit(o):
    """32 vis fraisees en acier du panneau fixe de droite, relevees sur la photo de N961PG (fichier vis_panneau.npy : x, y, a) ; tetes en decalcomanie, dans leur metal quelle que soit la livree."""
    import bandes_lisses as BL
    q = BL.Pose(BL.Sol([o])); q.vis(np.load(os.path.join(ICI, "vis_panneau.npy")), "vis_inox"); return q.objet("PEAU_VIS_PANNEAU", "U")


# ------------------------------------------------------------------ bande noire au fond du joint du capot
def _langue(l):
    """profil sous une partie fixe du capot : marche de .225 po derriere le joint, puis langue de l pouces sous sa peau interieure (epaisse de .14 a .21 po) ; le capot se resserre de .065 po par pouce vers le nez."""
    return [(-.036, .115), (-.036, .275), (l, .275 + .065 * l), (l, .225 + .065 * l), (.020, .225), (.020, .060)]


_PORTE = [(-.036, .115), (-.036, .450), (.080, .450), (.080, .360), (.045, .115), (.045, .060)]      # devant les deux portes du moteur : levre de .045 po au fond de la fente, puis fond plein entre l'ame verte du cadre et le bourrelet rouge, qui reste visible porte ouverte [V]
_HAUT = _PORTE[:4] + [(.020, .225), (.020, .060)]      # le meme sous le bord de la bande centrale fixe
_BOUT = [(-.036, .115), (-.036, .760), (.160, .760), (.160, .240), (.020, .225), (.020, .060)]      # bouchon contre le bout haut du cadre et du bourrelet (x 2,98) : on y voyait le compartiment de biais
_SEUIL = [(-.036, .115), (-.036, .122), (-.006, .122), (-.006, .117), (.070, .115), (.070, .060)]      # sous les portes : le cadre passe juste dessous et ferme deja la fente, la levre le couvre


def profil_feuillure(t):
    """profil de la bande aux angles t (tableau n x 8 x 2 : avance devant le bord de la peau, profondeur) : il change le long du contour, langue sous le dessus fixe et sous le capot inferieur, levre et fond plein devant les portes."""
    a = F.A_JOINT; h = lambda x: float(S.theta_x(x, a, False)); b = lambda y: float(S.theta_y(y, a, 1))
    L = [(0.0, _langue(.60)), (h(2.55), _langue(.60)), (h(2.88), _langue(.16)), (h(2.90), _BOUT), (h(2.965), _BOUT), (h(2.975), _HAUT), (h(3.4), _PORTE), (b(-6.84), _PORTE), (b(-6.87), _SEUIL), (b(-7.95), _SEUIL), (b(-7.975), _langue(.15)), (b(-8.45), _langue(.60)), (PI, _langue(.60))]
    T_ = [q[0] for q in L]; P = np.array([[(-.9, .055), (-.9, .115)] + q[1] for q in L]); t = np.abs(np.atleast_1d(np.asarray(t, float))); return np.array([[np.interp(t, T_, P[:, j, c]) for c in (0, 1)] for j in range(P.shape[1])]).transpose(2, 0, 1), T_


def feuillure():
    """bande noire au fond du joint du capot : on ne voit ni le ciel ni l'interieur par la fente. Elle s'arrete devant le puits du train. Ses sommets suivent ceux du bord de la peau."""
    tp = float(S.theta_x(F.PUITS_X(F.A_JOINT) + .25, F.A_JOINT, True)); t = np.r_[bord_transversal(F.A_JOINT)[::2], profil_feuillure(0.0)[1][1:-1]]; t = np.unique(np.round(np.r_[t[t < tp - .01], tp], 6)); t = t[np.r_[True, np.diff(t) > 1e-4]]; t = np.r_[-t[:0:-1], t]; a = bord_avant(t); q = profil_feuillure(t)[0]; n, m = q.shape[:2]
    P = [S.point(t, a + np.minimum(q[:, j, 0], 0), -q[:, j, 1]) + np.stack([0 * t, 0 * t, np.maximum(q[:, j, 0], 0)], 1) for j in range(m)]      # devant la peau, la bande avance tout droit
    G = np.stack(P, 1); V = G.reshape(-1, 3); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[2], axis=0), axis=1))]; l = np.c_[np.zeros(n), np.cumsum(np.linalg.norm(np.diff(np.concatenate([G, G[:, :1]], 1), axis=1), axis=2), 1)]; Fa, U = [], []
    for i in range(n - 1):
        o = 15 * int(L[i] // 80)
        for j in range(m): r = (j + 1) % m; Fa.append((i * m + j, (i + 1) * m + j, (i + 1) * m + r, i * m + r)); U.append([(L[i], l[i, j] + o), (L[i + 1], l[i + 1, j] + o), (L[i + 1], l[i + 1, j + 1] + o), (L[i], l[i, j + 1] + o)])
    for i, s in ((0, 1), (n - 1, -1)):             # deux bouts, en trois quadrilateres convexes
        for g in ((0, 1, 2, 7), (2, 3, 6, 7), (3, 4, 5, 6)): Fa.append(tuple(i * m + j for j in g)[::s]); U.append([(300 + q[i, j, 0], 40 * (s + 1) + q[i, j, 1]) for j in g][::s])
    p = Piece().ajoute(V, Fa, U, "joint_noir"); v = sum(float(np.dot(p.v[f[0]], np.cross(p.v[f[i]], p.v[f[i + 1]]))) for f in p.f for i in range(1, len(f) - 1)); return p if v > 0 else Piece().ajoute(V, [f[::-1] for f in Fa], [u[::-1] for u in U], "joint_noir")


def feuillure_panneau_droit():
    """cadre noir sous le joint du panneau visse de droite : le panneau s'y visse, et le joint montre un fond noir au lieu du compartiment."""
    k, C = F.contour("panneau_droit"); return T.moulure(k, C, [(.42, -.072), (.42, -.112), (-.80, -.112), (-.80, -.072)], "joint_noir", bord=(1.4, 3.0))


def bord_replie():
    """bord tombe de l'ouverture du puits : la tole est repliee vers l'interieur sur 0,2 po, levre arrondie."""
    k = T.Carte(T0["V"]); g = bord_puits(); t = S.theta_x(g[:, 0], g[:, 1], True); t[-1] = PI; P = np.r_[np.stack([t, g[:, 1]], 1), np.stack([2 * PI - t, g[:, 1]], 1)[::-1][1:]]; C = k.de_theta(P)
    if T.dedans(C[3:4] + .3 * T._dehors(C, False)[3:4], np.r_[C, C[:1]]).any(): C = C[::-1]
    pr = [(-.05, -.030), (-.05, -.004), (.004, -.002), (.042, -.012), (.078, -.040), (.10, -.085), (.10, -.18), (.08, -.20), (.02, -.20), (.0, -.18)]; p = T.moulure(k, C, pr, "ventre_ext", ferme=False, bord=(.8, 1.7)); return p


# ------------------------------------------------------------------ joints et rivets, en bandes de relief (planche commun/tole)
CADRES = (4.0, 4.45, 4.81, 5.10, 5.43, 5.72, 6.02, 6.38, 6.72, 7.03, 7.18, 7.354, 7.72, 8.06, 8.45, 8.90, 9.38, 9.86)      # bras des cadres [R] ; ceux de l'arriere, apres 8,06, sont estimes [E]
MASTIQUES = (-274.1, -344.9)                                                     # raccords des troncons arriere, mastiques et peints : ni trait ni rivets visibles (F-HAHF, N330KT, N960DH, N961PG, N14NX) [M]


def _dehors_ouvertures(th, a, marge):
    """vrai pour les points (theta, a) qui sont sur la tole, a plus de marge pouces de toute ouverture."""
    g = np.ones(len(th), bool); P = np.stack([th, a], 1); H = [(F.contour(n, marge)) for n in F.NOMS if n not in ("F3", "R2", "panneau_droit")]
    for q, c in H:
        m = (a > c[:, 1].min() - .1) & (a < c[:, 1].max() + .1) & (np.sign(T.tour(th)) == np.sign(q.theta(c[:1, 0], c[:1, 1])[0]))
        if m.any(): g[m] &= ~T.dedans(q.de_theta(P[m]), c)
    for _, C in _trous_modules():
        k = T.Carte(math.degrees(float(C[0, 0]))); c = T.decale(T.direct(k.de_theta(C)), marge); m = (a > c[:, 1].min()) & (a < c[:, 1].max())
        if m.any(): g[m] &= ~T.dedans(k.de_theta(P[m]), c)
    x = S.point(th, a, 0)[:, 0]; g &= ~((np.abs(T.tour(th)) > 2.0) & (a > F.A_PUITS_AR - marge) & (np.abs(x) < 6.8 + marge)); return g


def _trace(genre, th, a, marge=.9, pas_max=.45, coupe=False, **k):
    """polyligne (theta, a) decoupee aux ouvertures -> dictionnaires de traces(). coupe : une rangee en long s'arrete aussi a un pouce de part et d'autre des joints transversaux ; en les traversant, elle posait des rivets sur le joint et sur ses deux rangees."""
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); g = _dehors_ouvertures(th, a, marge)
    if coupe: g = g & (np.min([np.abs(a - np.where(np.sin(th) > 0, p, q)) for p, q in F.JOINTS_TRANSVERSAUX], axis=0) > 1.0)
    X = S.point(th, a, 0); L = []; i = 0; n = len(th)
    while i < n:
        if not g[i]: i += 1; continue
        j = i
        while j + 1 < n and g[j + 1]: j += 1
        if j - i >= 2: Q = X[i:j + 1]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t = np.linspace(0, s[-1], max(2, math.ceil(s[-1] / pas_max) + 1)); L.append(dict(genre=genre, P=np.stack([np.interp(t, s, Q[:, c]) for c in range(3)], 1).tolist(), **k))
        i = j + 1
    return L


def _anneau(a, da=0.0, ad=None):
    """tour complet de la section a ; ad : abscisse sur le flanc droit si elle differe, rejointe doucement par le toit et par le ventre."""
    r = float(T.demi(a)); n = int(2 * r / .7); t = np.linspace(-PI, PI, n); return t, a + da + ((a if ad is None else ad) - a) * np.interp(np.sin(t), [-.5, .5], [1, 0])


LIGNES = []                                                                      # plus rien n'est grave dans la peinture : joints et rivets sont poses en bandes


def traces():
    """lignes des joints entre toles et des rangees de rivets fraises. Pas : 29 mm sur les cadres, 18 et 27 mm sur les joints a recouvrement, une rangee a 12 mm du bord [R]. Les lisses et la seconde rangee existent sur la vraie tole mais ne se voient sur aucune photo : elles ne sont pas posees."""
    L = []; J = lambda *q, **k: L.extend(_trace("joint", *q, largeur=.05, marge=.05, **k)); R = lambda *q, pas=1.14, **k: L.extend(_trace("rivets", *q, pas=pas, d=.16, **k)); mm = 1 / 25.4
    for a, ad in F.JOINTS_TRANSVERSAUX:
        J(*_anneau(a, 0.0, ad))
        for d in (.47, -.47): R(*_anneau(a, d, ad), pas=19 * mm)
    for b in CADRES:
        a = float(S.a_de(b))
        if min(abs(a - q) for q in (*[j[0] for j in F.JOINTS_TRANSVERSAUX], *MASTIQUES)) > 1.2 and a < -95: R(*_anneau(a))
    a = np.arange(-146.3, -300.0, -.7)
    for c in (1, -1):
        m = ~((a < -192.0) & (a > -243.5)) if c > 0 else np.ones(len(a), bool)
        for q in (a[m & (a > -192.0)], a[m & (a < -243.5)]) if c > 0 else (a,):
            t = c * np.abs(S.theta_x(np.full(len(q), F.JOINT_HAUT_X), q, False)); J(t, q)
            R(c * _haut(np.abs(t), q, .47), q, pas=18 * mm, coupe=True)
        for tr, P in F.JOINT_BAS.items():
            P = np.array(P); q = np.arange(P[0, 0] - .3, P[-1, 0], -.7); t = c * S.theta_y(np.interp(-q, -P[:, 0], P[:, 1]), q, 1); J(t, q)
            R(c * _haut(np.abs(t), q, .47), q, pas=27 * mm, coupe=True)
    return L                                     # ni lisses, ni secondes rangees, ni rangs du toit et du cone : aucune photo ne les montre (N330KT, N961PG, F-HAHF)


def _haut(t, a, d):
    """angle (positif) du point situe a d pouces le long de la tole au-dessus (d > 0 : vers le toit) du point d'angle t."""
    k = T.Carte(math.degrees(float(np.median(t)))); return k.theta(k.u(t, a) + d, a)


def bandes(panneaux):
    """joints, puis rangs de rivets, poses sur les panneaux construits : une piece de relief par troncon. Un rang s'arrete devant un joint et ne coupe jamais un rivet ; rien sous l'aile, les karmans ni l'arete dorsale."""
    import bandes_lisses as BL
    q = {t: BL.Pose(BL.Sol([o for o in panneaux if o.name.startswith("PEAU_" + t)])) for t in F.STATIONS}
    for l in sorted(traces(), key=lambda l: l["genre"] != "joint"):              # les joints d'abord : les rangs s'arretent devant
        P = np.array(l["P"])
        for t, (a0, a1) in F.STATIONS.items():
            Q = _limite(P, a0 + (.3 if t == "AV" else 0), a1 - (.3 if t == "AR" else 0))
            j = l["genre"] == "joint"; Q = MP._dense(Q, .12, False) if j and len(Q) > 2 else Q
            for R in _hors_cadre(_morceaux(Q, ~cache(Q, j) & (j | hors_plaques(Q))) if len(Q) > 2 else [], l["genre"]):
                if j: q[t].ligne(R, "joint_tole", effile=.35 if np.ptp(P[:, 2]) < 2 else 0)      # seuls les joints transversaux finissent libres, sous le karman
                else: q[t].rang(R, "rivets_peau_16" if l["pas"] < .66 else "rivets_peau_19" if l["pas"] < .9 else "rivets_peau_28")
    L = []
    for t in q: print("  bandes", t, ":", q[t].bilan()); L.append((t, q[t].objet("PEAU_JOINTS_" + t)))
    return L


def _limite(P, a0, a1):
    """partie de la ligne entre les bras a0 et a1, coupee net a la jonction de deux troncons : posee sur les deux, elle s'y doublait et faisait des tirets noirs. Un joint pose juste sur la jonction va au troncon de derriere."""
    P = np.asarray(P, float); Q = [P[0]]
    for p, q in zip(P[:-1], P[1:]): Q += [p + (q - p) * s for s in sorted((b - p[2]) / (q[2] - p[2]) for b in (a0, a1) if min(p[2], q[2]) + 1e-6 < b < max(p[2], q[2]) - 1e-6)] + [q]
    Q = np.array(Q); m = (Q[:, 2] <= a0 + 1e-6) & (Q[:, 2] >= a1 - 1e-6); Q = Q[m]
    return Q if len(Q) and np.abs(Q[:, 2] - a1).max() > 1e-4 else Q[:0]


_CADRE = []


def _hors_cadre(M, genre, d=.24):
    """un rang de rivets ne passe pas sur les cordons du cadre de pare-brise (pieces_fus_vitrage) : il s'arrete a d pouces. Le long du bord arriere du panneau de la glace droite, les deux bandes se superposaient et clignotaient."""
    if genre == "joint" or not M: return M
    if not _CADRE:
        import pieces_fus_vitrage as PV
        _CADRE.append(np.concatenate([PV.K0.point(MP._dense(np.asarray(c, float), .1, False)) for c, _, _ in PV.joints_cadre()]))
    C = _CADRE[0]; loin = lambda P: np.concatenate([np.sqrt(((p[:, None] - C[None]) ** 2).sum(2).min(1)) for p in np.array_split(P, len(P) // 200 + 1)]); R = []
    for P in M:
        if loin(P).min() > 2: R.append(P); continue
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.unique(np.r_[s, np.arange(0, s[-1], .05)]); D = np.stack([np.interp(u, s, P[:, i]) for i in range(3)], 1); g = loin(D) > d; noeud = np.isin(u, s)
        for i in np.split(np.arange(len(u)), np.nonzero(np.diff(g.astype(int)))[0] + 1):
            if not g[i[0]] or u[i[-1]] - u[i[0]] < .5: continue
            k = noeud[i]; k[0] = k[-1] = True
            if k.sum() < 3: k[len(k) // 2] = True
            R.append(D[i[k]])
    return R


def _morceaux(P, g):
    s = np.split(np.arange(len(P)), np.nonzero(np.diff(g.astype(int)))[0] + 1); return [P[i] for i in s if len(i) > 2 and g[i[0]]]


PLAQUES = ((8.3, 13.2, -351.0, 6.0),)                                            # (x, y, a, rayon) : plaque du constructeur et numero peint, a gauche du cone


def hors_plaques(P): return np.all([np.linalg.norm(P - np.array(q[:3]), axis=1) > q[3] for q in PLAQUES], axis=0)


def cache(P, joint=False):
    """points de la peau que l'aile, les karmans ou l'arete dorsale recouvrent : aucune bande n'y passe. joint : un joint descend jusque sous le bord du karman, .30 po plus bas que lui."""
    if joint and P[:, 2].max() < -140.0 and P[:, 2].min() > -200.0:
        import pieces_fus_karman as PK
        return (P[:, 1] < PK.Y_HAUT(P[:, 2]) - .30) & (np.abs(P[:, 0]) > 15.0)
    t = np.abs(np.arctan2(P[:, 0], P[:, 1] - S.YC(P[:, 2]))); a = P[:, 2]; y = P[:, 1]; bas = np.interp(-a, [123.6, 128.0, 134.0, 150.0, 175.0, 196.0, 215.0, 233.0], [-19.5, -13.0, -10.3, -8.6, -8.4, -10.0, -15.0, -21.0]); ve = np.interp(-a, [123.6, 128.0, 140.0, 175.0, 215.0, 233.0], [22.0, 20.5, 16.8, 15.0, 15.5, 17.0]); return (a < -123.6) & (a > -233.0) & (y < bas) & (np.abs(P[:, 0]) > ve)


def pieces():
    L = []; d = lambda p, nom, lib, ref, ecl, **k: L.append(dict(p=p, nom=nom, os_="FUSELAGE", libelle=lib, ref=ref, eclate=ecl, **k))
    NOM = {"G": ("flanc gauche", (22, 6, 0)), "D": ("flanc droit", (-22, 6, 0)), "V": ("ventre", (0, -22, 0))}; TR = {"AV": ("avant", "A"), "MI": ("de cabine", "F"), "AR": ("arrière", "B")}
    PX = []
    for t in ("AV", "MI", "AR"):
        for c in "GDV":
            o = panneau_peau("PEAU_%s_%s" % (t, c), t, c); PX.append(o); d(o, o.name, "Peau en tôle rivée, tronçon %s, %s" % (TR[t][0], NOM[c][0]), "[M] cinq photos calées, [R] joints", NOM[c][1], atlas=TR[t][1], niv=5, part1=.7, part2=.4, part3=.2, garde=1)
    for t, o in bandes(PX): d(o, o.name, "Joints entre tôles et rangs de rivets fraisés, noyés sous la peinture, tronçon %s" % TR[t][0], "[R] pas des rivets et places des joints ; [M] deux joints transversaux visibles", (0, 0, 0), atlas="H", niv=2)
    k, C = F.contour("panneau_droit", -JEU_DROIT); o = MP.plaque("PEAU_PANNEAU_DROIT", k, C); reduit_dos(o); d(o, o.name, "Panneau vissé du côté droit, face à la porte du coffre : accès aux équipements", "[M]", (-30, 0, 0), atlas="A", niv=5)
    d(vis_panneau_droit(o), "PEAU_VIS_PANNEAU", "Trente-deux vis fraisées en acier du panneau de droite", "[M] N961PG", (-34, 0, 0), atlas="U", niv=2)
    d(feuillure() + fond_purge(), "PEAU_FEUILLURE", "Feuillure noire sous le joint entre le capot et le fuselage, et fond noir de la purge du ventre", "[E]", (0, 0, 8), atlas="A", densite=.4, niv=3)
    d(feuillure_panneau_droit(), "PEAU_FEUILLURE_DROITE", "Cadre noir derrière le joint du panneau vissé de droite", "[P] fond noir du joint ; [E] largeur et profondeur", (-20, 0, 0), atlas="A", densite=.4, niv=3)
    d(bord_replie(), "PEAU_BORD_PUITS", "Bord tombé de l'ouverture du train avant : la tôle est repliée vers l'intérieur", "[P] [V]", (0, -12, 0), atlas="A", densite=.7, niv=3)
    return L
