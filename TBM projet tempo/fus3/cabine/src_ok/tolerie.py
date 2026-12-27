# -*- coding: utf-8 -*-
"""Tolerie du fuselage : panneaux, cadres, joints et vis poses sur la surface de reference (surface_fuselage.py = S).

Tout se dessine a plat sur une Carte : (u, a) en pouces, vu de l'EXTERIEUR, nez en haut (a vers le haut), u vers la droite de l'observateur.
  flanc gauche : u croit vers le toit ; flanc droit : u croit vers le ventre ; toit : u croit vers la droite de l'avion ; ventre : u croit vers la gauche.
u est la longueur d'arc de la section depuis l'angle theta0 de la carte : les distances a plat sont celles de la tole (a 3 % pres).

  c = Carte(90)                                   # origine sur le flanc gauche (degres ; 0 = toit, -90 = flanc droit, 180 = ventre)
  C = c.flanc(contour_y_a)                        # contour releve en (a, y) sur ce flanc -> (u, a)
  tole("PORTE_PEAU", c, C, trous=[...], d0=-.06)  # objet Blender : face, dos, chants, normales exactes, UV en pouces
  moulure(c, C, [(e, d), ...])                    # Piece : anneau de section donnee (e = ecart hors du contour, d = hauteur hors de la peau), pour cadres, feuillures et joints
  le_long(C, pas, e) puis reperes(c, P, d)        # semis de vis ou de rivets
Les parties pures (Carte, contours) marchent aussi hors de Blender."""
import os, math
import numpy as np
import surface_fuselage as S
try:
    import bpy
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    from geo import Piece, matiere, IN
except Exception:                                 # hors de Blender : seulement les calculs a plat
    bpy = None
ICI = os.path.dirname(os.path.abspath(__file__)); PI = math.pi


# ------------------------------------------------------------------ developpement de la peau
_T = None


def _table():
    """longueur d'arc depuis le sommet : TH (0..pi), A croissant, U[i, j] ; gardee dans developpement.npz (refaite si la surface change)."""
    global _T
    if _T is None:
        f = os.path.join(ICI, "developpement.npz"); src = [os.path.join(ICI, x) for x in ("surface_fuselage.py", "verriere.npz", "raccord.npz")]
        if os.path.exists(f) and os.path.getmtime(f) >= max(os.path.getmtime(x) for x in src):
            z = np.load(f); _T = (z["TH"], z["A"], z["U"])
        else:
            TH = np.linspace(0, PI, 361); A = np.linspace(-404.0, S.A_CAPOT, 663); P = S.point(TH[:, None], A[None, :]); U = np.r_[np.zeros((1, len(A))), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), axis=0)]; _T = (TH, A, U)
            try:
                g = f + ".%d.tmp.npz" % os.getpid(); np.savez(g, TH=TH, A=A, U=U); os.replace(g, f)
            except OSError:
                pass
    return _T


def tour(th):
    """angle ramene entre -pi et pi."""
    return (np.asarray(th, float) + PI) % (2 * PI) - PI


def _colonnes(a):
    TH, A, U = _table(); v = np.clip((np.asarray(a, float) - A[0]) / (A[1] - A[0]), 0, len(A) - 1.0001); j = v.astype(int); return TH, U, j, v - j


def demi(a):
    """demi-perimetre de la section."""
    TH, U, j, t = _colonnes(a); return U[-1, j] * (1 - t) + U[-1, j + 1] * t


def _long(th, a):
    """longueur d'arc signee depuis le sommet, positive vers la gauche ; th reel, continu au-dela de pi."""
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); s = np.where(th < 0, -1.0, 1.0); g = np.abs(th); r = g > PI; g = np.where(r, 2 * PI - g, g); TH, U, j, t = _colonnes(a); x = np.clip(g / (TH[1] - TH[0]), 0, len(TH) - 1.0001); i = x.astype(int); f = x - i
    v = (U[i, j] * (1 - f) + U[i + 1, j] * f) * (1 - t) + (U[i, j + 1] * (1 - f) + U[i + 1, j + 1] * f) * t; return s * np.where(r, 2 * demi(a) - v, v)


