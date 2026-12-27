# -*- coding: utf-8 -*-
"""Bati-moteur du TBM 960 : arceau, bras, noeuds arriere (la barre du capot s'accroche dans leur bouche), rubans et colliers portes par les bras.
Mis a part de pieces_alentour.py le 25/12/2026 pour que la barre du capot et les tuyaux puissent etre refaits en meme temps. Memes releves : video de visite avant vol et PIM."""
import math
import numpy as np
from geo import *
from formes import *
import cotes_moteur as K

BLANC = "peinture_blanche"
S_ARCEAU = 35.25                                   # [V] plan de l'arceau du bati : 34,6 a 35,3 sur 865, 872, 877 et 906 ; il laisse passer le tube inox du haut
R_ARCEAU = 12.2
R_TUBE = .68; R_BRAS = .64; R_TRESSE = .25         # tubes du bati : arceau, bras ; [V] grosse tresse verte couchee dessus : 0,45 a 0,55 in de diametre (865, 872)
E_FIXATION = sum(K.E_ANNEAU) / 2                   # milieu de l'anneau de fixation du moteur : les silentblocs suivent le moteur


def V(x, y, s):
    return np.array(ps(x, y, s))


def droite(a, b, pas=9.0):
    a, b = np.array(a, float), np.array(b, float); n = max(1, math.ceil(np.linalg.norm(b - a) / pas))
    return np.array([a + (b - a) * i / n for i in range(n + 1)])


# ================================================================== bati moteur
def _struts(c):
    """Axes releves sur la video ; le bras superieur, le bras inferieur et le noeud se rejoignent juste devant la cloison."""
    b = polaire(R_ARCEAU, -36)                                                                                              # [V] bras superieur : anneaux poses sur 865, 872, 877 et 906, a 0,1-0,2 in ; bout arriere recule de 0,94 in vers le moteur (verifie sur quatre images) : le bras passe a cote du gros tube et degage sa bouche ; bras inferieur inchange, prolonge jusqu'au nouveau plan de l'arceau
    return dict(haut=(V(c * 11.42, 6.86, S_ARCEAU), V(c * 20.01, 10.30, 68.4)), bas=(V(c * 11.41, -4.19, S_ARCEAU), V(c * 20.98, 10.96, 70.9)), sol=(V(c * b[0], b[1], S_ARCEAU), V(c * 9.5, -12.6, 70.2)), noeud=(V(c * 20.65, 10.60, 65.67), V(c * 21.15, 10.45, 70.9)))


def _au(T, s):
    """Point et tangente d'un bras a la station s."""
    a, b = np.array(T[0]), np.array(T[1]); t = ((A_S - s) - a[2]) / (b[2] - a[2]); return a + (b - a) * t, norme(b - a)


def _contour_arceau():
    """Axe de l'arceau (x, y), ferme, de bas en bas par la gauche : dessus plat, coin en pente jusqu'au te, flancs a peine galbes, bas rond. Releve sur trois images de la video."""
    b = np.array(polaire(R_ARCEAU, -36)); P = [np.array([11.42, 6.86]), np.array([11.62, 2.2]), np.array([13.05, -3.1]), b]
    H = [tuple(q[:2]) for q in souple([(11.42, 6.86, 0), (10.43, 8.80, 0), (9.72, 9.92, 0), (8.86, 10.95, 0), (8.0, 11.52, 0), (7.1, 11.95, 0), (6.1, 12.20, 0), (4.7, 12.30, 0)], 1.1)]                    # [V] te et coin : 865 et 872, a 0,15 in l'une de l'autre
    F_ = [tuple((1 - t) ** 3 * P[3] + 3 * t * (1 - t) ** 2 * P[2] + 3 * t * t * (1 - t) * P[1] + t ** 3 * P[0]) for t in np.linspace(0, 1, 12)[:-1]]
    G = [polaire(R_ARCEAU, a) for a in np.linspace(-90, -36, 13)[:-1]] + F_ + H + [(2.75, 12.28), (0.0, 12.28)]; return np.array(G + [(-x, y) for x, y in G[-2::-1]])


def _arc(th):
    """Point de l'arceau vu du centre sous l'angle th, tangente et distance au centre."""
    C = _contour_arceau(); a = np.unwrap(np.arctan2(C[:, 1], C[:, 0])); a = a - 2 * math.pi * round((a[0] + math.pi / 2) / (2 * math.pi)); t = math.radians((th + 90) % 360 - 90); r = float(np.interp(t, a, np.hypot(C[:, 0], C[:, 1]))); f = lambda u: np.array([math.cos(u), math.sin(u)]) * float(np.interp(u, a, np.hypot(C[:, 0], C[:, 1])))
    d = norme(np.array([*(f(t + .02) - f(t - .02)), 0.0])); return np.array([r * math.cos(t), r * math.sin(t), A_S - S_ARCEAU]), d, r