def _angle(l, a):
    """inverse de _long."""
    l, a = np.broadcast_arrays(np.asarray(l, float), np.asarray(a, float)); fo = l.shape; l = l.ravel(); a = a.ravel(); s = np.where(l < 0, -1.0, 1.0); g = np.abs(l); H = demi(a); r = g > H; g = np.where(r, 2 * H - g, g); out = np.empty(len(l)); TH, U, j, t = _colonnes(a)
    for k in range(0, len(l), 20000):
        q = slice(k, k + 20000); C = U[:, j[q]] * (1 - t[q]) + U[:, j[q] + 1] * t[q]; i = np.clip((C < g[q]).sum(0) - 1, 0, len(TH) - 2); n = np.arange(C.shape[1]); d = C[i + 1, n] - C[i, n]; out[q] = TH[i] + (g[q] - C[i, n]) / np.maximum(d, 1e-9) * (TH[1] - TH[0])
    return (s * np.where(r, 2 * PI - out, out)).reshape(fo)


class Carte:
    """Plan de travail tangent a la peau, d'origine theta0 (degres) : u = 0 sur la ligne theta = theta0."""

    def __init__(self, theta0=90.0):
        self.t0 = math.radians(theta0)

    def u(self, th, a):
        th = np.asarray(th, float); th = self.t0 + tour(th - self.t0); return _long(np.full(np.shape(a), self.t0) if np.ndim(a) else self.t0, a) - _long(th, a)

    def theta(self, u, a):
        return _angle(_long(np.full(np.shape(a), self.t0) if np.ndim(a) else self.t0, a) - np.asarray(u, float), a)

    def de_theta(self, P):
        """contour (theta, a) -> (u, a)."""
        P = np.asarray(P, float); return np.stack([self.u(P[:, 0], P[:, 1]), P[:, 1]], 1)

    def flanc(self, P, cote=None):
        """contour (a, y) releve de cote -> (u, a). cote : +1 gauche, -1 droite (par defaut celui de la carte)."""
        P = np.asarray(P, float); c = cote or (1 if math.sin(self.t0) >= 0 else -1); return self.de_theta(np.stack([S.theta_y(P[:, 1], P[:, 0], c), P[:, 0]], 1))

    def dessus(self, P):
        """contour (x, a) vu de dessus -> (u, a)."""
        P = np.asarray(P, float); return self.de_theta(np.stack([S.theta_x(P[:, 0], P[:, 1]), P[:, 1]], 1))

    def dessous(self, P):
        """contour (x, a) vu de dessous -> (u, a)."""
        P = np.asarray(P, float); return self.de_theta(np.stack([S.theta_x(P[:, 0], P[:, 1], True), P[:, 1]], 1))

    def de_points(self, P):
        """points voisins de la peau (repere H) -> (u, a)."""
        P = np.asarray(P, float).reshape(-1, 3); return self.de_theta(np.stack([np.arctan2(P[:, 0], P[:, 1] - S.YC(P[:, 2])), P[:, 2]], 1))

    def point(self, P, d=0.0):
        """(u, a) -> points de la peau dans H, a la distance d hors de la peau."""
        P = np.asarray(P, float).reshape(-1, 2); th = tour(self.theta(P[:, 0], P[:, 1])); X = S.point(th, P[:, 1]); d = np.asarray(d, float)
        return X if d.ndim == 0 and d == 0 else X + (d[:, None] if d.ndim else d) * S.normale(th, P[:, 1])

    def normale(self, P):
        P = np.asarray(P, float).reshape(-1, 2); return S.normale(tour(self.theta(P[:, 0], P[:, 1])), P[:, 1])


# ------------------------------------------------------------------ contours a plat (n, 2), fermes sans repeter le premier point
def aire(C):
    C = np.asarray(C, float); D = np.roll(C, -1, 0); return .5 * float((C[:, 0] * D[:, 1] - D[:, 0] * C[:, 1]).sum())


def direct(C):
    """contour parcouru dans le sens direct vu de l'exterieur."""
    C = np.asarray(C, float); return C if aire(C) > 0 else C[::-1]


def arrondi(P, R, pas=.15):
    """polygone (n, 2) et rayons -> contour a coins arrondis."""
    P = np.asarray(P, float); n = len(P); R = [R] * n if np.ndim(R) == 0 else R; Q = []
    for i in range(n):
        p, q, r = P[i - 1], P[i], P[(i + 1) % n]; u = (p - q) / np.linalg.norm(p - q); v = (r - q) / np.linalg.norm(r - q); c = np.clip(u @ v, -1, 1); an = math.acos(c); ra = abs(R[i])
        if ra < 1e-6 or an > PI - 1e-3:
            Q.append(q[None]); continue
        t = ra / math.tan(an / 2); w = u + v; w /= np.linalg.norm(w); ce = q + w * ra / math.sin(an / 2); a, b = q + u * t, q + v * t; t0 = math.atan2(*(a - ce)[::-1]); d = tour(math.atan2(*(b - ce)[::-1]) - t0); k = max(3, int(abs(d) * ra / pas) + 2); g = t0 + d * np.linspace(0, 1, k); Q.append(ce + ra * np.stack([np.cos(g), np.sin(g)], 1))
    return np.concatenate(Q)