def _sur_bras(T, s, phi, d):
    """Point a la distance d de l'axe du bras gauche T, station s ; phi : angle compte du dessus, positif vers le moteur."""
    q, t = _au(T, s); m = norme(np.cross((0, 1, 0), t)); m = m if m[0] < 0 else -m; u = np.cross(t, m); u = u if u[1] > 0 else -u; a = math.radians(phi); return q + (u * math.cos(a) + m * math.sin(a)) * d


def _tresse_bras():
    """Axe de la grosse tresse verte : devant l'arceau, par-dessus le te, puis le bras superieur gauche jusqu'a la cloison."""
    H = _struts(1)["haut"]; d = R_BRAS + R_TRESSE + .015; b = lambda s, phi: _sur_bras(H, s, phi, d)

    def a(th, dev, deh):                                                                                                      # contre l'arceau : dev vers le nez, deh vers l'exterieur
        q, t, _ = _arc(th); e = norme(np.cross(t, (0, 0, 1))); e = e if e @ q > 0 else -e; return q + e * deh + np.array([0, 0, dev])
    e = R_TUBE + R_TRESSE + .015                                                                                              # [E] de la droite jusqu'au coin gauche, cachee derriere l'arceau sur toutes les images ; [V] ensuite (865, 872, 873, 880, 906)
    return [a(th, e + (.10 if th > 150 else 0), -.35 if th > 110 else 0) for th in (172, 160, 146, 130, 114, 99, 84, 69, 57)] + [a(47, .72, .76), a(37.5, -.03, e), V(11.88, 8.42, 36.42), V(11.92, 8.22, 37.7), b(40.7, 42), b(43.0, 42), b(45.05, 55), b(46.6, 85), b(48.2, 98), b(50.9, 98), b(52.6, 84), b(53.9, 52), b(55.2, 36), b(57.5, 33), b(61.15, 32), b(63.0, 31),
            V(18.95, 10.98, 64.2), V(17.95, 11.18, 64.75), V(16.75, 11.45, 65.0), V(15.6, 11.95, 65.3), V(15.15, 12.10, 65.45)]


def _coupe_axe(P, q, t):
    """Point ou la polyligne P traverse le plan (q, t), au plus pres de q."""
    P = np.asarray(P, float); h = (P - q) @ t; i = [k for k in range(len(P) - 1) if h[k] * h[k + 1] <= 0 and h[k] != h[k + 1]]
    return min((P[k] + (P[k + 1] - P[k]) * h[k] / (h[k] - h[k + 1]) for k in i), key=lambda x: float(np.linalg.norm(x - q)))


def _lien_commun(P, q, t, r1, r2=None, fin="nylon_bleu", l=.17, ep=.045, tete=35, **k_):
    """Collier de serrage qui prend a la fois un tube (point q, axe t, rayon r1) et la tresse d'axe P posee contre lui."""
    r2 = r2 or R_TRESSE; g = _coupe_axe(P, q, t); w = g - q; w = w - (w @ t) * t; k = float(np.linalg.norm(w)); M = repere(q, t, w); c = lambda e: enveloppe([(0, 0, r1 + e), (k, 0, r2 + e)], 24)
    p = extrusion(c(ep), -l / 2, l / 2, [c(.004)], fin).T(M); return p + boite((-.02, .15), (-.13, .13), (-l * .75, l * .75), fin=fin, chanfrein=.03).T(M @ tra(k, 0, 0) @ rot("Z", tete) @ tra(r2, 0, 0))


# ================================================================== soudures, trous
def en_piece(o):
    """Piece reprise d'un objet Blender (apres un percement) ; l'objet est jete."""
    me = o.data; M = np.linalg.inv(np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER); X = np.array([v.co for v in me.vertices]); X = (np.c_[X, np.ones(len(X))] @ M.T)[:, :3]; uv = me.uv_layers["UVMap"].data
    p = Piece().ajoute(X, [tuple(f.vertices) for f in me.polygons], [[tuple(uv[l].uv) for l in f.loop_indices] for f in me.polygons], [me.materials[f.material_index].name for f in me.polygons]); jette(o); return p


def _loin_axe(X, b, e):
    """Vecteurs de l'axe (b, e) vers les points X."""
    X = np.asarray(X, float) - b; return X - np.outer(X @ e, e)