def serre(C, du=1.0, da=3.0, ferme=True):
    """subdivise les longs segments : au plus du en travers et da en long."""
    C = np.asarray(C, float); D = np.roll(C, -1, 0) if ferme else C[1:]; Q = []
    for p, q in zip(C, D):
        k = max(1, math.ceil(abs(q[0] - p[0]) / du), math.ceil(abs(q[1] - p[1]) / da)); Q.append(p + (q - p) * (np.arange(k) / k)[:, None])
    return np.concatenate(Q + ([] if ferme else [C[-1:]]))


def adoucit(C, pas=.55, sigma=.7):
    """contour ferme releve a la main -> courbe reguliere : points tous les 0,1 in, filtre gaussien le long du contour, puis un point tous les pas."""
    C = np.asarray(C, float); D = np.r_[C, C[:1]]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]; n = int(round(L[-1] / .1)); s = np.arange(n) * L[-1] / n; Q = np.stack([np.interp(s, L, D[:, i]) for i in (0, 1)], 1)
    m = int(4 * sigma / .1); w = np.exp(-.5 * (np.arange(-m, m + 1) * .1 / sigma) ** 2); w /= w.sum(); E = np.r_[Q[-m:], Q, Q[:m]]; Q = np.stack([np.convolve(E[:, i], w, "valid") for i in (0, 1)], 1); k = int(round(L[-1] / pas)); i = np.round(np.arange(k) * n / k).astype(int); return Q[i]


def propre(C, eps=.004):
    """retire les points confondus."""
    C = np.asarray(C, float); return C[np.linalg.norm(C - np.roll(C, 1, 0), axis=1) > eps]


def _dehors(C, ferme=True):
    """vecteurs de decalage unite (a droite du parcours direct = vers l'exterieur), avec onglet limite."""
    C = np.asarray(C, float)
    if ferme:
        e0, e1 = C - np.roll(C, 1, 0), np.roll(C, -1, 0) - C
    else:
        d = np.diff(C, axis=0); e0, e1 = np.r_[d[:1], d], np.r_[d, d[-1:]]
    e0 = e0 / np.maximum(np.linalg.norm(e0, axis=1, keepdims=True), 1e-9); e1 = e1 / np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-9); n0, n1 = np.stack([e0[:, 1], -e0[:, 0]], 1), np.stack([e1[:, 1], -e1[:, 0]], 1); m = n0 + n1; l = np.linalg.norm(m, axis=1, keepdims=True); m = m / np.maximum(l, 1e-9)
    return m / np.maximum((m * n0).sum(1, keepdims=True), .5)


def decale(C, d, ferme=True):
    """contour decale de d vers l'exterieur (d < 0 : vers l'interieur) ; meme nombre de points. Le contour doit etre direct."""
    return np.asarray(C, float) + d * _dehors(C, ferme)


def dedans(P, C):
    """points P a l'interieur du contour C (regle pair-impair)."""
    P = np.asarray(P, float); A = np.asarray(C, float); B = np.roll(A, -1, 0); r = np.zeros(len(P), bool)
    for k in range(0, len(P), 20000):
        p = P[k:k + 20000]; m = (A[:, 1][None] > p[:, 1:2]) != (B[:, 1][None] > p[:, 1:2]); dy = B[:, 1] - A[:, 1]; dy = np.where(np.abs(dy) < 1e-12, 1e-12, dy); x = A[:, 0] + (p[:, 1:2] - A[:, 1]) * (B[:, 0] - A[:, 0]) / dy; r[k:k + 20000] = ((m & (p[:, :1] < x)).sum(1) % 2) == 1
    return r


def distance(P, C, ferme=True):
    """distance de points a une ligne."""
    P = np.asarray(P, float); C = np.asarray(C, float); A, B = (C, np.roll(C, -1, 0)) if ferme else (C[:-1], C[1:]); D = B - A; l = (D ** 2).sum(1) + 1e-12; out = np.empty(len(P))
    for k in range(0, len(P), 8000):
        p = P[k:k + 8000]; t = np.clip(((p[:, None] - A) * D).sum(2) / l, 0, 1); out[k:k + 8000] = np.linalg.norm(p[:, None] - (A + t[..., None] * D), axis=2).min(1)
    return out


def longueur(C, ferme=True):
    C = np.asarray(C, float); D = np.diff(np.r_[C, C[:1]] if ferme else C, axis=0); return np.r_[0, np.cumsum(np.linalg.norm(D, axis=1))]


def au_long(C, s, ferme=True):
    """points d'une ligne aux abscisses curvilignes s."""
    Q = np.r_[C, C[:1]] if ferme else np.asarray(C, float); L = longueur(C, ferme); s = np.asarray(s, float); s = s % L[-1] if ferme else s; return np.stack([np.interp(s, L, Q[:, i]) for i in (0, 1)], 1)


def le_long(C, pas, e=0.0, ferme=True, debut=0.0, fin=None):
    """semis regulier le long du contour decale de e : le pas est ajuste pour tomber juste. debut, fin : marges aux deux bouts d'une ligne ouverte."""
    Q = decale(C, e, ferme) if e else np.asarray(C, float); L = longueur(Q, ferme)[-1]
    if ferme:
        n = max(1, round(L / pas)); return au_long(Q, debut + np.arange(n) * L / n, True)
    fin = debut if fin is None else fin; n = max(1, round((L - debut - fin) / pas)); return au_long(Q, np.linspace(debut, L - fin, n + 1), False)


def bande(C, largeur, bout=True):
    """ruban de largeur donnee autour d'une ligne ouverte : contour ferme (couvre-joint, corniere, gouttiere)."""
    g, d = decale(C, largeur / 2, False), decale(C, -largeur / 2, False); return direct(np.r_[g, d[::-1]])


# ------------------------------------------------------------------ objets Blender
def _objet(nom, V, F, N, UV, M):
    """V en pouces dans H, F triangles ou quadrangles, N et UV par coin, M finition par face."""
    me = bpy.data.meshes.new(nom); V = np.asarray(V, float); me.from_pydata(np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1).__mul__(IN).tolist(), [], [tuple(int(i) for i in f) for f in F]); noms = list(dict.fromkeys(M))
    for x in noms:
        me.materials.append(matiere(x))
    me.polygons.foreach_set("material_index", [noms.index(x) for x in M]); me.polygons.foreach_set("use_smooth", [True] * len(F)); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", np.asarray(UV, np.float32).ravel()); me.update(); N = np.asarray(N, float); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    me.normals_split_custom_set(np.stack([N[:, 0], -N[:, 2], N[:, 1]], 1).tolist()); me.update(); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o["normales"] = "champ"; return o


def _sans_eclats(V, T, k, dedans_, B):
    """garde les triangles du domaine et retourne l'arete longue des triangles plats (trois points de bord alignes), sinon le bord se decoud."""
    e = np.array([1, k]); W = V * e; a, b, c = W[T[:, 0]], W[T[:, 1]], W[T[:, 2]]; s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); T = T.copy(); T[s < 0] = T[s < 0][:, ::-1]; s = np.abs(s)
    l = np.max([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1), np.linalg.norm(a - c, axis=1)], axis=0); plat = s / np.maximum(l, 1e-12) < 2e-4; m = V[T].mean(1); g = dedans_(m, B[0])
    for t in B[1:]:
        g &= ~dedans_(m, t)
    bord = set(); o = 0
    for x in B:
        n = len(x); bord |= {(o + i, o + (i + 1) % n) for i in range(n)}; o += n
    L = [tuple(int(i) for i in t) for t in T[g & ~plat]]; P = [tuple(int(i) for i in t) for t in T[plat]]
    for t in P:                                   # sommet du milieu q, arete longue p-r : le voisin de l'arete longue est coupe en deux par q
        q = max(range(3), key=lambda i: np.linalg.norm(W[t[(i + 1) % 3]] - W[t[(i + 2) % 3]])); m_, p, r = t[q], t[(q + 1) % 3], t[(q + 2) % 3]
        for i, f in enumerate(L):
            if p in f and r in f and m_ not in f:
                z = [x for x in f if x not in (p, r)][0]; j = f.index(p)
                L[i] = (p, m_, z) if f[(j + 1) % 3] == r else (p, z, m_); L.append((m_, r, z) if f[(j + 1) % 3] == r else (r, m_, z)); break
    return np.array(L, int)