def cordon(a, d, r, b, e, R, w=.13, n=32, garde=None, fin=BLANC, sens=1):
    """Cordon de soudure peint, la ou le tube (axe a + t d, rayon r) rejoint le tube (axe b, e, rayon R) : bourrelet doux a cheval sur les deux parois. sens = 1 : premier contact en venant de a. garde : fonction du point, pour n'en garder qu'une partie."""
    d, e = norme(d), norme(e); x = norme(np.cross(d, e)); y = np.cross(d, x); C, U1, U2, F1, F2 = [], [], [], [], []
    for k in range(n):
        f = 2 * math.pi * k / n; m = math.cos(f) * x + math.sin(f) * y; q = np.asarray(a, float) + r * m - b; u0, u1 = q - (q @ e) * e, d - (d @ e) * e; A, B, D = u1 @ u1, 2 * u0 @ u1, u0 @ u0 - R * R; dis = B * B - 4 * A * D
        if A < 1e-9 or dis < 0: C.append(None); continue
        t = (-B - sens * math.sqrt(dis)) / (2 * A); P = np.asarray(a, float) + r * m + d * t; h = norme(_loin_axe([P], b, e)[0])
        if garde and not garde(P): C.append(None); continue
        v = norme(np.cross(m, h)); g1, g2 = np.cross(v, m), np.cross(h, v); g1 = g1 if g1 @ h > 0 else -g1; g2 = g2 if g2 @ m > 0 else -g2; C.append((P, g1, g2, m, h))      # g1 : le long du tube, vers l'exterieur du raccord ; g2 : sur l'autre paroi
    k0 = next((k for k in range(n) if C[k] is None and C[(k + 1) % n] is not None), None); suite = [C[k] for k in range(n)] + [C[0]] if k0 is None else [q for q in (C[(k0 + 1 + j) % n] for j in range(n)) if q is not None]
    if len(suite) < 3: return Piece()
    a = np.asarray(a, float); pose_ = lambda X, o, t, R_: (lambda v: X - v + norme(v) * (R_ - .008))(_loin_axe([X], o, t)[0])                    # ramene un bord du cordon sur la paroi courbe du tube, un peu dedans
    H = ((1.0, .0), (.62, .20), (.33, .33), (.20, .62), (.0, 1.0)); V = np.array([[(lambda X: pose_(X, a, d, r) if j == 0 else pose_(X, b, e, R) if i == 0 else X)(P + w * (i * g1 + j * g2)) for i, j in H] for P, g1, g2, m, h in suite]); L = longueur([q[0] for q in suite]); F, UV = [], []; nh = len(H)
    for i in range(len(suite) - 1):
        for j in range(nh - 1): F.append((i * nh + j, i * nh + j + 1, (i + 1) * nh + j + 1, (i + 1) * nh + j)); UV.append([(L[i], j * w * .35), (L[i], (j + 1) * w * .35), (L[i + 1], (j + 1) * w * .35), (L[i + 1], j * w * .35)])
    f = F[0]; X = V.reshape(-1, 3); nf = np.cross(X[f[1]] - X[f[0]], X[f[3]] - X[f[0]]); P, g1, g2, m, h = suite[0]
    if nf @ (m + h) < 0: F = [q[::-1] for q in F]; UV = [q[::-1] for q in UV]
    return garde_sens(Piece().ajoute(X, F, UV, fin))


# ================================================================== le gros tube blanc ou s'accroche la barre du capot
RI_NOEUD, RE_NOEUD = .545, .605                    # paroi de 1,5 mm ; [V] diametre 1,21 in
R_TROU = .165                                      # trou de sortie du crochet, 0,33 in
CROCHET = ((-.163, -.35, .541), (.030, -.415, -.570), (-.010, -1.310, -.550))      # [V] tige verte, par rapport au centre de la bouche (x vers l'exterieur, y, z vers le nez) : bas de la barre, fond du tube au droit du trou, bout qui ressort (0,70 in dessous)


def crochet_noeud(c):
    """Points du crochet de la barre dans le repere du modele : (bas de la barre, fond du tube, bout)."""
    m = np.array(_struts(c)["noeud"][0], float); return [m + np.array([c * x, y, z]) for x, y, z in CROCHET]


def _noeud(c):
    """Gros tube ouvert vers l'avant : levre ronde, paroi visible, fond sombre, trou net perce dessous pour le crochet de la barre."""
    a, b = _struts(c)["noeud"]; L = float(np.linalg.norm(b - a)); i, e = RI_NOEUD, RE_NOEUD; k = "noir_satin"
    p = revolution([(3.1, 0), (3.1, i), (.15, i), (.05, i), (.012, i + .010), (0, i + .024), (0, e - .024), (.012, e - .008), (.05, e), (L, e), (L, 0)], 32, BLANC, seuil=60, fins=[k, k, BLANC] + [BLANC] * 7).T(repere(a, b - a, (0, -1, 0)))
    _, q, f = crochet_noeud(c); u = norme(f - q); o = objet(p, "noeud", souder=0); t = objet(revolution([(-.25, 0), (-.25, R_TROU), (1.0, R_TROU), (1.0, 0)], 24, BLANC).T(repere(q + u * .13, u)), "trou", souder=0); booleen(o, [t]); jette(t); nettoie(o, .3, lisse=50); return en_piece(o)