def triangule(C, trous=(), maille=(1.4, 3.6), aretes=()):
    """Triangule le domaine borne par C moins les trous, dans (u, a). aretes : lignes ouvertes a respecter (pliures, coupures d'UV). Rend points, triangles, et l'indice des points des contours."""
    mu, ma = maille; k = mu / ma; B = [direct(C)] + [direct(t)[::-1] for t in trous]; P = np.concatenate(B); E = []; o = 0
    for b in B:
        n = len(b); E += [(o + i, o + (i + 1) % n) for i in range(n)]; o += n
    nb = o; L = []
    for l in aretes:
        l = np.asarray(l, float); L.append(l); E += [(o + i, o + i + 1) for i in range(len(l) - 1)]; o += len(l)
    x0, y0 = B[0].min(0); x1, y1 = B[0].max(0); gx = np.arange(x0 - mu, x1 + mu, mu); gy = np.arange(y0 - ma, y1 + ma, ma * .866); X, Y = np.meshgrid(gx, gy); X = X + (np.arange(len(gy)) % 2)[:, None] * mu / 2; G = np.stack([X.ravel(), Y.ravel()], 1)
    G = G[dedans(G, B[0])] if len(G) else G
    for t in B[1:]:
        G = G[~dedans(G, t)]
    e = np.array([1, k])
    for b in B:
        if len(G): G = G[distance(G * e, b * e) > .52 * mu]
    for l in L:
        if len(G): G = G[distance(G * e, l * e, False) > .52 * mu]
    A = np.concatenate([P] + L + [G]); r = delaunay_2d_cdt([Vector((float(x), float(y * k))) for x, y in A], E, [], 0, 1e-7, True); V = np.array([(v[0], v[1] / k) for v in r[0]]); T = np.array([f for f in r[2]], int); ori = r[3]
    T = _sans_eclats(V, T, k, dedans, B)
    ou = np.full(len(A), -1)
    for i, q in enumerate(ori):
        for j in q: ou[j] = i
    b = [ou[sum(len(x) for x in B[:i]):sum(len(x) for x in B[:i + 1])] for i in range(len(B))]; pl = np.zeros(len(V), bool)
    for i, q in enumerate(ori):
        pl[i] = any(nb <= j < nb + sum(len(l) for l in L) for j in q)
    if L and len(V) > 1500:                       # bouts des pliures et des aretes : les points du contour tout proches appartiennent aussi au pli
        bo = np.array(b[0]); ex = np.array([l[i] for l in L for i in (0, -1)]); pl[bo[np.linalg.norm(V[bo][:, None] - ex[None], axis=2).min(1) < .32]] = True
    return V, T, b, pl


def _accroche(C, L, tol=.12):
    """insere dans le contour ferme C les bouts des lignes L qui arrivent a moins de tol du bord."""
    C = np.asarray(C, float)
    for l in L:
        for q in (np.asarray(l[0], float), np.asarray(l[-1], float)):
            B = np.roll(C, -1, 0); d = B - C; t = np.clip(((q - C) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1); P = C + t[:, None] * d; e = np.linalg.norm(P - q, axis=1); i = int(np.argmin(e))
            if e[i] < tol and min(np.linalg.norm(q - C[i]), np.linalg.norm(q - B[i])) > .03: C = np.insert(C, i + 1, q, axis=0)
    return C


def _bouts(l, K, tol=.05):
    """remet le bout d'une ligne exactement sur le point de contour voisin."""
    l = np.array(l, float)
    for i in (0, -1):
        for c in K:
            e = np.linalg.norm(c - l[i], axis=1); j = int(np.argmin(e))
            if e[j] < tol: l[i] = c[j]; break
    return l


def tole(nom, carte, contour, trous=(), d0=-.05, d1=0.0, maille=(1.4, 3.6), biseau=.02, fin="fuselage_ext", fin_dos="primaire_vert", fin_chant=None, dos=True, aretes=(), pliures=(), coupes=(), bord=(1.0, 3.0), decalage=None):
    """Panneau de tole pose sur la peau : face a la hauteur d1, dos a la hauteur d0, chants et petit arrondi de bord. Rend un objet Blender (normales exactes, UV = (u, a) en pouces).
    contour, trous : (u, a), fermes ; aretes : lignes a respecter dans le maillage ; pliures : lignes ou la surface a une arete vive (couture basse du pare-brise) ; coupes : valeurs de a ou couper l'ilot d'UV (un ilot fait 140 in au plus)
    dos=False : pas de face arriere (tole vue d'un seul cote : objet a declarer ouvert=1). decalage(P (n, 2)) : hauteur supplementaire de la face (bossage, enfoncement)."""
    C = serre(propre(direct(contour)), *bord); H = [serre(propre(direct(t)), *bord) for t in trous]; lig = [np.asarray(l, float) for l in list(aretes) + list(pliures)]; C = _accroche(C, lig); H = [_accroche(t, lig) for t in H]; b = min(max(biseau, .003), .45 * abs(d1 - d0)); Ci = decale(C, -b); Hi = [decale(t, b) for t in H]; fin_chant = fin_chant or fin
    lig = [_bouts(l, [Ci] + Hi) for l in lig]
    for a0 in coupes:
        u0, u1 = C[:, 0].min() - 1, C[:, 0].max() + 1; x = np.arange(u0, u1 + maille[0] * .5, maille[0] * .5); q = np.stack([x, np.full(len(x), a0)], 1); g = dedans(q, Ci)
        for t in Hi:
            g &= ~dedans(q, t)
        g &= np.min([distance(q, z) for z in [Ci] + Hi], axis=0) > .05; s = np.split(np.arange(len(q)), np.nonzero(np.diff(g.astype(int)))[0] + 1); lig += [q[i] for i in s if g[i[0]] and len(i) > 1]
    P, T, bo, sur = triangule(Ci, Hi, maille, lig); th = tour(carte.theta(P[:, 0], P[:, 1])); X = S.point(th, P[:, 1]); N = S.normale(th, P[:, 1]); h = np.full(len(P), float(d1)) + (decalage(P) if decalage is not None else 0.0); V = [X + h[:, None] * N]; F = [T]; c = P[T]; NC = N[T].copy()
    if len(pliures):                              # de part et d'autre d'une pliure, chaque face garde la normale de son cote
        m = sur[T]; ce = c.mean(1, keepdims=True); q = (c + (ce - c) * .12)[m]; NC[m] = S.normale(tour(carte.theta(q[:, 0], q[:, 1])), q[:, 1])
    zo = np.searchsorted(np.sort(np.asarray(coupes, float)), c[..., 1].mean(1)) if len(coupes) else np.zeros(len(T), int); UV = [(c + np.stack([zo * 400.0, zo * 0.0], 1)[:, None]).reshape(-1, 2)]; NN = [NC.reshape(-1, 3)]; M = [fin] * len(T); n = len(P); quads = []; qn = []; qu = []; qm = []
    if dos:
        V.append(X + d0 * N); F.append(T[:, ::-1] + n); NN.append(-N[T[:, ::-1]].reshape(-1, 3)); w = P[T[:, ::-1]]; UV.append(np.stack([-w[..., 0] + 2000 - zo[:, None] * 400.0, w[..., 1]], -1).reshape(-1, 2)); M += [fin_dos] * len(T); n *= 2
    dec = 0
    for bi, ext, sens in [(bo[0], C, 1)] + [(bo[i + 1], H[i][::-1], -1) for i in range(len(H))]:
        # ext est parcouru comme la frontiere du domaine : la matiere est a gauche
        k = len(ext); de = _dehors(ext); the = tour(carte.theta(ext[:, 0], ext[:, 1])); Xe, Ne = S.point(the, ext[:, 1]), S.normale(the, ext[:, 1]); e2 = ext + de * .02; Xd = S.point(tour(carte.theta(e2[:, 0], e2[:, 1])), e2[:, 1]) - Xe; Xd -= (Xd * Ne).sum(1, keepdims=True) * Ne; Xd /= np.maximum(np.linalg.norm(Xd, axis=1, keepdims=True), 1e-9)
        he = float(d1) + (decalage(ext) if decalage is not None else np.zeros(k)); i0 = n; V.append(Xe + (he - b)[:, None] * Ne); n += k
        bd = b if dos else 0.0; i1 = n; V.append(Xe + (d0 + bd) * Ne); n += k; L = longueur(ext); j = (np.arange(k) + 1) % k
        dl = np.floor(L[:-1] / 90.0) * 500.0
        for (A, NA, hA), (B, NB, hB), fi in (((bi, N[bi], 0.0), (np.arange(k) + i0, Xd, b), fin), ((np.arange(k) + i0, Xd, b), (np.arange(k) + i1, Xd, float(np.mean(he)) - d0 - bd), fin_chant)):
            if hB - hA < 1e-6:
                continue
            for i in range(k):
                l = j[i]; quads.append((A[i], B[i], B[l], A[l])); qn += [NA[i], NB[i], NB[l], NA[l]]; o_ = 6000 + dec * 700 + dl[i]; qu += [(o_ + L[i], -hA), (o_ + L[i], -hB), (o_ + L[i + 1], -hB), (o_ + L[i + 1], -hA)]; qm.append(fi)
        if dos:                                   # biseau du dos
            di = np.array(bi) + len(P)
            for i in range(k):
                l = j[i]; quads.append((i1 + i, di[i], di[l], i1 + l)); qn += [Xd[i], -Ne[i], -Ne[l], Xd[l]]; o_ = 6000 + dec * 700 + dl[i]; qu += [(o_ + L[i], -3.0), (o_ + L[i], -3.0 - b), (o_ + L[i + 1], -3.0 - b), (o_ + L[i + 1], -3.0)]; qm.append(fin_chant)
        dec += 1
    F = [tuple(f) for g in F for f in g] + quads; o = _objet(nom, np.concatenate(V), F, np.concatenate(NN + [np.array(qn).reshape(-1, 3)]), np.concatenate(UV + [np.array(qu, float).reshape(-1, 2)]), M + qm)
    if not dos:
        o["ouvert"] = 1
    return o


def moulure(carte, contour, profil, fin="joint_noir", ferme=True, boucle=True, fins=None, bord=(1.0, 3.0), bouts=True):
    """Solide de section constante qui suit un contour pose sur la peau : cadres, feuillures, joints, gouttieres.
    profil : [(e, d), ...] ; e = ecart vers l'exterieur du contour (negatif : vers l'interieur), d = hauteur hors de la peau (negatif : dans le fuselage).
    ferme : le contour est une boucle ; boucle : le profil est ferme (solide). fins : une finition par segment de profil."""
    C = np.asarray(contour, float); C = serre(propre(direct(C)) if ferme else C, *bord, ferme); k, m = len(C), len(profil); W = _dehors(C, ferme); V = []
    for e, d in profil:
        V.append(carte.point(C + e * W, d))
    V = np.stack(V, 1).reshape(-1, 3); L = longueur(C, ferme); pr = np.asarray(profil, float); pp = np.r_[pr, pr[:1]] if boucle else pr; H = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pp, axis=0), axis=1))]; F, UV, M = [], [], []; ns = m if boucle else m - 1
    # sens : un profil parcouru dans le sens direct (e a droite, d en haut) donne des faces tournees vers l'exterieur du solide
    s = .5 * float((pp[:-1, 0] * pp[1:, 1] - pp[1:, 0] * pp[:-1, 1]).sum()) if boucle else 1.0
    for i in range(k if ferme else k - 1):
        j = (i + 1) % k; b = math.floor(L[i] / 90.0) * 500.0
        for q in range(ns):
            r = (q + 1) % m; f = (i * m + q, j * m + q, j * m + r, i * m + r); u = [(b + L[i], H[q]), (b + L[i + 1], H[q]), (b + L[i + 1], H[q + 1]), (b + L[i], H[q + 1])]
            if s > 0:
                f, u = f[::-1], u[::-1]
            F.append(f); UV.append(u); M.append(fins[q] if fins else fin)
    if not ferme and boucle and bouts:
        for i, sg in ((0, 1), (k - 1, -1)):
            f = [i * m + q for q in range(m)]; u = [(9000 + sg * 40 + x, y) for x, y in profil]; f, u = (f, u) if (sg > 0) == (s > 0) else (f[::-1], u[::-1]); F.append(tuple(f)); UV.append(u); M.append(fins[0] if fins else fin)
    p = Piece(); return p.ajoute(V, F, UV, M)