def _raccord_tubes(A, B, ra, rb, rho, s0=None, s1=69.7, e=.02, pas=.5, n=5):
    """Raccord soude de deux tubes blancs qui se rejoignent en biseau : deux gorges rondes tangentes aux deux parois, jointes a l'avant par un nez arrondi ; rien n'entre dans les tubes. A, B : lignes d'axe (points) ; rho : rayon des gorges. s0 : debut d'un gousset (la ou les tubes ne se touchent pas encore) ; sans s0, le cordon nait fin a l'endroit ou les tubes se touchent et s'elargit en 1,3 in."""
    A, B = np.asarray(A, float), np.asarray(B, float); m = norme(norme(A[1] - A[0]) + norme(B[1] - B[0])); w1 = float((A[-1] - A[0]) @ m)

    def coupe(P, w):
        i = next((i for i in range(len(P) - 1) if (P[i + 1] - A[0]) @ m >= w), len(P) - 2); d = P[i + 1] - P[i]; return P[i] + d * ((w - (P[i] - A[0]) @ m) / (d @ m)), norme(d)

    def pousse(X, o, t, r):                                                                                                    # pose un point sur le cylindre (o, t, r)
        z = _loin_axe([X], o, t)[0]; return X - z + norme(z) * r

    def section(w, h_, k=1.0):
        (a, ta), (b, tb) = coupe(A, w), coupe(B, w); D = float(np.linalg.norm(b - a)); x = (b - a) / D; y = np.cross(m, x); xa = ((ra + h_) ** 2 + D * D - (rb + h_) ** 2) / (2 * D); h2 = (ra + h_) ** 2 - xa * xa; h = math.sqrt(max(h2, 0)); G = []
        for v in (1, -1):
            C = a + x * xa + y * h * v; u0, u1 = norme(a - C), norme(b - C); an = math.acos(float(np.clip(u0 @ u1, -1, 1))); L = [C + h_ * (math.sin(an * (1 - t)) * u0 + math.sin(an * t) * u1) / math.sin(an) for t in np.linspace(0, 1, n)] if h > 0 else [a] * n
            L = [P - y * ((P - a) @ y) * (1 - k) for P in L]; L[0], L[-1] = pousse(L[0], a, ta, ra - .007), pousse(L[-1], b, tb, rb - .007); G.append((np.array(L), C))
        return h - h_, G, (a, ta), (b, tb)
    r_ = (lambda w, d: rho) if s0 else (lambda w, d: .035 + (rho - .035) * (lambda u: u * u * (3 - 2 * u))(min(max((w - d) / 1.3, 0), 1))); essais = np.linspace(0, w1, 4000)
    d = next(w for w in essais if A_S - coupe(A, w)[0][2] >= s0) if s0 else next(w for w in essais if section(w, .035)[0] > e); fin = next(w for w in essais if A_S - coupe(A, w)[0][2] >= s1); W = list(np.linspace(d, fin, max(3, math.ceil((fin - d) / pas) + 1))); W = W if s0 else [d, d + .22, d + .5] + [w for w in W if w > d + .7]
    S = [section(w, r_(w, d)) for w in W]; G0 = .045; nez = section(d, r_(d, d), .55 if s0 else .12); X, F, UV = [], [], []; L_ = np.r_[0, G0, G0 + np.array(W[1:]) - d]
    for v in (0, 1):                                                                                                          # les deux gorges
        R = [nez[1][v][0] - m * G0] + [s[1][v][0] for s in S]; T = np.array([0] + list(np.cumsum(np.linalg.norm(np.diff(R[1], axis=0), axis=1)))); o = len(X) * n; X += R; f = [(o + i * n + j, o + i * n + j + 1, o + (i + 1) * n + j + 1, o + (i + 1) * n + j) for i in range(len(R) - 1) for j in range(n - 1)]; g = [[(L_[i], T[j]), (L_[i], T[j + 1]), (L_[i + 1], T[j + 1]), (L_[i + 1], T[j])] for i in range(len(R) - 1) for j in range(n - 1)]
        q = np.array([R[2][n // 2 - 1], R[2][n // 2], R[3][n // 2 - 1]]); s_ = np.cross(q[1] - q[0], q[2] - q[0]) @ (S[1][1][v][1] - q[0]) > 0; F += f if s_ else [h[::-1] for h in f]; UV += g if s_ else [h[::-1] for h in g]
    X = list(np.concatenate(X)); P, Q = nez[1][0][0] - m * G0, nez[1][1][0] - m * G0; (a, ta), (b, tb) = nez[2], nez[3]; nc = 5; o = len(X)      # le nez : entre les deux gorges, sans passer dans les tubes
    for i in range(n):
        for j in range(nc):
            x = P[i] + (Q[i] - P[i]) * j / (nc - 1) - m * .035 * math.sin(math.pi * j / (nc - 1))
            for q, t, r in ((a, ta, ra - .03), (b, tb, rb - .03)):
                if 0 < j < nc - 1 and np.linalg.norm(_loin_axe([x], q, t)[0]) < r: x = pousse(x, q, t, r)
            X.append(x)
    f = [(o + i * nc + j, o + i * nc + j + 1, o + (i + 1) * nc + j + 1, o + (i + 1) * nc + j) for i in range(n - 1) for j in range(nc - 1)]; k = f[len(f) // 2]; s_ = np.cross(X[k[1]] - X[k[0]], X[k[3]] - X[k[0]]) @ m < 0; F += f if s_ else [h[::-1] for h in f]; UV += [[(.1 * (q % nc), .1 * (q // nc)) for q in h] for h in (f if s_ else [h[::-1] for h in f])]
    return garde_sens(Piece().ajoute(np.array(X), F, UV, BLANC))


def bati_moteur():
    """Berceau en tubes d'acier peints en blanc brillant : arceau, six bras, deux gros tubes ouverts vers l'avant ou s'accrochent les barres du capot, goussets et cordons de soudure, silentblocs et leurs vis."""
    C = _contour_arceau(); Z = A_S - S_ARCEAU; ib = [k for k in range(len(C)) if C[k][1] < -4.0]; k0, k1 = max(k for k in ib if C[k][0] > 0), min(k for k in ib if C[k][0] < 0 and k > len(C) // 2); X = lambda D: np.array([(x, y, Z) for x, y in D])      # le bas de l'arceau, sous les bras inferieurs, ne se voit pas : 16 cotes ; le reste 32
    p = garde_sens(balaye(allege(X(C[k0:k1 + 1]), 4.8, 3.6), R_TUBE, 32, BLANC, bouts=False)) + garde_sens(balaye(allege(X(np.vstack([C[k1:], C[1:k0 + 1]])), 9, 6), R_TUBE, 16, BLANC, bouts=False)); s_ = Piece()
    for c in (1, -1):
        T = _struts(c); N = T["noeud"]
        p = p + garde_sens(balaye(np.array([T["haut"][0], _au(T["haut"], 50.0)[0], T["haut"][1], V(c * 20.72, 10.46, 70.9)]), R_BRAS, 32, BLANC, bouts=False)) + garde_sens(balaye(droite(*T["bas"], 13), R_BRAS, 32, BLANC, bouts=False)) + garde_sens(balaye(droite(*T["sol"], 13), .55, 24, BLANC, bouts=False))
        p = p + _noeud(c); LB, LN, LH = [T["bas"][0], T["bas"][1]], [N[0], N[1]], [T["haut"][0], T["haut"][1], V(c * 20.72, 10.46, 70.9)]
        p = p + _raccord_tubes(LH, LN, R_BRAS, RE_NOEUD, .16, 66.10) + _raccord_tubes(LB, LN, R_BRAS, RE_NOEUD, .15) + _raccord_tubes(LH, LB, R_BRAS, R_BRAS, .11)      # [V] gousset blanc entre le gros tube et le bras a rubans, des s 65,9 ; gorges de soudure des trois tubes
        dh, dn, B0, B1 = LH[2] - LH[1], N[1] - N[0], *LB; loin = lambda P, b, e: np.linalg.norm(_loin_axe([P], b, norme(e))[0]); dessus = lambda P: 68.5 < A_S - P[2] < 70.6 and P[1] > _au(N, A_S - P[2])[0][1]      # le bras inferieur ressort entre les deux autres au ras de la cloison : cordon le long de l'arete
        p = p + cordon(B0, B1 - B0, R_BRAS, LH[1], dh, R_BRAS, .12, 48, lambda P: dessus(P) and loin(P, N[0], dn) > RE_NOEUD - .01, sens=-1) + cordon(B0, B1 - B0, R_BRAS, N[0], dn, RE_NOEUD, .12, 48, lambda P: dessus(P) and loin(P, LH[1], dh) > R_BRAS - .01, sens=-1)
        q, u = _au(T["bas"], 39.7); p = p + revolution([(-.06, .60), (0, .80), (.16, .80), (.22, .74), (1.35, .66), (1.42, .60)], 32, BLANC, seuil=35).T(repere(q, u))      # manchon a collerette du bras inferieur
        for n_, r0, nc in (("bas", R_BRAS, 32), ("sol", .55, 24)):                                                                         # manchons coniques soudes sur l'arceau
            q, u = _au(T[n_], S_ARCEAU); p = p + garde_sens(revolution([(.20, r0 + .20), (.55, r0 + .19), (1.9, r0 + .03), (2.0, r0 - .02)], nc, BLANC, seuil=50).T(repere(q, u))) + cordon(q + u * 3, -u, r0 + .195, q, _arc(math.degrees(math.atan2(q[1], q[0])))[1], R_TUBE, .11, 24)
        q, u = _au(T["haut"], S_ARCEAU); p = p + garde_sens(revolution([(.45, .90), (.74, .80), (.96, .71), (1.30, .656), (1.6, .63)], 32, BLANC, seuil=60).T(repere(q, u)))           # conge soude du bras superieur sur le te
        q, t, _ = _arc(math.degrees(math.atan2(T["bas"][0][1], T["bas"][0][0]))); p = p + revolution([(-1.05, .67), (-.95, .80), (.95, .80), (1.05, .67)], 32, BLANC).T(repere(q, t))
        D = C[(C[:, 0] > 5) & (C[:, 1] > -3)]; D = D[np.argsort(D[:, 1])]; Y = np.array([6.50, 6.56, 7.1, 7.7, 8.17, 8.25])                    # [V] te : fourreau de rayon 0,75, cordon de soudure a y 6,5 sous le bras
        p = p + balaye(np.array([V(c * float(np.interp(y, D[:, 1], D[:, 0])), y, S_ARCEAU) for y in Y]), [.70, .755, .75, .75, .75, .69], 32, BLANC)
        for s in (S_COLLERETTE - .265, S_COLLERETTE + .265):                                                                                              # double collerette blanche du bras superieur
            q, t = _au(T["haut"], s); p = p + revolution([(-.25, .632), (-.17, .78), (.17, .78), (.25, .632)], 32, BLANC, seuil=70).T(repere(q, t))
        q, t = _au(T["haut"], S_COLLERETTE); p = p + garde_sens(revolution([(-.20, .69), (.20, .69)], 32, BLANC).T(repere(q, t)))
        q, t = _au(T["bas"], 60.6); p = p + bombee(.13, "visserie").T(repere(q + norme((c * .92, -.38, .085)) * .62, (c * .92, -.38, .085)))      # [V] vis (18,76 ; 6,38 ; s 60,6)

        # ferrures arriere boulonnees sur la cloison
        for n_, rt, rb in (("noeud", RE_NOEUD, 1.24), ("sol", .55, 1.30)):                                                        # embase, puis manchon dans l'axe du tube et serre dessus : aucun jour entre les deux
            q, u = _au(T[n_], 70.62); M = repere((q[0], q[1], A_S - 70.95), (0, 0, 1)); s_ = s_ + revolution([(0, rb), (.30, rb), (.36, rb - .06), (.36, rt)], 24, "acier_usine", seuil=30).T(M) + aux(ecrou(.26, tige_=.18, n=14), [polaire(rb - .20, a) for a in (40, 130, 220, 310)], .36).T(M)
            s_ = s_ + revolution([(-.12, rt + .25), (.05, rt + .22), (.55, rt + .15), (1.02, rt + .12), (1.08, rt + .08), (1.09, rt - .01)], 24, "acier_usine", seuil=30).T(repere(q, -u))
    for th in (-2, 182):                                                                                                      # silentblocs : du plat de fixation du moteur a l'arceau, par l'echancrure du cone du plenum ; aucun au-dessus (l'arceau y est lisse sur la video)
        M = radial(E_FIXATION, th); R_ = _arc(th)[2]; k = (R_ - R_TUBE + .16 - 10.08) / 1.72; z = lambda u: 10.08 + (u - 10.08) * k; a = "acier_usine"
        s_ = s_ + bloc(rect(2.35, 2.35, .35), 9.63, 9.78, .03, a).T(M) + revolution([(9.74, 1.02), (10.02, 1.02), (10.08, .96), (10.08, .7)], 32, a).T(M) + aux(vis12(.17, "visserie", 12), [(x, y) for x in (-.90, .90) for y in (-.90, .90)], 9.78).T(M)
        s_ = s_ + revolution([(10.06, .92), (10.06 + .05 * k, 1.12), (10.06 + .14 * k, 1.20), (z(10.32), 1.20), (z(10.41), 1.13), (z(10.50), 1.20), (z(10.68), 1.20), (z(10.77), 1.12), (z(10.81), .92)], 32, "gaine_noire", seuil=70).T(M) + revolution([(z(10.79), .7), (z(10.79), .98), (z(10.82), 1.02), (z(11.02), 1.02), (z(11.12), .9), (z(11.80), .84)], 32, a, seuil=30).T(M)
        s_ = s_ + (ecrou(.38, tige_=.15, n=18) + revolution([(-.16, .62), (0, .62)], 24, a)).T(radial(S_ARCEAU + .19, th, R_ + R_TUBE + .02))
    return p, s_


# ================================================================== rubans, liens, colliers
# [V] bras superieur, stations relues le 25/12 sur le nouvel axe du bras, graduations posees sur 865, 874 et 877 (barre_capot/outils/stations.py), a 0,2 in : rubans (milieu, longueur, ligne de fin du ruban), liens (station, sens de la tete)
RUBANS_HAUT = ((45.11, .42, None), (48.05, .65, None), (50.25, .60, None), (53.33, .67, 150), (57.25, .71, None), (61.22, .62, 205), (65.15, .78, 160))
LIENS_HAUT = (40.56, 44.80, 47.15, 50.33, 52.75, 57.18, 60.87, 64.42)
S_COLLERETTE = 49.50                                                                                                         # [V] fente entre les deux collerettes blanches : 49,2 (877), 49,65 (874)


def lien(p, d, r, tete=(0, 1, 0), avec=None, l=.225, ep=.045, fin="nylon_bleu", queue=.0, vue=True, n=20):
    """Lien de serrage en nylon : boucle plate autour d'un tube (et d'une tresse, avec = (centre, rayon)), tete carree ou passe la bande, queue coupee qui depasse. vue = faux : la tete est derriere, simplifiee."""
    M = repere(p, d, tete if avec is None else np.asarray(avec[0]) - p); cc = [(0, 0, r)]
    for w in [] if avec is None else [np.asarray(avec[0]) - p + np.asarray(k) for k in (avec[2] if len(avec) > 2 else (np.zeros(3),))]: cc.append((float(w @ M[:3, 0]), float(w @ M[:3, 1]), avec[1]))
    a, b = (enveloppe([(x, y, k + e) for x, y, k in cc], n) for e in (ep, .004)); P = np.array(a); k = len(P); h = l / 2; t = norme(np.asarray(tete, float) - (np.asarray(tete, float) @ M[:3, 2]) * M[:3, 2]); t2 = np.array([t @ M[:3, 0], t @ M[:3, 1]]); i = int(np.argmax(P @ t2)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))]
    B = np.array([b[int(np.argmin([math.hypot(x - u, y - v) for u, v in b]))] for x, y in a]); X = np.concatenate([np.c_[B, np.full(k, -h)], np.c_[P, np.full(k, -h + .012)], np.c_[P, np.full(k, h - .012)], np.c_[B, np.full(k, h)]]); F, UV = [], []
    for c_ in range(3):
        for j in range(k): j2 = (j + 1) % k; F.append((c_ * k + j, c_ * k + j2, (c_ + 1) * k + j2, (c_ + 1) * k + j)); v0, v1 = ((0, ep), (ep, ep + l), (ep + l, 2 * ep + l))[c_]; UV.append([(L[j], v0), (L[j + 1], v0), (L[j + 1], v1), (L[j], v1)])
    q = garde_sens(Piece().ajoute(X, F, UV, fin)); m = P[i]; T2 = norme(np.array([-t2[1], t2[0], 0]))[:2]; Mt = np.eye(4); Mt[:3, 0], Mt[:3, 1], Mt[:3, 2], Mt[:3, 3] = (*T2, 0), (0, 0, 1), (*t2, 0), (*(m - t2 * (ep + .012)), 0)      # repere de la tete : x le long de la bande, y en travers, z vers l'exterieur
    q = q + (bloc(rect(.33, .32, .04, pas=45), .10, .205, .03, fin, trous=[rect(.10, .16, 0, .03)]) + bloc(rect(.33, .32, .04, pas=45), 0, .11, 0, fin)).T(Mt) if vue else q + bloc(rect(.32, .30), 0, .19, .03, fin).T(Mt)
    if queue: q = q + bloc([(-.02, -l * .44), (queue, -l * .44), (queue + .05, -l * .20), (queue + .05, l * .20), (queue, l * .44), (-.02, l * .44)], .075, .075 + ep, 0, fin).T(Mt @ tra(.12, 0, 0) @ rot("Y", -9))
    return q.T(M)


def _biais(TV, q, t):
    """Tresse coupee de biais par le plan d'un lien : (centre, rayon, decalages du cercle) ; la bande suit l'ovale et ne s'enfonce plus dans la tresse."""
    b = _coupe_axe(TV, q, t); i = int(np.clip(np.argmin(np.linalg.norm(TV - b, axis=1)), 1, len(TV) - 2)); w = norme(TV[i + 1] - TV[i - 1]); k = abs(float(w @ t)); d = w - (w @ t) * t; r = R_TRESSE + .012
    if k > .97: return b, r
    d = norme(d) * r * (1 / max(k, .5) - 1); return b, r, (-d, d)


def _ruban(X, s, l, r=R_BRAS, n=24, e=.014, fin="ruban_brun", ang=None):
    """Ruban brun enroule sur un bras : bords nets et minces, dernier tour qui finit sur une ligne en travers (ang : angle de cette ligne)."""
    (q, t), (p_, _) = _au(X, s - l / 2), _au(X, s + l / 2); l = float(np.linalg.norm(p_ - q)); M = repere(q, t); p = garde_sens(revolution([(0, r - .006), (0, r + e), (l, r + e), (l, r - .006)], n, fin, seuil=80)).T(M)
    if ang is not None:                                                                                                       # derniere epaisseur : un quart de tour, a peine plus haut
        A = [math.radians(ang + k) for k in (0, 15, 30, 45, 60)]; h = lambda k: r + e + (.011 if k < len(A) - 1 else -.004); b = [(h(i) * math.cos(a), h(i) * math.sin(a)) for i, a in enumerate(A)]; d = [((r + e - .006) * math.cos(a), (r + e - .006) * math.sin(a)) for a in A][::-1]
        p = p + extrusion(b + d, .022, l - .022, [], fin).T(M)
    return p


def rubans_bati():
    """Rubans PTFE bruns, liens bleus et colliers coussines noirs poses sur les bras ; la ligne inox que porte le bras inferieur gauche (a droite, rien : aucune ligne n'y est connue)."""
    p = Piece(); TV = souple(_tresse_bras(), .5); rb = R_BRAS + .016
    for c in (1, -1):
        T = _struts(c); H, B = T["haut"], T["bas"]
        for s, l, a in RUBANS_HAUT:
            p = p + _ruban(H, s, l, ang=a)
        if c > 0:
            for s in LIENS_HAUT:                                                                                              # [V] un meme lien serre le bras et la grosse tresse ; le dernier a sa tete tournee vers nous, celle des autres est derriere, contre la tresse. A droite, aucune tresse : aucun lien
                q, t = _au(H, s); p = p + lien(q, t, rb, (.97, .05, 0) if s > 64 else (-.6, 1, 0), _biais(TV, q, t), vue=s > 64)
            # [V] collier a patte et manchon de caoutchouc noir, entre les deux premiers liens (872, 880)
            q, t = _au(H, 42.83); p = p + collier(q, t, R_BRAS, (-.15, -1, .1), "gaine_noire", l=.62, lp=.46, ep=.11)
            q, t = _au(H, 43.55); p = p + garde_sens(revolution([(0, .62), (0, .79), (.05, .84), (.30, .86), (.44, .85), (.48, .80), (.56, .80), (.60, .85), (.80, .86), (1.03, .84), (1.09, .78), (1.09, .62)], 24, "gaine_noire", seuil=40).T(repere(q, t)))
        for s, l in ((51.80, .74), (52.60, .70)):                                                                             # [V] deux rubans presque bout a bout (865)
            p = p + _ruban(B, s, l)
        p = p + _ruban(B, 43.5, .7)
        if c > 0:
            q, t = _au(B, 43.4); p = p + lien(q, t, rb, (.7, .5, 0), queue=.22); q, t = _au(B, 45.9); p = p + collier(q, t, R_BRAS, (-.5, .8, 0), "gaine_noire", l=.80, lp=.5, ep=.15)
        for th in ((68.0, 88.0, 38.9) if c > 0 else (112.0, 141.1)):                                                          # liens de l'arceau
            q, t, _ = _arc(th); p = p + garde_sens(revolution([(-.42, R_TUBE - .004), (-.42, R_TUBE + .014), (.42, R_TUBE + .014), (.42, R_TUBE - .006)], 20, "ruban_brun").T(repere(q, t))) + lien(q, t, R_TUBE + .016, (.2 if th == 38.9 else 0, .2, 1), _biais(TV, q, t), vue=False, n=16)
        if c < 0: continue
        L = [(16.15, 4.75, 55.2), (16.50, 5.42, 56.7), (17.30, 6.42, 58.4), (17.85, 7.10, 59.95), (18.16, 7.90, 61.26), (18.46, 8.42, 62.4), (18.32, 8.62, 63.4), (17.90, 8.70, 64.7), (17.36, 9.0, 66.3), (17.2, 9.3, 68.3), (17.2, 9.3, 70.9)]
        LI = souple([V(*q) for q in L], .5)                                                                                    # [V] ligne inox : 865, 873, 877 (2 pixels) ; son depart, cache derriere le premier collier, est deduit
        for s, b in ((56.6, (17.01, 5.77, 56.53)), (61.4, (18.56, 7.72, 60.94))):                                              # colliers noirs, feuillard inox au milieu ; [V] boulons de leurs oreilles, qui tiennent la ligne inox
            q, t = _au(B, s); r = R_BRAS; b = V(c * b[0], b[1], b[2]); w = b - q; w = w - (w @ t) * t; k = float(np.linalg.norm(w)); M = repere(q, t, w); f_ = repere(b, M[:3, 1] * c, w)
            p = p + garde_sens((revolution([(-.44, r * .98), (-.44, r + .13), (-.38, r + .19), (-.10, r + .19), (-.075, r + .11)], 24, "gaine_noire", seuil=30) + revolution([(.075, r + .11), (.10, r + .19), (.38, r + .19), (.44, r + .13), (.44, r * .98)], 24, "gaine_noire", seuil=30)).T(M)) + garde_sens(revolution([(-.075, r + .10), (-.075, r + .14), (.075, r + .14), (.075, r + .10)], 24, "inox").T(M))
            p = p + (boite((r + .10, k + .19), (-.10, -.03), (-.17, .17), "inox", .02) + boite((r + .10, k + .19), (.03, .10), (-.17, .17), "inox", .02)).T(M) + (revolution([(.10, .27), (.15, .27), (.16, .24)], 20, "bronze") + ecrou(.25, .22, tige_=.26).T(tra(0, 0, .15)) + six_pans(.36, .15, fin="visserie", z0=-.27, deux_faces=True) + tige(-.2, .2, .11, 8, "visserie")).T(f_)
            g = _coupe_axe(LI, b, norme(LI[int(np.argmin(np.linalg.norm(LI - b, axis=1))) + 1] - LI[int(np.argmin(np.linalg.norm(LI - b, axis=1)))])); u = au_long(LI, max(.05, float(longueur(LI)[int(np.argmin(np.linalg.norm(LI - g, axis=1)))])))[1]
            p = p + tube(-.24, .24, .13, .27, 14, "gaine_noire", ch=0).T(repere(g, u)) + bloc(enveloppe([(0, 0, .16), (float(np.linalg.norm(g - b)) * .62, 0, .20)], 12), -.215, -.155, .01, "inox").T(repere(b, M[:3, 1] * c, g - b))
        p = p + balaye(allege(LI, 7, 4), .14, 12, "inox_tube") + (six_pans(.40, .5, fin="nickel", deux_faces=True) + revolution([(.45, .2), (.9, .2), (.95, .14)], 12, "nickel")).T(repere(V(*L[0]), V(*L[1]) - V(*L[0])))
    # le bout du crochet qui ressort sous le gros tube, son epingle et son cable sont des pieces de la barre (pieces_capot, tirant_porte)
    return p