def reperes(carte, P, d=0.0, sens=None):
    """matrices 4x4 (origine sur la peau a la hauteur d, Z = normale sortante, X = direction sens dans le plan (u, a), par defaut vers l'avant)."""
    P = np.asarray(P, float).reshape(-1, 2); X, N = carte.point(P, d), carte.normale(P); s = np.array([0.0, 1.0] if sens is None else sens, float); s = np.broadcast_to(s, P.shape); Q = carte.point(P + s / np.linalg.norm(s, axis=1, keepdims=True) * .05, d) - X; Q -= (Q * N).sum(1, keepdims=True) * N; Q /= np.linalg.norm(Q, axis=1, keepdims=True); Y = np.cross(N, Q); M = np.zeros((len(P), 4, 4)); M[:, :3, 0], M[:, :3, 1], M[:, :3, 2], M[:, :3, 3], M[:, 3, 3] = Q, Y, N, X, 1; return M


def vis_fraisee(d=.31, fin="visserie", empreinte="croix", h=.004, prof=.055, n=16, trou=0.0, fond="fond_vis"):
    """Vis a tete fraisee affleurante : face a z = h au-dessus de la peau, empreinte en creux. empreinte : croix (cruciforme), fente (quart de tour), torx, six (six pans creux). Une cinquantaine de triangles."""
    r = d / 2; A = np.linspace(0, 2 * PI, n, endpoint=False)
    if empreinte == "croix":
        l, w = .60 * r, .16 * r; E = np.array([(l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w), (-w, -l), (w, -l), (w, -w)])
    elif empreinte == "fente":
        l, w = .86 * r, .11 * r; E = np.array([(l, -w), (l, w), (-l, w), (-l, -w)])
    elif empreinte == "torx":
        t = np.linspace(0, 2 * PI, 12, endpoint=False); q = np.where(np.arange(12) % 2 == 0, .56 * r, .38 * r); E = np.stack([q * np.cos(t), q * np.sin(t)], 1)
    else:
        t = np.linspace(0, 2 * PI, 6, endpoint=False); E = .5 * r * np.stack([np.cos(t), np.sin(t)], 1)
    from geo import extrusion, tessellate_polygon
    p = Piece(); C = np.stack([np.cos(A), np.sin(A)], 1); b = .10 * r; I = C * (r - b); m = len(E); V = [(x, y, h) for x, y in I] + [(x, y, h) for x, y in E[::-1]] + [(x, y, h - .35 * b) for x, y in C * r] + [(x, y, -.02) for x, y in C * r] + [(x * .8, y * .8, h - prof) for x, y in E[::-1]]
    tri = tessellate_polygon([[Vector((x, y, 0)) for x, y in I], [Vector((x, y, 0)) for x, y in E[::-1]]]); F, U = [], []
    pl = [tuple(q[:2]) for q in V]
    for f in tri:
        a, b_, c = (pl[i] for i in f); s = (b_[0] - a[0]) * (c[1] - a[1]) - (b_[1] - a[1]) * (c[0] - a[0])
        if abs(s) > 1e-12:
            f = f if s > 0 else f[::-1]; F.append(tuple(f)); U.append([pl[i] for i in f])
    o1, o2, o3, o4 = n, n + m, 2 * n + m, 3 * n + m
    for i in range(n):
        j = (i + 1) % n; F.append((i, o2 + i, o2 + j, j)); U.append([pl[i], tuple(C[i] * r), tuple(C[j] * r), pl[j]]); F.append((o2 + i, o3 + i, o3 + j, o2 + j)); x0, x1 = i * d * PI / n + 5, (i + 1) * d * PI / n + 5; U.append([(x0, .03), (x0, 0), (x1, 0), (x1, .03)])
    for i in range(m):
        j = (i + 1) % m; F.append((o1 + i, o1 + j, o4 + j, o4 + i)); l = .05; U.append([(8 + i * l, 0), (8 + i * l + l, 0), (8 + i * l + l, prof), (8 + i * l, prof)])
    G = [tuple(E[::-1][i] * .8) for i in range(m)]; tr = tessellate_polygon([[Vector((x, y, 0)) for x, y in G]])
    for f in tr:
        a, b_, c = (G[i] for i in f); s = (b_[0] - a[0]) * (c[1] - a[1]) - (b_[1] - a[1]) * (c[0] - a[0])
        if abs(s) > 1e-12:
            f = f if s > 0 else f[::-1]; F.append(tuple(o4 + i for i in f)); U.append([(G[i][0] + 12, G[i][1]) for i in f])
    return p.ajoute(V, F, U, [fond if max(f) >= o4 else fin for f in F])


def seme(piece, matrices):
    """repete une piece sur une liste de reperes."""
    from geo import somme
    return somme([piece.T(M) for M in matrices])
