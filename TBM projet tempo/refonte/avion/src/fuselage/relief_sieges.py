# -*- coding: utf-8 -*-
"""Sieges passagers du TBM 960 : formes exactes du cuir (nappes) et relief peint dans la planche S.

Deux usages :
1. pieces_fus_sieges.py importe les FORMES (numpy seul : l'interprete de Blender suffit) et en tire les maillages ;
2. la passe de RELIEF, lancee entre la cuisson et la peinture de la planche S :
       <python avec numpy, scipy, Pillow> relief_sieges.py <dossier de travail> [cote]
   lit sieges_position.npy, retrouve pour chaque pixel sa place exacte sur les nappes, puis ajoute a sieges_normale.png, sieges_ao.png, sieges_orm.png et sieges_couleur.png
   les fronces, plis de tension, coutures, veines et ombres fines. Les cartes cuites d'origine sont gardees (sieges_*_cuite.png) : la passe se relance autant de fois qu'on veut.

Repere d'un siege (mm) : X vers la PAROI (l'allee est du cote X < 0), Y vers le haut depuis la moquette, Z vers l'avant du siege (0 : pli entre l'assise et le dossier ; 440 : bord avant de l'assise).
Le dossier est decrit dans son repere incline : X, h (le long du dos), f (perpendiculaire, vers l'avant) ; dossier_vers_siege() le pose.
Une nappe est une fonction S(t, q) : t le long du profil, q en travers. La maille, la normale et le relief sortent tous de la meme fonction : une couture dessinee tombe toujours sur le pli modele.

Sources : photos du vrai 960 (cockpit_d/cabine/images 03, 05, 10, 12, 20), cotes de faits_cabine.md 1.3. Procede repris des sieges du poste (cockpit_d/zones/sieges)."""
import math
import numpy as np

IN = 25.4
SOL = -15.6                                               # dessus de la moquette, en pouces du repere H


# ================================================================== petites fonctions
def u(v):
    v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def lisse(x, a, b):
    """0 avant a, 1 apres b, raccord doux (a > b : l'inverse)."""
    x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


def cloche(x, c, l):
    """1 en c, 0 au-dela de l, derivee nulle aux trois points."""
    x = np.clip(np.abs((np.asarray(x, float) - c) / l), 0, 1); return (1 - x * x) ** 2


def pch(xs, ys, n=2001):
    """Interpolation monotone (Fritsch et Carlson), tabulee : aucune ondulation parasite entre deux cotes."""
    x, y = np.asarray(xs, float), np.asarray(ys, float); h = np.diff(x); m = np.diff(y) / h; d = np.zeros(len(x))
    if len(x) == 2: d[:] = m[0]
    else:
        w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]; ok = m[:-1] * m[1:] > 0
        with np.errstate(divide="ignore", invalid="ignore"): d[1:-1] = np.where(ok, (w1 + w2) / (w1 / m[:-1] + w2 / m[1:]), 0)
        for i, (h0, h1, m0, m1) in ((0, (h[0], h[1], m[0], m[1])), (-1, (h[-1], h[-2], m[-1], m[-2]))):
            e = ((2 * h0 + h1) * m0 - h0 * m1) / (h0 + h1); e = 0 if e * m0 <= 0 else (3 * m0 if m0 * m1 <= 0 and abs(e) > 3 * abs(m0) else e); d[i] = e
    X = np.unique(np.r_[np.linspace(x[0], x[-1], n), x]); i = np.clip(np.searchsorted(x, X, side="right") - 1, 0, len(x) - 2); t = (X - x[i]) / h[i]
    Y = y[i] * (1 + 2 * t) * (1 - t) ** 2 + d[i] * h[i] * t * (1 - t) ** 2 + y[i + 1] * t * t * (3 - 2 * t) + d[i + 1] * h[i] * t * t * (t - 1); return lambda v: np.interp(v, X, Y)


def spline(s, P, S):
    """Courbe cubique naturelle par les points P aux abscisses s, lue en S."""
    s, P = np.asarray(s, float), np.asarray(P, float); n = len(s); h = np.diff(s); A = np.zeros((n, n)); B = np.zeros(P.shape); A[0, 0] = A[-1, -1] = 1
    for i in range(1, n - 1): A[i, i - 1], A[i, i], A[i, i + 1] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; B[i] = 6 * ((P[i + 1] - P[i]) / h[i] - (P[i] - P[i - 1]) / h[i - 1])
    M = np.linalg.solve(A, B); i = np.clip(np.searchsorted(s, S, side="right") - 1, 0, n - 2); a, b, H = (s[i + 1] - S)[:, None], (S - s[i])[:, None], h[i][:, None]
    return (M[i] * a ** 3 + M[i + 1] * b ** 3) / (6 * H) + (P[i] / H - M[i] * H / 6) * a + (P[i + 1] / H - M[i + 1] * H / 6) * b


class Courbe:
    """Courbe lisse par des points (2D ou 3D), parametree par sa longueur en mm."""

    def __init__(s, pts, n=4000, lisse_=True):
        p = np.asarray(pts, float); e = np.linalg.norm(np.diff(p, axis=0), axis=1); d = np.r_[0, np.cumsum(e ** .5 if lisse_ else e)]; S = np.linspace(0, d[-1], n)
        q = spline(d, p, S) if lisse_ else np.stack([np.interp(S, d, p[:, i]) for i in range(p.shape[1])], 1)
        s.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; s.L = float(s.s[-1]); s.q = q; s.d = u(np.gradient(q, s.s, axis=0)); s.n = q.shape[1]

    def P(s, t):
        t = np.asarray(t, float); e = np.clip(t, 0, s.L); return np.stack([np.interp(e, s.s, s.q[:, i]) for i in range(s.n)], -1) + (t - e)[..., None] * s.T(e)

    def T(s, t):
        t = np.clip(np.asarray(t, float), 0, s.L); return u(np.stack([np.interp(t, s.s, s.d[:, i]) for i in range(s.n)], -1))

    def N(s, t):
        """Normale a gauche du sens de parcours (2D)."""
        t = s.T(t); return np.stack([-t[..., 1], t[..., 0]], -1)

    def ou(s, i, v, de=0.0):
        """Premiere abscisse apres de ou la coordonnee i vaut v."""
        k = np.nonzero((s.s[1:] > de) & ((s.q[:-1, i] - v) * (s.q[1:, i] - v) <= 0))[0]; assert len(k), ("cote absente", i, v); k = k[0]; a, b = s.q[k, i], s.q[k + 1, i]; return float(s.s[k] + (0 if a == b else (v - a) / (b - a)) * (s.s[k + 1] - s.s[k]))


def bez(a, b, c, d, x):
    y = 1 - x; return y ** 3 * a + 3 * y * y * x * b + 3 * y * x * x * c + x ** 3 * d


def distance_douce(g, C):
    """Distance (mm) des points g a la courbe C, sans arete : exacte pres du bord, puis integrale de 1/r^6, qui vaut la distance devant un bord droit et reste lisse la ou deux points du bord sont a egale distance (coude du ruban)."""
    r2 = ((g[:, None] - C[None]) ** 2).sum(-1); m = np.sqrt(r2.min(1)); ds = np.linalg.norm(np.gradient(C, axis=0), axis=1); z = ((ds / np.maximum(r2, .25) ** 3).sum(1) / 1.1780972) ** -.2; w = lisse(m, 1.5, 5.0); return m * (1 - w) + z * w


# ================================================================== un coussin : profil de crete, section en travers, flancs
RUBAN = 26.5                                              # largeur de la bande plate sous le ruban et ses deux rangs de points ; ruban de 6 a 7 mm et rangs a 17 mm sur les sieges passagers (contre-examen 2, F-HAHF)


def coupe(q, c, W, s, puff, g, xm, bas, levre, bande, pente):
    """Section en travers. |q| de 0 a 1 : panneau du milieu ; 1 a 2 : bourrelet ; 2 a 3 : bande du ruban. Rend (X, N), N = 0 sur la crete du bourrelet.
    c, W : demi-largeurs du panneau et du coussin ; s : profondeur de la couture sous la crete ; puff : bombe du panneau ; g : descente jusqu'au ruban ; xm : place de la crete ; bas : creux du milieu ; levre : arrondi du cuir qui plonge dans la couture ; bande, pente : largeur de la bande du ruban et son angle (radians) avec le flanc."""
    q = np.abs(q); q, c, W, s, puff, g, xm, bas, levre, bande, pente = np.broadcast_arrays(q, c, W, s, puff, g, xm, bas, levre, bande, pente); X = np.zeros(q.shape); N = np.zeros(q.shape); sp, cp = np.sin(pente), np.cos(pente); E = W - bande * sp
    a = q <= 1; X = np.where(a, c * q, X); N = np.where(a, -s + levre * (1 - np.exp(-(1 - np.minimum(q, 1)) * c / 7.0)) - bas * (1 - q ** 2) + puff * (1 - q ** 4), N)
    m = c + xm * (E - c); x = np.clip((q - 1) * 2, 0, 1); b = (q > 1) & (q <= 1.5); X = np.where(b, bez(c, c + .12 * (m - c), c + .52 * (m - c), m, x), X); N = np.where(b, bez(-s, -s + .62 * s, 0 * s, 0 * s, x), N)
    x = np.clip((q - 1.5) * 2, 0, 1); b = (q > 1.5) & (q <= 2); X = np.where(b, bez(m, m + .62 * (E - m), E - .5 * g * sp, E, x), X); N = np.where(b, bez(0 * g, 0 * g, -g + .5 * g * cp, -g, x), N)
    b = q > 2; X = np.where(b, E + bande * sp * (q - 2), X); N = np.where(b, -g - bande * cp * (q - 2), N); return X, N


class Coussin:
    """Volume de cuir. E : crete des bourrelets dans le plan de cote (z, y) ; sections le long de E ; flancs entre la bande du ruban et le contour interieur I.
    sens : +1 si l'exterieur est a gauche du parcours de E, -1 sinon. bout : longueur sur laquelle le debut du coussin s'arrondit et plonge dans le pli, et profondeur de cette chute au milieu."""

    def __init__(s, E, sections, dedans, corr, flanc, sens=1, creux=None, fronces=None, plis=None, bout=(32.0, 28.0, 0.0)):
        s.E = Courbe(E); s.L = s.E.L; s.sens = sens; T = [r(s.E) if callable(r) else r for r in sections["t"]]; f = lambda k: pch(T, sections[k]); s.c, s.s, s.puff, s.g, s.xm, s.bas, s.levre = (f(k) for k in ("c", "s", "puff", "g", "xm", "bas", "levre"))
        s.bout = bout; pince = lambda g: (lambda t: g(t) - (bout[2] if len(bout) > 2 else 0.0) * (1 - s.dome(t))); s.We, s.Wi = pince(f("W")), pince(f("Wi" if "Wi" in sections else "W")); s.bombe = flanc[:2]; s.ampleur = flanc[2]; s.cran = None; s.bande = f("bande") if "bande" in sections else (lambda t: np.full(np.shape(t), RUBAN)); s.pente = pch(T, np.radians(sections["pente"])); s.chute = lambda t: s.g(t) + s.bande(t) * np.cos(s.pente(t)); s.sillons = creux or (lambda t, q: 0.0); s.fronces = fronces or (lambda t, q: 0.0); s.plis = plis or (lambda t, q: 0.0)
        fin = s.E.P(s.L) - float(s.chute(s.L)) * s.E.N(s.L) * sens; s.I = Courbe(list(dedans[:-1]) + [tuple(fin)], lisse_=False); s.corr = pch(*corr(s))
        T = np.linspace(0, s.L, 1500); O, I = s.bord(T), s.I.P(np.linspace(0, s.I.L, 1500)); a = np.vstack([O, I]); s.z0 = a.min(0) - 6; n = np.ceil(a.max(0) + 7 - s.z0).astype(int); Z, Y = np.meshgrid(np.arange(n[0]), np.arange(n[1]), indexing="ij"); G = (np.stack([Z, Y], -1) + s.z0).reshape(-1, 2); D = [np.concatenate([distance_douce(g, C) for g in np.array_split(G, 90)]) for C in (O, I)]
        B = np.vstack([O, I[::-1]])[::10]; B2 = np.roll(B, -1, 0); c = np.zeros(len(G), bool)      # signe : positif dans le flanc, negatif au-dela du bord, pour rester droit a la traversee
        for (x0, y0), (x1, y1) in zip(B, B2): c ^= ((y0 > G[:, 1]) != (y1 > G[:, 1])) & (G[:, 0] < (x1 - x0) * (G[:, 1] - y0) / (y1 - y0 + 1e-12) + x0)
        D[0], D[1] = np.where(~c & (D[0] < D[1]), -D[0], D[0]), np.where(~c & (D[1] <= D[0]), -D[1], D[1]); s.champ = np.stack([d.reshape(Z.shape) for d in D], -1)
        for _ in range(2):
            for ax in (0, 1): q = np.pad(s.champ, [(1, 1) if k == ax else (0, 0) for k in range(3)], mode="reflect", reflect_type="odd"); q = np.moveaxis(q, ax, 0); s.champ = np.moveaxis(.25 * q[:-2] + .5 * q[1:-1] + .25 * q[2:], 0, ax)
        m, dI = np.maximum(s.champ[..., 0], 0), np.maximum(s.champ[..., 1], 0); h = s.bombe[0] * (1 - np.exp(-(m / s.ampleur) ** 2)) * (1 - np.exp(-(dI / 18.0) ** 2)) * lisse(m + dI, 8, 48); K = [np.exp(-.5 * ((np.arange(k)[:, None] - np.arange(k)[None]) / 9.0) ** 2) for k in h.shape]; K = [k / k.sum(1, keepdims=True) for k in K]; w = lisse(np.minimum(m, dI), 3, 20); s.champ = np.concatenate([s.champ, (h * (1 - w) + (K[0] @ h @ K[1].T) * w)[..., None]], -1)      # bombe du flanc ; a mi-hauteur, la ou deux bords sont a egale distance, l'arete du champ est fondue

    def dome(s, t):
        """0 au debut du coussin, 1 apres la longueur du bout : quart de rond."""
        return np.sqrt(np.clip(1 - np.clip(1 - np.asarray(t, float) / s.bout[0], 0, 1) ** 2, 0, 1))

    def W(s, t, cote): return np.where(np.asarray(cote) >= 0, s.We(t), s.Wi(t))

    def dessus(s, t, q, vagues=2):
        """Peau du dessus, q de -3 a 3 (negatif : cote allee). vagues : 0 lisse, 1 avec ce que la maille suit (fronces, coutures droites), 2 tout, avec les coutures en biais et les plis."""
        t, q = np.broadcast_arrays(np.asarray(t, float), np.asarray(q, float)); X, N = coupe(q, s.c(t), s.W(t, q), s.s(t), s.puff(t), s.g(t), s.xm(t), s.bas(t), s.levre(t), s.bande(t), s.pente(t)); a = np.abs(q); k = s.dome(t); N = np.where(a < 2, N * k - (s.g(t) + s.bout[1] * lisse(a, 2.0, 1.35)) * (1 - k), N)
        if vagues: N = N + s.sillons(t, q) + s.fronces(t, q) * (.55 if vagues == 1 else 1.25)      # la maille ne suit que la moitie des fronces : silhouette souple au lieu de dents ; la planche de relief porte le reste
        if vagues > 1: N = N + s.plis(t, q)
        P, n = s.E.P(t), s.E.N(t) * s.sens; return np.stack([np.sign(q) * X, P[..., 1] + N * n[..., 1], P[..., 0] + N * n[..., 0]], -1)

    def bord(s, t):
        """Bas de la bande du ruban, dans le plan de cote (z, y)."""
        return s.E.P(t) - s.chute(t)[..., None] * s.E.N(t) * s.sens

    def distances(s, p):
        """Distances (mm) aux deux bords du flanc, lues dans la grille par spline cubique : deux derivees continues, aucune facette."""
        x = np.clip(p - s.z0, 1.0, np.array(s.champ.shape[:2]) - 2.001); i = x.astype(int); a = x - i; w = [np.stack([(1 - b) ** 3, 3 * b ** 3 - 6 * b ** 2 + 4, -3 * b ** 3 + 3 * b ** 2 + 3 * b + 1, b ** 3], -1) / 6 for b in (a[..., 0], a[..., 1])]; r = 0
        for m in range(4):
            for n in range(4): r = r + (w[0][..., m] * w[1][..., n])[..., None] * s.champ[i[..., 0] + m - 1, i[..., 1] + n - 1]
        return np.maximum(r[..., 0], 0), np.maximum(r[..., 1], 0), r[..., 2]

    def flanc(s, t, w, cote=1):
        """w de -1 (milieu du ruban) a 0 (bas de la bande), puis de 0 a 1 jusqu'au contour interieur, dont le bord est roule. Le bombe ne depend que des distances aux deux bords : une seule surface, sans facette."""
        t, w = np.broadcast_arrays(np.asarray(t, float), np.asarray(w, float)); O, I = s.bord(t), s.I.P(s.corr(t)); k = np.clip(w, 0, 1); p = O + (I - O) * k[..., None]; b, r = s.bombe; m, dI, h = s.distances(p); m, dI = np.where(k <= 0, 0, m), np.where(k >= 1, 0, dI); d = m + dI; r = np.minimum(r, .24 * d)
        X = s.W(t, cote) + np.where(k <= 0, 0, h) + np.tan(s.pente(t)) * 7.0 * (1 - np.exp(-m / 7.0)) * (1 - np.exp(-(dI / 18.0) ** 2)) * lisse(d, 8, 48); e = np.clip(1 - dI / np.maximum(r, 1e-6), 0, 1); X = X - r * (1 - np.sqrt(np.clip(1 - e * e, 0, 1)))
        if s.cran: X, p = s.cran(X, p, k)
        Q = np.stack([cote * X, p[..., 1], p[..., 0]], -1); return np.where((w < 0)[..., None], s.dessus(t, cote * (3 + np.minimum(w, 0) / 2), 0), Q)


    # dessous : panneau sombre tendu entre les deux bords roules des flancs
    def dessous(s, t, x):
        t, x = np.broadcast_arrays(np.asarray(t, float), np.asarray(x, float)); O, I = s.bord(t), s.I.P(s.corr(t)); r = np.minimum(s.bombe[1], .24 * s.distances(I)[0]); return np.stack([x * (s.W(t, x) - r), I[..., 1], I[..., 0]], -1)


def conge(P, R, pas=12.0):
    """Polyligne dont chaque coin interieur est arrondi (R : un rayon, ou un par coin)."""
    P = np.asarray(P, float); n = len(P); R = [R] * (n - 2) if np.isscalar(R) else R; S = [P[0]]
    for i in range(1, n - 1):
        a, b = u(P[i - 1] - P[i]), u(P[i + 1] - P[i]); w = math.acos(max(-1, min(1, float(a @ b)))); g = math.pi - w; l = min(R[i - 1] * math.tan(g / 2), .49 * np.linalg.norm(P[i - 1] - P[i]), .49 * np.linalg.norm(P[i + 1] - P[i])); r = l / max(math.tan(g / 2), 1e-9)
        if g < .03 or r <= 0: S.append(P[i]); continue
        c = P[i] + u(a + b) * r / max(math.sin(w / 2), 1e-9); v0, v1 = P[i] + a * l - c, P[i] + b * l - c; k = max(2, int(math.ceil(math.degrees(g) / pas))); sg = np.sign(v0[0] * v1[1] - v0[1] * v1[0])
        for j in range(k + 1): z = sg * g * j / k; S.append(c + np.array([v0[0] * math.cos(z) - v0[1] * math.sin(z), v0[0] * math.sin(z) + v0[1] * math.cos(z)]))
    return S + [P[-1]]


# ================================================================== assise
def _repere(ax, v, de=0.0): return lambda E: E.ou(ax, v, de)


def _corr_assise(I):
    def corr(s):
        E = s.E; z = lambda v: E.ou(0, v); y = lambda v: E.ou(1, v, E.ou(0, 420)); k = lambda i: s.I.ou(1, i, s.I.ou(0, I["coin"])); return [0, z(-6), z(80), z(180), z(280), z(372), y(I["ya"]), y(I["yb"]), s.L], [0, s.I.ou(1, I["ke"]), s.I.ou(0, 80), s.I.ou(0, 175), s.I.ou(0, 262), s.I.ou(0, I["zc"]), k(I["ka"]), k(I["kb"]), s.I.L]
    return corr


def fronces_avant(E, z0, y1, graine, n, amp, portee=52.0):
    """Fronces du coin avant : cretes rondes separees par des sillons vifs, partant du rang de points et mourant sur le bourrelet (photo 20).
    Rend la fonction (t, distance au ruban en mm) -> hauteur, et les abscisses des sillons."""
    t0, t1 = E.ou(0, z0), E.ou(1, y1, E.ou(0, 430)); g = np.random.default_rng(graine); pas = 1 + .60 * (g.random(n) - .5); S = t0 + (t1 - t0) * np.r_[0, np.cumsum(pas)] / pas.sum(); H = amp * np.sin(np.pi * (np.arange(n) + .7) / (n + .4)) ** .50 * (.65 + .70 * g.random(n)); P = portee * (.60 + .75 * g.random(n)); B = np.cumsum(g.random(n + 1) - .5); B = .13 * (B - B.mean()) / max(np.abs(B - B.mean()).max(), 1e-6)
    def f(t, d):
        t, d = np.broadcast_arrays(np.asarray(t, float), np.asarray(d, float)); d = np.maximum(d, 0); h = np.zeros(t.shape); C = lambda i: S[i] + B[i] * d * (1 if 0 < i < n else 0)
        for i in range(n):
            a, b = C(i), C(i + 1); x = (t - a) / np.maximum(b - a, 1.0); m = (x > 0) & (x < 1); h = h + np.where(m, H[i] * np.sin(np.pi * np.clip(x, 0, 1)) * (.40 + .60 * lisse(d, 0, 10)) * (1 - lisse(d, .30 * P[i], P[i])), 0)
        return h
    return f, S


def assise(rang="MI"):
    """rang MI : sieges intermediaires (bord avant a 396 mm, dessous du nez a 180) ; AR : sieges arriere (384 et 230, plus larges, coin exterieur degage de l'escalier replie)."""
    if rang == "MI":
        E = [(-8, 367.2), (20, 367.5), (80, 368.5), (150, 370.5), (220, 375), (280, 383), (320, 392), (350, 396), (373, 393), (395, 383), (419, 361.5), (434.5, 333), (440, 301), (437, 268), (429, 238), (415, 211), (396, 191), (374, 181), (350, 179)]
        I = conge([(-6, 296), (-6, 254), (150, 251), (347, 250), (349, 216.5), (349, 213)], [9, 60, 30, 60]); K = dict(coin=325, ya=300, yb=211, ka=231, kb=216.5, zc=316, ke=262); W = [212, 214, 216, 216, 216, 215.2, 213.6, 211.2, 209.8, 206.4, 202]; Wi = W
    else:
        E = [(-8, 356.2), (20, 356.5), (80, 357.5), (150, 360), (220, 364.5), (280, 372), (325, 381), (356, 384), (379, 381), (399, 372.5), (421, 353.5), (435, 329), (440, 302), (436.5, 279), (427, 257), (411, 241), (392, 232.5), (371, 230), (350, 229.5)]
        I = conge([(-6, 300), (-6, 277), (150, 275), (347, 274.5), (349.5, 265), (349.5, 263.5)], [9, 60, 14, 60]); K = dict(coin=330, ya=310, yb=252, ka=268.5, kb=265, zc=322, ke=284); W = [214, 216, 217, 215, 206, 195.5, 188.6, 184.6, 183.7, 181, 176]; Wi = [230, 233, 236, 236, 236, 235.2, 233.6, 231.4, 230.6, 228, 222]
    z, y = (lambda v: _repere(0, v)), (lambda v: (lambda E_: E_.ou(1, v, E_.ou(0, 430)))); h = [396, 384][rang == "AR"]; Yn = [300, 303][rang == "AR"]; Yb = [225, 250][rang == "AR"]
    T = [0.0, z(0), z(80), z(180), z(280), z(345), z(396), y(h - 62), y(Yn), y(Yb), lambda E_: E_.L]
    S = dict(t=T, W=W, Wi=Wi, c=[96, 96.5, 97, 97, 97, 96.5, 96, 95.5, 95, 94, 93], s=[12, 20, 25, 25, 18, 13, 10.5, 10, 10, 9, 8], bas=[4, 14, 20, 20, 9, 2, 0, 0, 0, 0, 0], puff=[2, 3.5, 4, 4, 4.5, 5, 5.5, 5.5, 5, 4, 3], g=[27, 27, 27, 27, 27, 25, 22, 20, 19, 15, 6], xm=[.50, .52, .52, .52, .50, .47, .45, .44, .44, .44, .44], levre=[2, 2.6, 3, 3, 3, 3, 3, 3, 3, 2.5, 2], pente=[14, 15, 15, 15, 15, 16, 17, 17, 16, 12, 5])
    fr, sil = fronces_avant(Courbe(E), 338, [222, 247][rang == "AR"], 960, 13, 2.3); tc = Courbe(E).ou(0, 172)
    def creux(t, q):                                      # couture qui traverse le panneau du milieu, et pli qu'elle tire
        q = np.abs(q); return np.where(q <= 1, -3.2 * np.exp(-np.abs(t - tc) / 6.5) * (1 - .3 * q ** 6), 0)
    def fro(t, q):
        a = np.abs(q); d = np.where(a > 1, (2 - a) * 128, 200.0); return np.where((a > 1) & (a <= 2), fr(t, d), 0) * lisse(a, 2.0, 1.96)
    c = Coussin(E, S, I, _corr_assise(K), (7.0, 7.0, 24.0 if rang == "MI" else 17.0), 1, creux, fro, None, (34.0, 30.0, 13.0)); c.t_couture = tc; c.t_sillons = sil; c.rang = rang; return c


# ================================================================== dossier, dans son repere incline (z = f, y = h)
H_REINS, H_LARGE, H_TRAVERS, H_TETE = 112.0, 293.0, 364.0, 447.0      # couture des reins ; panneau au plus large ; couture en travers ; bas de l'appuie-tete


def dossier(rang="MI"):
    E = [(-4, -52), (-1, -20), (2, 20), (4, 62), (-1.5, 108), (1, 150), (6, 210), (8, 270), (4, 330), (-4, 390), (-13, 436), (-27, 472), (-48, 497), (-74, 508), (-96, 502), (-106.5, 486), (-108, 470), (-108, 455), (-108, 441)]
    I = conge([(-54, -52), (-54, -4), (-104, 4), (-104, 250), (-104, 437), (-103.5, 441)], [12, 14, 60, 5]); h = lambda v: _repere(1, v); f = lambda v: (lambda E_: E_.ou(0, v, E_.ou(1, 480)))
    T = [0.0, h(-22), h(40), h(88), h(104), h(112), h(122), h(150), h(210), h(H_LARGE), h(H_TRAVERS), h(430), h(472), f(-60), f(-90), lambda E_: E_.L - 14, lambda E_: E_.L]
    S = dict(t=T, W=[196, 203, 207, 208.5, 209, 209, 209, 209.5, 210, 210, 209.5, 208.5, 206, 202.5, 200, 199, 199], c=[84, 84, 85, 86.5, 87, 87.5, 88, 92, 109, 130, 114, 93, 104, 110, 111, 111, 111], s=[0, 0, 0, 1.2, 5, 8, 9.5, 15, 21, 23, 16, 9, 7, 5, 4, 3, 3],
             bas=[0, 0, 0, 0, 0, 0, 1, 3, 6, 7, 5, 3, 0, 0, 0, 0, 0], puff=[0, 0, 0, 0, 0, .5, 3, 4, 4, 4, 4, 4, 3, 2, 1, 0, 0], g=[28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 28, 27, 22, 14, 8, 3.5, 3.5], xm=[.50, .50, .50, .50, .50, .50, .50, .50, .49, .47, .50, .54, .60, .62, .62, .62, .62], levre=[0, 0, 0, 0, 0, 0, 2.5, 3, 3, 3, 3, 3, 2, 1, 0, 0, 0], bande=[RUBAN] * 12 + [25.3, 16, 5.5, 1, 1], pente=[20, 26, 30, 30, 30, 30, 30, 30, 30, 30, 30, 30, 28, 24, 16, 8, 8])
    def corr(s): e = s.E; o = lambda v: e.ou(1, v); F_ = lambda v: e.ou(0, v, e.ou(1, 480)); v = lambda h: s.I.ou(1, h, s.I.ou(0, -100)); return [0, o(-22), o(30), o(100), o(300), o(400), o(472), F_(-75), F_(-100), s.L - 14, s.L], [0, s.I.ou(1, -22), s.I.ou(1, 12), v(95), v(290), v(374), v(413), v(430), s.I.L - 1.2, s.I.L - .4, s.I.L]
    c0 = Courbe(E); t1, t2, ta = c0.ou(1, H_REINS), c0.ou(1, H_TRAVERS), c0.ou(1, 368)
    def creux(t, q):                                      # couture des reins (toute la largeur), couture en travers du panneau, couture en biais du bourrelet
        a = np.abs(q); k = np.clip(a - 1, 0, 1); r = -2.6 * np.exp(-np.abs(t - t1) / 6.0) * np.where(a > 1, 1, .25) * np.where((q > 0) & (rang == "AR"), lisse(a, 1.47, 1.40), lisse(a, 2.0, 1.90)) - np.where(a <= 1, 3.0 * np.exp(-np.abs(t - t2) / 6.0), 0); return r      # arriere, cote paroi : la couture finit au depart du ruban
    tm = c0.ou(1, H_LARGE)
    def biais(t, q):
        """Distance signee (mm) a la couture en biais : du coin du panneau au plus large vers le bord exterieur, plus haut."""
        k = np.clip(np.abs(q) - 1, 0, 1); y = tm + 78 * k ** .82; return (t - y) * .80, k
    PLIS = ((-176, 17, .85, .55, 46), (-143, 23, .55, .30, 62), (-104, 19, .35, .18, 34), (118, 21, .40, .22, 40), (152, 18, .75, .42, 58), (181, 15, .60, .60, 38))      # place, largeur, hauteur, penche, longueur (mm)
    def plis(t, q):                                       # reins : plis doux verticaux tires par la couture ; bourrelets : plis en biais a mi-hauteur (photo 20)
        a = np.abs(q); X = np.where(a <= 1, a * 87, 87 + (a - 1) * 122) * np.sign(q); h = np.zeros(np.broadcast(t, q).shape)
        for x0, l, am, pen, lo in PLIS: d = X - x0 + pen * (t1 - t) * np.sign(x0); h = h + am * np.exp(-(d / l) ** 2) * lisse(t1 - t, 1, 14) * lisse(t1 - t, lo + 22, .35 * lo)
        return h
    b = np.random.default_rng(57).random((8, 6))
    def plis_b(t, q):
        """Bourrelets : la couture en biais, et des plis souples en biais dessous."""
        t, q = np.broadcast_arrays(np.asarray(t, float), np.asarray(q, float)); a = np.abs(q); k = np.clip(a - 1, 0, 1); x = k * 110; h = np.zeros(t.shape)
        for i in range(8):
            c_ = i % 2 * 2 - 1; t_ = t1 + 30 + 40 * (i // 2 + .55 * b[i, 0]); p = .30 + .38 * b[i, 1]; d = (t - t_ - p * (x - 20) - .0016 * (x - 45) ** 2 * (b[i, 5] - .3)) / math.sqrt(1 + p * p); l = 7.5 + 5.0 * b[i, 2]; h = h + np.where((np.sign(q) == c_) & (a > 1), (.75 + .75 * b[i, 3]) * (np.exp(-(d / l) ** 2) - .55 * np.exp(-((d + 1.35 * l) / (.8 * l)) ** 2)) * lisse(x, 2, 30) * lisse(x, 92 + 14 * b[i, 4], 50), 0)
        d = biais(t, q)[0]; g = np.where(d < 0, 1.6 * np.exp(-((d + 9) / 8) ** 2), 0); return np.where((a > 1) & (t > t1), (h * lisse(d, 0, -14) + g - 3.0 * np.exp(-np.abs(d) / 4.5)) * lisse(a, 1.97, 1.82), 0)
    def fro(t, q): return plis(t, q) * lisse(np.abs(q), 1.92, 1.55)
    c = Coussin(E, S, I, corr, (1.5, 9.0, 24.0), -1, creux, fro, plis_b, (72.0, 22.0, 10.0)); c.t_reins, c.t_travers, c.t_tete, c.biais = t1, t2, c0.ou(1, H_TETE), biais
    if rang == "AR":                                        # sieges arriere : le flanc s'arrete sur un ourlet a 78 mm, le bas des reins rentre derriere lui (photo 20)
        def cran(X, p, k): e = lisse(p[..., 1], 81, 75); return X - 6.5 * e * lisse(k, 0, .08), p + np.stack([34 * e * k, 0 * k], -1)
        c.cran = cran
    return c


INCLINE = dict(MI=(29.0, -2.0, 332.0, 1.0), AR=(12.0, -2.0, 348.0, 1.035))      # inclinaison (degres), pivot (z, y), allongement du dossier


def dossier_vers_siege(P, rang="MI"):
    """Repere incline (X, h, f) -> repere du siege (X, Y, Z)."""
    P = np.asarray(P, float); a, z0, y0, k = INCLINE[rang]; a = math.radians(a); c, s = math.cos(a), math.sin(a); h, f = P[..., 1] * k, P[..., 2]; return np.stack([P[..., 0], y0 + h * c + f * s, z0 - h * s + f * c], -1)


# ================================================================== appuie-tete : une bande (devant, dessus, dos, dessous) entre deux coutures, deux joues
class Tete:
    H = [(-46, 449), (-16, 446), (1, 451), (9, 465), (10.5, 490), (7, 525), (0, 556), (-12, 583), (-32, 601), (-55, 606), (-76, 599), (-89, 580), (-95.5, 550), (-97, 515), (-94, 482), (-86, 463), (-72, 454)]

    def __init__(s): s.C = Courbe(s.H + s.H[:1]); s.L = s.C.L; s.O = np.array([-44.0, 526.0]); s.xs, s.xm = 91.0, 114.0

    def demi(s, h): return s.xs - 11 * lisse(h, 535, 607) - 4 * lisse(h, 480, 447)

    def bande(s, t, x):
        """t : longueur sur le contour (0 : dessous) ; x de -1 a 1 entre les deux coutures."""
        t, x = np.broadcast_arrays(np.asarray(t, float) % s.L, np.asarray(x, float)); p = s.C.P(t); n = -s.C.N(t); d = s.demi(p[..., 1]); b = 5.5 * (1 - np.abs(x) ** 2.2); q = p + n * b[..., None]; av = lisse(p[..., 1], 505, 450) * lisse(p[..., 0], -45, -5); return np.stack([d * x, q[..., 1] - 13 * (1 - np.abs(x) ** 2.0) * av, q[..., 0]], -1)

    def joue(s, a, t):
        """Joue de cote exterieur : a = pi/2 a la couture, 0 au centre."""
        a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float) % s.L); r, k = np.sin(a), np.cos(a); p = s.C.P(t); d = s.demi(p[..., 1]); q = s.O + (p - s.O) * (r ** .9)[..., None]; X = d * r ** 2 + (s.xs - 3) * (1 - r ** 2) + (s.xm - s.xs + 3) * k ** .8; return np.stack([X, q[..., 1], q[..., 0]], -1)


# ================================================================== nappes : ce que la maille, le depliage et le relief se partagent
Q_CENTRE = [-1, -.955, -.84, -.56, 0, .56, .84, .955, 1]
Q_BOURRELET = [1, 1.05, 1.16, 1.33, 1.5, 1.61, 1.71, 1.79, 1.86, 1.93, 2.0, 2.5]
W_FLANC = [-1, 0, .10, .30, .56, .80, .915, .965, .99, 1.0]


class Nappe:
    """Un panneau de cuir : F(t, q) -> points du repere du siege (mm). ts, qs : lignes de la maille ; ret : sens des faces ; genre : ce que le relief y dessine.
    Trois niveaux d'une meme surface : F, tout (le relief) ; maille, ce que les sommets suivent ; douce, lisse, d'ou viennent les normales des sommets."""

    def __init__(s, nom, F, ts, qs, genre, ret=False, douce=None, infos=None, place=1.0, grain="CUIR", fin="cuir_clair", maille=None):
        s.maille = maille or F; s.nom, s.F, s.ts, s.qs, s.genre, s.ret, s.douce, s.i, s.place, s.grain, s.fin = nom, F, np.asarray(ts, float), np.asarray(qs, float), genre, ret, douce or F, infos or {}, place, grain, fin

    def normale(s, t, q, F=None):
        """Normale exacte, vers l'exterieur, par differences prises a l'interieur du panneau (une couture reste une arete)."""
        F = F or s.F; t, q = np.broadcast_arrays(np.asarray(t, float), np.asarray(q, float)); a0, a1, b0, b1 = s.ts.min(), s.ts.max(), s.qs.min(), s.qs.max(); et, eq = .15, 1.5e-3 * (b1 - b0)
        A = F(np.minimum(t + et, a1), q) - F(np.maximum(t - et, a0), q); B = F(t, np.minimum(q + eq, b1)) - F(t, np.maximum(q - eq, b0)); return u(np.cross(A, B)) * (-1 if s.ret else 1)

    def grille(s, kt=1, kq=1):
        r = lambda x, k: np.unique(np.concatenate([np.linspace(a, b, k + 1) for a, b in zip(x[:-1], x[1:])])) if k > 1 else x
        ts, qs = r(s.ts, kt), r(s.qs, kq); T, Q = np.meshgrid(ts, qs, indexing="ij"); n, m = len(ts), len(qs); i = np.arange((n - 1) * (m - 1)); a = i // (m - 1) * m + i % (m - 1); f = np.stack([a, a + m, a + m + 1, a + 1], 1); return T.ravel(), Q.ravel(), (f[:, ::-1] if s.ret else f)


def nappe_bout(c, vers=lambda P: P, ret=False, nom=""):
    """Ferme le debut d'un coussin (cache dans le pli) : du contour de la section t = 0 a la ligne basse du panneau de dessous."""
    q = np.array(Q_BOURRELET); w = np.array(W_FLANC[2:]); z = np.zeros; A = np.concatenate([c.flanc(z(len(w)), w[::-1], -1), c.flanc(z(1), z(1), -1), c.dessus(z(len(q)), -q[::-1], 1), c.dessus(z(len(Q_CENTRE) - 2), np.array(Q_CENTRE[1:-1]), 1), c.dessus(z(len(q)), q, 1), c.flanc(z(1), z(1), 1), c.flanc(z(len(w)), w, 1)]); g, d = A[0], A[-1]; k = np.clip((A[:, 0] - g[0]) / (d[0] - g[0]), 0, 1)[:, None]; B = g + (d - g) * k; I = np.arange(len(A), dtype=float)
    def F(t, x): t, x = np.broadcast_arrays(np.asarray(t, float), np.asarray(x, float)); a, b = (np.stack([np.interp(x, I, M[:, j]) for j in range(3)], -1) for M in (A, B)); return vers(a * (1 - t[..., None]) + b * t[..., None])
    return Nappe(nom, F, [0, 1], I, "", ret, None, {}, place=.3, grain="", fin="composite_noir")


def rangs_assise(c):
    """Lignes de la maille de l'assise : serrees au rouleau arriere, une par crete et par sillon de fronce au coin avant."""
    E = c.E; z = lambda v: E.ou(0, v); S = c.t_sillons; tc = c.t_couture; r = [0, 1.4, 5.0, 10.5, 18.5, z(24), z(66), z(118), tc - 9, tc, tc + 9, z(212), z(246), z(272), z(294), z(314)]; r += [x for a, b in zip(S[:-1], S[1:]) for x in (a, (a + b) / 2)] + [S[-1]]
    e = c.L - S[-1]; r += [S[-1] + e * k for k in (.10, .20, .31, .43, .56, .70, .85, 1.0)]; return np.array(r)


def rangs_dossier(d):
    h = lambda v: d.E.ou(1, v); f = lambda v: d.E.ou(0, v, h(480)); a, b = d.t_reins, d.t_travers
    return np.array([0, 2.8, 11, 23, 38, h(12), h(38), h(60), h(74), h(81), h(92), a - 5, a, a + 5, h(126), h(145), h(168), h(192), h(216), h(240), h(264), h(286), h(308), h(330), h(350), b - 6, b, b + 6, h(388), h(410), h(430), h(448), h(463), h(476), h(488), f(-45), f(-56), f(-68), f(-80), f(-91), f(-100), d.L - 26, d.L - 13, d.L])


def nappes_assise(rang="MI"):
    m = assise("MI"); c = m if rang == "MI" else assise(rang); k = m.t_couture; ts = rangs_assise(m); ts = np.where(ts <= k, ts * c.t_couture / k, c.t_couture + (ts - k) * (c.L - c.t_couture) / (m.L - k)); L = []; i = dict(c=c); c0, c1 = (lambda t, q: c.dessus(t, q, 0)), (lambda t, q: c.dessus(t, q, 1)); tc = c.t_couture
    for nom, sg in (("ext", 1), ("int", -1)):
        q = np.array(Q_BOURRELET) * sg; q = q if sg > 0 else q[::-1]; L.append(Nappe("assise_bourrelet_" + nom, c.dessus, ts, q, "bourrelet", False, c0, dict(i, cote=sg), maille=c1))
        L.append(Nappe("assise_flanc_" + nom, lambda t, w, c=c, sg=sg: c.flanc(t, w, sg), ts, W_FLANC, "flanc", sg < 0, None, dict(i, cote=sg)))
    L.append(Nappe("assise_centre_ar", c.dessus, ts[ts <= tc + 1e-6], Q_CENTRE, "centre", False, c0, i, maille=c1)); L.append(Nappe("assise_centre_av", c.dessus, ts[ts >= tc - 1e-6], Q_CENTRE, "centre", False, c0, i, grain="CUIR_PERFORE", maille=c1))
    L.append(Nappe("assise_dessous", c.dessous, ts, [-1, 1], "", True, None, i, place=.3, grain="", fin="composite_noir")); L.append(nappe_bout(c, nom="assise_bout")); return c, L


def nappes_dossier(rang="MI"):
    c = dossier(rang); ts = rangs_dossier(c); a, b = c.t_reins, c.E.ou(1, 463); bas, haut, mil = ts[ts <= a + 1e-6], ts[ts >= a - 1e-6], ts[(ts >= a - 1e-6) & (ts <= b + 1e-6)]; L = []; i = dict(c=c); P = lambda F: (lambda t, q: dossier_vers_siege(F(t, q), rang)); D, D0, D1 = P(c.dessus), P(lambda t, q: c.dessus(t, q, 0)), P(lambda t, q: c.dessus(t, q, 1))
    qb = np.array(Q_BOURRELET); L.append(Nappe("dossier_reins", D, bas, np.r_[-qb[::-1], Q_CENTRE[1:-1], qb], "reins", True, D0, i, maille=D1))
    for nom, sg in (("ext", 1), ("int", -1)):
        q = qb * sg; q = q if sg > 0 else q[::-1]; L.append(Nappe("dossier_bourrelet_" + nom, D, haut, q, "bourrelet_d", True, D0, dict(i, cote=sg), maille=D1))
        L.append(Nappe("dossier_flanc_" + nom, P(lambda t, w, sg=sg: c.flanc(t, w, sg)), ts, W_FLANC, "flanc_d", sg > 0, None, dict(i, cote=sg)))
    L.append(Nappe("dossier_centre", D, mil, Q_CENTRE, "centre_d", True, D0, i, grain="CUIR_PERFORE", maille=D1))
    for nom, sg in (("ext", 1), ("int", -1)):              # l'epaule redescend le long de l'appuie-tete
        L.append(Nappe("epaule_" + nom, P(lambda t, w, sg=sg: c.dessus(t, sg * 1.0, 0) + (c.E.P(t) * 0)[..., :1] + np.stack([-sg * 7.0 * w, *(np.moveaxis(-c.E.N(t) * c.sens * (34.0 * w)[..., None], -1, 0)[::-1])], -1)), ts[ts >= b - 1e-6], [0, 1], "", sg < 0, None, i, place=.4))
    L.append(nappe_bout(c, lambda P: dossier_vers_siege(P, rang), True, "dossier_bout")); return c, L


def nappes_tete(rang="MI"):
    a = Tete(); L = a.L; P = lambda F: (lambda t, q: dossier_vers_siege(F(t, q), rang)); o = lambda ax, v, de=0: a.C.ou(ax, v, de); ts = np.array([0, o(0, -18), o(0, -4), o(1, 455), o(1, 467), o(1, 486), o(1, 512), o(1, 538), o(1, 560), o(1, 577), o(0, -18, o(1, 580)), o(0, -28, o(1, 580)), o(0, -42, o(1, 580)), o(0, -56, o(1, 580)), o(0, -69, o(1, 580)), o(0, -80, o(1, 580)), 0, 0, 0, 0, 0, 0, 0, L]); d = ts[15]
    ts[16:23] = [a.C.ou(1, v, d) for v in (578, 558, 530, 500, 477)] + [a.C.ou(0, -84, a.C.ou(1, 470, d)), a.C.ou(0, -68, a.C.ou(1, 470, d))]
    n = [Nappe("tete_bande", P(a.bande), ts, [-1, -.93, -.72, -.38, 0, .38, .72, .93, 1], "tete", True, None, dict(a=a))]; aa = np.array([.0, .28, .55, .80, 1.02, 1.20, 1.36, 1.48, np.pi / 2])
    for nom, sg in (("ext", 1), ("int", -1)): n.append(Nappe("tete_joue_" + nom, (lambda t, x, sg=sg: dossier_vers_siege(a.joue(x, t) * np.array([sg, 1, 1]), rang)), ts, aa, "joue", sg < 0, None, dict(a=a, cote=sg)))
    return a, n


# ================================================================== dos cousu des dossiers intermediaires : le premier siege que l'on voit du poste
class Dos:
    """Panneau de l'arriere : du bas vers le haut, puis une levre ronde qui rentre sous l'appuie-tete ; bords plonges sous le roule des flancs ; creux ovale de prise au milieu (photo 05)."""
    OVALE = (262.0, 37.0, 21.0, 5.0)                       # prise de doigts ovale (photo 05) : hauteur du centre, demi-axes, profondeur ; dans la planche de relief seulement

    def __init__(s, c, rang="MI", decale=0.0):
        s.c, s.rang, s.d = c, rang, decale; s.C = Courbe(conge([(-50, -51), (-51, -3), (-103, 5), (-103, 466), (-46, 463)], [10, 16, 10], 15), lisse_=False); s.L = s.C.L; T = np.linspace(0, c.L, 4000); Q = c.I.P(c.corr(T)); m = Q[:, 0] < -103.6; s.w = lambda h: np.interp(h, Q[m, 1], c.We(T[m]))      # demi-largeur du flanc la ou il rejoint le dos

    def demi(s, h): a = lisse(h, 454, 462); return (s.w(h) - 2.6 - 8 * lisse(h, 441, 455)) * (1 - a) + 112.0 * a

    def F(s, t, x, creux=1):
        t, x = np.broadcast_arrays(np.asarray(t, float), np.asarray(x, float)); p = s.C.P(t); n = s.C.N(t); h = p[..., 1]; W = s.demi(h); X = x * W; e = (1 - np.abs(x)) * W; z = 4.0 * (1 - np.abs(x) ** 2.5) * lisse(h, 4, 60) * lisse(h, 455, 400) - 2.6 * np.exp(-(e / 5.0) ** 2) * lisse(h, 456, 448) + s.d
        if creux and s.rang == "MI": hc, A, B, Z = s.OVALE; r = np.hypot(X / A, (h - hc) / B); z = z - Z * lisse(r, 1.0, .83) * (1 - .25 * np.clip(1 - r, 0, 1)) + .9 * np.exp(-((r - 1.05) / .06) ** 2)
        q = p + n * z[..., None]; return np.stack([X, q[..., 1], q[..., 0]], -1)


def nappe_dos(rang="MI"):
    c = dossier(rang); d = Dos(c, rang); o = lambda v: d.C.ou(1, v, d.C.ou(0, -100)); ts = np.array([0, d.C.ou(1, -14), d.C.ou(0, -58), d.C.ou(0, -78), d.C.ou(0, -96), o(12), o(24), o(60), o(115), o(175), o(235), o(295), o(345), o(385), o(410), o(428), o(441), o(455), d.C.ou(0, -100, o(456)), d.C.ou(0, -93, o(456)), d.L])
    x = np.array([0, .28, .55, .75, .89, .955, .985, 1.0]); xs = np.r_[-x[:0:-1], x]; F = lambda t, x: dossier_vers_siege(d.F(t, x), rang); F0 = lambda t, x: dossier_vers_siege(d.F(t, x, 0), rang); return d, Nappe("dossier_dos", F, ts, xs, "dos", False, F0, dict(d=d), maille=F0)


# ================================================================== accoudoirs : section arrondie balayee le long d'un axe, bouts en dome
class Bras:
    """axe : points (f, h) dans le plan du dossier ; a, b : demi-epaisseurs en travers (X) et dans le plan ; dome : longueur des bouts ronds."""

    def __init__(s, axe, a, b, x0, dome=(13.0, 13.0), n=4.4): s.A = Courbe(axe); s.L = s.A.L; s.a = a if callable(a) else (lambda t: a + 0 * t); s.b = b if callable(b) else (lambda t: b + 0 * t); s.x0, s.dome, s.n = x0, dome, n

    def F(s, t, p):
        t, p = np.broadcast_arrays(np.asarray(t, float), np.asarray(p, float)); e = np.maximum(np.clip(1 - t / s.dome[0], 0, 1), np.clip((t - s.L) / s.dome[1] + 1, 0, 1)) * .965; k = (1 - e ** 2.5) ** .4; m = 2 / s.n; c, q = np.cos(p), np.sin(p); X = np.sign(c) * np.abs(c) ** m; Y = np.sign(q) * np.abs(q) ** m
        P = s.A.P(t) + s.A.N(t) * (s.b(t) * (1 - (1 - k) * .55) * Y)[..., None]; return np.stack([s.x0 + s.a(t) * (1 - (1 - k) * .55) * X, P[..., 1], P[..., 0]], -1)


P_BRAS = np.radians([0, 26, 39, 45, 51, 64]); P_BRAS = np.concatenate([P_BRAS + k * math.pi / 2 for k in range(4)] + [[2 * math.pi]])


def rangs_bras(b, n):
    d0, d1 = b.dome; return np.r_[0, d0 * .05, d0 * .2, d0 * .5, np.linspace(d0, b.L - d1, n), b.L - d1 * .5, b.L - d1 * .2, b.L - d1 * .05, b.L]


def nappes_bras():
    """Accoudoir du siege intermediaire, releve contre le dossier cote allee (photos 01, 03) ; accoudoir central arrière, releve entre les deux dossiers, bas replie vers l'avant (photo 20)."""
    m = Bras([(-56, 96), (-58, 170), (-61, 280), (-63, 392)], 17.5, lambda t: 24.0 + 1.5 * cloche(t, 120, 160), -(214.5 + 4.0 + 17.5)); c = Bras([(70, 34), (50, 47), (28, 72), (10, 108), (-3, 156), (-9, 230), (-10, 330), (-10, 398)], lambda t: 37.0 + 4.0 * lisse(t, 0, 70), lambda t: 19.0 + 11.0 * lisse(t, 5, 120), -10.1 * IN, (20.0, 5.0), 3.6)
    return [Nappe("accoudoir", lambda t, p: dossier_vers_siege(m.F(t, p), "MI"), rangs_bras(m, 6), P_BRAS, "bras", True, None, dict(b=m)), Nappe("accoudoir_central", lambda t, p: dossier_vers_siege(c.F(t, p), "AR"), rangs_bras(c, 10), P_BRAS, "bras", True, None, dict(b=c))]


# ================================================================== chemins des coutures : la bande posee et le relief peint viennent des memes points
class Peau:
    """Un ou plusieurs panneaux voisins vus comme une seule surface (t, s) : t le long du profil, s la distance en mm, en travers, a la colonne o de la grille. Une bande posee dessus suit les memes facettes que le cuir : ni trou, ni pointe.
    G : grille (lignes ts, colonnes, 3) en mm ; vers : direction de l'exterieur a la ligne du milieu, pres de la colonne o."""

    def __init__(s, ts, G, o, vers, milieu=None):
        s.t, s.G = np.asarray(ts, float), G; l = np.linalg.norm(np.diff(G, axis=1), axis=2); c = np.concatenate([np.zeros((len(G), 1)), np.cumsum(l, 1)], 1); s.s = c - c[:, o:o + 1]; m = len(ts) // 2 if milieu is None else milieu; t = np.array([.5 * (s.t[m] + s.t[m + 1])]); y = np.array([.5]); s.sens = 1.0; s.sens = float(np.sign(s.base(t, y)[2][0] @ np.asarray(vers, float)))

    def ligne(s, i, y):
        S = s.s[i]; k = np.clip((S <= y[:, None]).sum(1) - 1, 0, S.shape[1] - 2); r = np.arange(len(y)); g = ((y - S[r, k]) / np.maximum(S[r, k + 1] - S[r, k], 1e-9))[:, None]; return s.G[i, k] * (1 - g) + s.G[i, k + 1] * g

    def __call__(s, t, y):
        t, y = np.broadcast_arrays(np.asarray(t, float), np.asarray(y, float)); i = np.clip(np.searchsorted(s.t, t, side="right") - 1, 0, len(s.t) - 2); f = ((t - s.t[i]) / (s.t[i + 1] - s.t[i]))[:, None]; return s.ligne(i, y) * (1 - f) + s.ligne(i + 1, y) * f

    def base(s, t, y):
        e = 1e-2; A, B = (s(t + e, y) - s(t - e, y)) / (2 * e), (s(t, y + e) - s(t, y - e)) / (2 * e); return A, B, u(np.cross(A, B)) * s.sens


def serre(ts, a, b):
    """Lignes de la maille entre a et b : la bande plie aux memes endroits que le cuir."""
    return np.r_[a, [t for t in ts if a + 1 < t < b - 1], b]


def trace(P, R, ts, ys=()):
    """Chemin (t, s) a coins arrondis, avec un point a chaque ligne de la maille traversee (ts en long, ys en travers)."""
    Q = np.array(conge(P, R, 9)); out = [Q[0]]
    for a, b in zip(Q[:-1], Q[1:]):
        k = [(t - a[0]) / (b[0] - a[0]) for t in ts if min(a[0], b[0]) + .8 < t < max(a[0], b[0]) - .8] if abs(b[0] - a[0]) > 1e-6 else []; k += [(y - a[1]) / (b[1] - a[1]) for y in ys if min(a[1], b[1]) + .8 < y < max(a[1], b[1]) - .8] if abs(b[1] - a[1]) > 1e-6 else []; n = int(math.ceil(abs(b[1] - a[1]) / 14.0)) if not k else 1; k = sorted(k) + [i / n for i in range(1, n)] + [1.0]; out += [a + (b - a) * f for f in k]
    return np.array(out)


def traces(rang, c, d, a, n, dos, bras):
    """Chemins (t, s) des rubans et des rangs de points d'un siege. c, d, a : assise, dossier, appuie-tete ; n : ses nappes par nom. Rend des dict(genre ruban ou point, nom, nappe, S : la Peau, ch, n, leve, droit, suite : la bande continue la precedente)."""
    R = []; K = RUBAN / 2; Q = np.array([3.0] + Q_BOURRELET[::-1]); V = lambda P: dossier_vers_siege(P, rang); ta, td, tt = n["assise_flanc_ext"].ts, n["dossier_flanc_ext"].ts, n["tete_bande"].ts; e = d.E
    def met(genre, nom, nappe, S, ch, n=1, leve=.2, droit=True, **k): R.append(dict(genre=genre, nom=nom, nappe=nappe, S=S, ch=np.asarray(ch, float), n=n, leve=leve, droit=droit, **k))
    for sg in (1, -1):
        nom = "ext" if sg > 0 else "int"; T, q = np.meshgrid(ta, Q * sg, indexing="ij"); S = Peau(ta, c.dessus(T, q, 1), 0, (sg, .3, 0), 8); met("ruban", "ruban_a_" + nom, "assise", S, [(t, K) for t in serre(ta, c.E.ou(0, 4), c.L - 2)])
        T, q = np.meshgrid(td, Q * sg, indexing="ij"); S = Peau(td, V(d.dessus(T, q, 1)), 0, (sg, 0, .3), 16); th, t2 = e.ou(1, 430), d.L - 19
        if rang == "AR" and sg > 0: h = d.t_reins; met("ruban", "ruban_d_" + nom, "dossier", S, trace([(h + .5, 72), (h + .5, K), (h + 80, K)], 27, td, S.s[int(np.searchsorted(td, h))]), 4, .30, False); bas = h + 80; suite_ = True
        else: bas = e.ou(1, -44); suite_ = False
        met("ruban", "ruban_d_" + nom, "dossier", S, [(t, K) for t in serre(td, bas, th)], suite=suite_); s1 = float(np.interp(t2, td, S.s[:, -2])) - 2; met("ruban", "ruban_d_" + nom, "dossier", S, trace([(th, K), (t2, K), (t2, s1 if rang == "MI" else 40)], 24, td, S.s[-3]), 6, .30, False, suite=True)
        W = np.array(W_FLANC[1:][::-1])                    # ourlet : un rang a une quinzaine de mm du bord roule des flancs
        for k, nf, t0, t1, w in ((c, n["assise_flanc_" + nom], c.E.ou(0, -6), c.L - 1, 17.0), (d, n["dossier_flanc_" + nom], e.ou(1, 26), e.ou(1, 470), 19.0)):
            if k is d and rang == "AR": continue
            T, q = np.meshgrid(nf.ts, W, indexing="ij"); S = Peau(nf.ts, nf.maille(T, q), 0, (sg, 0, 0), 12); t = serre(nf.ts, t0, t1); t = t[np.interp(t, nf.ts, S.s[:, -1]) > 48]; met("point", ("ourlet_a_" if k is c else "ourlet_d_") + nom, "assise" if k is c else "dossier", S, [(x, w) for x in t], leve=.25)
        x = np.r_[n["tete_bande"].qs[4:], [9]][:-1]; aa = n["tete_joue_ext"].qs[::-1][1:6]; T, q = np.meshgrid(tt, x, indexing="ij"); T2, q2 = np.meshgrid(tt, aa, indexing="ij"); G = V(np.concatenate([a.bande(T, q), a.joue(q2, T2)], 1) * np.array([sg, 1, 1])); S = Peau(tt, G, len(x) - 1, (sg * .4, 0, 1), 4); t0 = a.C.ou(1, 452, a.C.ou(0, 0)); tr = a.C.ou(1, 574, a.C.ou(0, -80, a.C.ou(1, 600)))
        for i, (s0, dt, r) in enumerate(((-4.5, 0, 21), (4.5, 9.0, 30))): met("point", "tete_%s_%d" % (nom, i), "tete", S, trace([(t0, s0), (tr + dt, s0), (tr + dt, float(np.interp(tr + dt, tt, S.s[:, 0])))], r, tt), leve=.30, droit=False)      # appuie-tete : double couture sur les cotes, qui traverse le dos sous le sommet (photo 05)
    if rang == "MI":
        D, nd = dos; T, q = np.meshgrid(nd.ts, nd.qs, indexing="ij"); G = nd.maille(T, q); o = lambda v: D.C.ou(1, v, D.C.ou(0, -100))
        for col, sg in ((0, 1), (len(nd.qs) - 1, -1)): met("point", "dos_%d" % (sg > 0), "dos", Peau(nd.ts, G, col, (0, 0, -1)), [(t, sg * 10.0) for t in serre(nd.ts, o(14), o(430))])
        met("point", "dos_haut", "dos", Peau(nd.ts, G, len(nd.qs) // 2, (0, .3, -1)), [(o(446), x) for x in np.linspace(-118, 118, 11)], droit=False)
    b, col, w, t0, t1 = (bras[0], 12, 16.5, 12, 12) if rang == "MI" else (bras[1], 18, 25.0, 12, 46); T, q = np.meshgrid(b.ts, b.qs, indexing="ij"); S = Peau(b.ts, b.maille(T, q), col, (-1, 0, 0) if rang == "MI" else (0, 0, 1))
    for sg in (1, -1): met("point", "%s_%d" % (b.nom, sg > 0), b.nom, S, [(t, sg * w) for t in serre(b.ts, t0, b.ts[-1] - t1)])
    return R

# ================================================================== passe de relief, entre la cuisson et la peinture
CUIR_CLAIR = (.610, .533, .418)                           # LIGHT SAND, 205 193 173 [M], en lineaire : la couleur des sieges se change ici
NOMS = ("couleur", "orm", "normale", "ao")


class Bruit:
    """Bruit lisse periodique (B-spline cubique sur une grille de tirages), centre, ecart type 1 ; coordonnees en mailles."""

    def __init__(s, dim, graine, n=None): n = n or {1: 8192, 2: 384, 3: 56}[dim]; s.f = np.random.default_rng(graine).standard_normal((n,) * dim).astype(np.float32); s.d = dim; s.k = 1.0; z = np.random.default_rng(1).random((dim, 20000)) * n; s.k = 1 / float(s(*z).std())

    def __call__(s, *x): from scipy import ndimage as ND; x = np.broadcast_arrays(*x); return s.k * ND.map_coordinates(s.f, np.stack([np.ravel(v) for v in x]), order=3, mode="grid-wrap", prefilter=False).reshape(np.shape(x[0]))


def facettes(nappes):
    """Triangles des nappes, tels que Blender coupe les quadrilateres : sommets (mm), (t, q), normales des sommets et numero de nappe."""
    V, N, A, K = [], [], [], []
    for k, n in enumerate(nappes):
        T, Q, f = n.grille(); P, M = n.maille(T, Q), n.normale(T, Q, n.douce); F = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); F = F[np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1) > 1e-4]; V.append(P[F]); N.append(M[F]); A.append(np.stack([T, Q], 1)[F]); K.append(np.full(len(F), k))
    return tuple(np.concatenate(x) for x in (V, A, N, K))


class Repere:
    """Retrouve, pour des points poses sur la maille, leur triangle et leurs poids."""

    def __init__(s, V, pas=5.0):
        from scipy.spatial import cKDTree
        s.V = V; P, I = [], []; l = np.maximum(np.linalg.norm(V[:, 1] - V[:, 0], axis=1), np.maximum(np.linalg.norm(V[:, 2] - V[:, 1], axis=1), np.linalg.norm(V[:, 0] - V[:, 2], axis=1))); n = np.clip(np.ceil(l / pas), 1, 40).astype(int)
        for m in np.unique(n):
            i = np.flatnonzero(n == m); a, b = np.meshgrid(np.arange(m + 1), np.arange(m + 1), indexing="ij"); g = a + b <= m; w = np.stack([a[g], b[g], (m - a - b)[g]], 1) / m; w = w * .97 + .01; P.append(np.einsum("kj,ijc->ikc", w, V[i]).reshape(-1, 3)); I.append(np.repeat(i, len(w)))
        s.P, s.I = np.concatenate(P), np.concatenate(I); s.T = cKDTree(s.P); e1, e2 = V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]; s.e1, s.e2, s.N = e1, e2, u(np.cross(e1, e2)); a, b, c = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); d = a * c - b * b; s.m = np.stack([c / d, -b / d, a / d], 1); s.l = np.sqrt(d) / l

    def __call__(s, p, k=8):
        """p (n, 3) -> triangle, poids (n, 3), ecart en mm."""
        C = s.I[s.T.query(p, k=k, workers=-1)[1]]; r = p[:, None] - s.V[C, 0]; h = np.abs((r * s.N[C]).sum(-1)); x, y = (r * s.e1[C]).sum(-1), (r * s.e2[C]).sum(-1); m = s.m[C]; a, b = m[..., 0] * x + m[..., 1] * y, m[..., 1] * x + m[..., 2] * y; hors = np.maximum(0, -np.minimum(np.minimum(a, b), 1 - a - b)) * s.l[C]; e = hors + 3 * h; j = e.argmin(1); i = np.arange(len(p)); a, b = a[i, j], b[i, j]; w = np.clip(np.stack([1 - a - b, a, b], 1), 0, 1); return C[i, j], w / w.sum(1, keepdims=True), e[i, j]


class Fil:
    """Couture : ligne brisee en mm. Rend la distance d'un point au fil, son abscisse le long du fil et le cote (signe)."""

    def __init__(s, P, pas=.8):
        from scipy.spatial import cKDTree
        P = np.asarray(P, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; P = P[np.r_[True, np.diff(l) > 1e-6]]; l = l[np.r_[True, np.diff(l) > 1e-6]]; s.L = float(l[-1]); s.s = np.linspace(0, s.L, max(3, int(s.L / pas) + 1)); s.P = np.stack([np.interp(s.s, l, P[:, i]) for i in range(3)], 1); s.T = u(np.gradient(s.P, s.s, axis=0)); s.A = cKDTree(s.P)

    def __call__(s, p, N, loin=60.0):
        d, i = s.A.query(p, distance_upper_bound=loin, workers=-1); ok = np.isfinite(d); i = np.where(ok, i, 0); r = p - s.P[i]; t = s.T[i]; x = np.clip((r * t).sum(1), -1.0, 1.0); r = r - x[:, None] * t; return np.where(ok, np.linalg.norm(r, axis=1), 9e3), s.s[i] + x, np.sign((r * np.cross(N, t)).sum(1))


def fils_mi(R):
    """Toutes les coutures du siege maitre et des accoudoirs : nom -> (genre, Fil), et pour chaque nappe celles qui la marquent."""
    c, d, a, n, dos, bras = R; F = {}; C = {}
    for e in traces("MI", c, d, a, n, dos, bras) + [x for x in traces("AR", c, d, a, n, dos, bras) if x["nappe"] == "accoudoir_central"]: C.setdefault((e["genre"], e["nom"]), []).append(e["S"](e["ch"][:, 0], e["ch"][:, 1]))
    for (g, nom), P in C.items(): F[nom] = (g, Fil(np.concatenate(P)))
    f = lambda nom, N, t, q: F.__setitem__(nom, ("joint", Fil(N.F(t, q)))); T = lambda N: np.linspace(N.ts.min(), N.ts.max(), 900); X = np.linspace(-1, 1, 260)
    for s_, sg in (("ext", 1), ("int", -1)):
        N = n["assise_bourrelet_" + s_]; f("panneau_a_" + s_, N, T(N), sg * 1.0); N = n["dossier_bourrelet_" + s_]; f("panneau_d_" + s_, N, T(N), sg * 1.0); f("reins_" + s_, N, np.full(260, N.ts.min()), sg * np.linspace(1, 1.86, 260)); k = np.linspace(0, .97, 260); f("biais_" + s_, N, d.E.ou(1, H_LARGE) + 78 * k ** .82, sg * (1 + k)); N = n["tete_bande"]; f("joint_t_" + s_, N, T(N), sg * 1.0)
    N = n["assise_centre_av"]; f("couture_a", N, np.full(260, N.ts.min()), X); N = n["dossier_centre"]; f("travers", N, np.full(260, d.t_travers), X); f("reins_c", N, np.full(260, N.ts.min()), X)
    P = dict(assise_centre_ar=["panneau_a_ext", "panneau_a_int", "couture_a"], assise_centre_av=["panneau_a_ext", "panneau_a_int", "couture_a"], dossier_centre=["panneau_d_ext", "panneau_d_int", "travers", "reins_c"], dossier_reins=["reins_ext", "reins_int", "reins_c", "ruban_d_ext", "ruban_d_int", "ourlet_d_ext", "ourlet_d_int"], tete_bande=["joint_t_ext", "joint_t_int"] + ["tete_%s_%d" % (s_, i) for s_ in ("ext", "int") for i in (0, 1)], dossier_dos=["dos_0", "dos_1", "dos_haut"], accoudoir=["accoudoir_0", "accoudoir_1"], accoudoir_central=["accoudoir_central_0", "accoudoir_central_1"])
    for s_ in ("ext", "int"): P["assise_bourrelet_" + s_] = ["ruban_a_" + s_, "panneau_a_" + s_]; P["assise_flanc_" + s_] = ["ruban_a_" + s_, "ourlet_a_" + s_]; P["dossier_bourrelet_" + s_] = ["ruban_d_" + s_, "panneau_d_" + s_, "reins_" + s_, "biais_" + s_]; P["dossier_flanc_" + s_] = ["ruban_d_" + s_, "ourlet_d_" + s_]; P["tete_joue_" + s_] = ["joint_t_" + s_, "tete_%s_0" % s_, "tete_%s_1" % s_]
    return F, P


# genre : (profondeur du sillon en mm, demi-largeur, amplitude des petits plis, leur pas, leur portee, distance ou ils commencent)
COUTURE = dict(ruban=(.24, .9, .30, 9.5, 17.0, 8.4), point=(.26, .9, .17, 8.0, 10.0, 0.0), joint=(.30, .8, .34, 13.0, 24.0, 0.0))


def plis_de_couture(genre, d, s, cote, graine, B, douceur=1.0):
    """Relief (mm) autour d'une couture : sillon ou le fil tire le cuir, petits plis de tension en travers, irreguliers, qui meurent sur le panneau. Rend (relief, ombre de 0 a 1)."""
    p, w, amp, pas, portee, d0 = COUTURE[genre]; amp = amp * douceur; e = np.abs(d - d0); h = -p * np.exp(-(e / w) ** 2); x = np.maximum(d - d0, 0) if d0 else d; g = graine * 37.7 + (cote > 0) * 11.3; b1, b2 = B; k = .75 + .55 * np.clip(b1(s / 34.0 + g), -1.3, 1.6); r = portee * (1 + .30 * b1(s / 21.0 + g + 400)); y = s + .30 * x * b1(s / 46.0 + g + 900)
    v = b2(2 * y / pas, x / (1.5 * portee) + g); v2 = b2(2 * y / (2.3 * pas) + 70, x / (3.0 * portee) + g + 9); f = (np.sqrt(v * v + .05) - .75) * .75 + .25 * v; f2 = np.sqrt(v2 * v2 + .05) - .75; m = 1 - np.exp(-(x / 1.6) ** 2); return h + amp * np.clip(k, 0, 1.7) * m * (f * np.exp(-(x / r) ** 1.4) + .8 * f2 * np.exp(-(x / (1.9 * r)) ** 1.6)), np.exp(-(e / (1.5 * w)) ** 2)


def vie(n, p, t, q, B):
    """Ce que le cuir fait de lui-meme, en mm : ondulations tres douces partout, rides obliques et fines sur les grands panneaux tendus (cible du joueur), creux de compression la ou l'on s'assied."""
    b2, b3 = B; a = np.abs(q); h = .13 * b3(p[:, 0] / 34, p[:, 1] / 34, p[:, 2] / 34)
    if n.genre in ("flanc", "flanc_d", "joue", "dos", "bras"):
        x, y = (p[:, 2], p[:, 1]) if n.genre != "dos" else (p[:, 0], p[:, 1]); m = lisse(b2(x / 52 + 5, y / 40 + 3), -.7, .9)
        for an, l, z in ((.42, 5.2, .050), (-.62, 6.4, .042), (.10, 8.5, .040)): c, s_ = math.cos(an), math.sin(an); w = .8 * b2(x / 30 + 9 * an, y / 30); v = b2((-x * s_ + y * c) / l + w, (x * c + y * s_) / (6.5 * l) + 31 * an); h = h + z * m * (1.0 - 1.25 * np.sqrt(v * v + .015))
        if n.genre == "dos": h = h * .8
    elif n.genre in ("bourrelet", "bourrelet_d", "tete", "reins"):
        m = lisse(b2(p[:, 0] / 40 + 2, t / 46 + 8), -.6, 1.0)
        for an, l, z in ((.30, 6.0, .055), (-.42, 7.5, .045)): c, s_ = math.cos(an), math.sin(an); v = b2((-p[:, 0] * s_ + t * c) / l + .8 * b2(p[:, 0] / 28, t / 28 + 9 * an), (p[:, 0] * c + t * s_) / (5.0 * l) + 17 * an); h = h + z * m * (1.0 - 1.25 * np.sqrt(v * v + .015))
    elif n.genre in ("centre", "centre_d"):
        m = lisse(b2(p[:, 0] / 45 + 7, t / 38), -.3, 1.0) * lisse(1 - a, .02, .25); v = b2(t / 9.0 + .7 * b2(p[:, 0] / 30, t / 40), p[:, 0] / 46.0); h = h + .09 * m * (1.0 - 1.25 * np.sqrt(v * v + .02))
    return h



def fronces_fines(n, t, q):
    """Plis fins et vifs du coin avant, entre les fronces que la maille suit : longueurs, forces et penches irregulieres (photo 20). En mm."""
    c = n.i["c"]; S = c.t_sillons; a = np.abs(q); X = coupe(q, c.c(t), c.W(t, q), c.s(t), c.puff(t), c.g(t), c.xm(t), c.bas(t), c.levre(t), c.bande(t), c.pente(t)); E = coupe(np.full(len(t), 2.0), c.c(t), c.W(t, q), c.s(t), c.puff(t), c.g(t), c.xm(t), c.bas(t), c.levre(t), c.bande(t), c.pente(t)); d = np.hypot(E[0] - X[0], E[1] - X[1]); g = np.random.default_rng(41 if n.i["cote"] > 0 else 43); h = np.zeros(len(t)); y = S[0] - 14
    while y < S[-1] + 10:
        l, f, p, w, b = 16 + 46 * g.random() ** 1.6, .20 + .55 * g.random(), .50 * (g.random() - .5), 1.5 + 1.7 * g.random(), .010 * (g.random() - .5); e = t - y - p * d - b * d * d; k = cloche(y, .5 * (S[0] + S[-1]), .72 * (S[-1] - S[0])) ** .5; h = h + f * k * (.55 * np.exp(-((np.abs(e) - 2.1 * w) / (1.5 * w)) ** 2) - np.exp(-(e / w) ** 2)) * lisse(d, 1.0, 5.0) * (1 - lisse(d, .35 * l, l)); y += 7.0 + 9.0 * g.random()
    return np.where(a <= 2, h, 0)


def usage(n, t, q, B):
    """Traces d'un avion presque neuf : poli de 0 a 1 la ou l'on s'assied, glisse et pose la main ; hale de 0 a 1 ou la peau a touche le cuir clair."""
    b2 = B[0]; a = np.abs(q); z = np.zeros(len(t)); nuage = .72 + .28 * np.clip(b2(t / 37 + 3, q * 3.1 + 8), -1.5, 1.5)
    if n.genre == "bourrelet":                            # nez de l'assise : la cuisse glisse sur la crete des bourrelets
        L = n.i["c"].E.ou(0, 392); w = cloche(t, L, 74) * cloche(a, 1.5, .55); return w * nuage, .55 * w * nuage
    if n.genre in ("centre", "centre_d"): w = .55 * lisse(1 - a, 0, .6); return w * nuage, z
    if n.genre == "reins": return .35 * lisse(1.6 - a, 0, .7) * nuage, z
    if n.genre == "tete": w = cloche(t, n.i["a"].C.ou(1, 520), 62) * lisse(1 - a, 0, .5); return .7 * w * nuage, .45 * w * nuage
    if n.genre == "bras": L = n.i["b"].L; w = lisse(np.minimum(t, L - t), 6, 34); return .8 * w * nuage, .6 * w * nuage
    return z, z


def relief(D, prefixe="sieges", lire=None):
    """Passe complete sur la planche S du dossier de travail D."""
    import os, json, time
    from concurrent.futures import ThreadPoolExecutor
    from scipy import ndimage as ND
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None; t0 = time.time(); f = lambda s: os.path.join(D, prefixe + "_" + s); note = f("relief.json"); anc = json.load(open(note)) if os.path.exists(note) else {}
    for n in NOMS:                                        # cartes brutes : relues telles quelles si la cuisson n'a pas ete refaite depuis
        a, b = f(n + ".png"), f(n + "_cuite.png")
        if not os.path.exists(b) or anc.get(n) != os.path.getmtime(a): open(b, "wb").write(open(a, "rb").read())
    lis = lambda n, m="RGB": np.asarray(Image.open(f(n + "_cuite.png")).convert(m)); P = np.load(f("position.npy"))[::-1]; H = P.shape[0]; ordre = open(os.path.join(D, "finitions_ordre.txt"), encoding="utf-8").read().split("\n"); num = np.round((np.asarray(Image.open(f("finition.png")).convert("RGB"))[..., 0].astype(np.float32) - .5) / 2).astype(np.int16) - 1; plein = P[..., 0] > -99; cuir = plein & (num == ordre.index("cuir_clair")); print("planche %d, cuir %.0f %% ; %.1f s" % (H, 100 * cuir.mean(), time.time() - t0), flush=True)
    # la maille du siege maitre, du dos et des accoudoirs, dans leur repere
    c, na = nappes_assise("MI"); d, nd_ = nappes_dossier("MI"); a, nt = nappes_tete("MI"); dos = nappe_dos("MI"); bras = nappes_bras(); NN = [n for n in na + nd_ + nt + [dos[1], bras[0]] if n.fin == "cuir_clair"]; noms = {n.nom: n for n in na + nd_ + nt}; FI, PAR = fils_mi((c, d, a, noms, dos, bras)); print("nappes %d, coutures %d ; %.1f s" % (len(NN) + 1, len(FI), time.time() - t0), flush=True)
    I, J = np.nonzero(cuir); p = P[I, J].astype(float); x, aa, y = p[:, 0], -p[:, 1], p[:, 2]; ar = aa < -198.5; L = np.stack([np.where(ar, (x - 10.1) * IN, (np.abs(x) - 12.0) * IN), (y - SOL) * IN, np.where(ar, 440 + (213.5 + aa) * IN, 440 - (aa + 192.7) * IN)], 1); del p, x, y
    tri = np.full((H, H), -1, np.int32); W = np.zeros((len(I), 3), np.float32); TT = []; base = 0; K = []
    for g, NL in ((~ar, NN), (ar, [bras[1]])):
        V, A, N, k = facettes(NL); R = Repere(V); ou = np.flatnonzero(g)
        for z in np.array_split(ou, max(1, len(ou) // 400000)):
            i, w, e = R(L[z]); ok = e < .6; W[z] = w; tri[I[z[ok]], J[z[ok]]] = i[ok] + base
        TT.append((V, A, N)); K.append(k + (0 if NL is NN else len(NN))); base += len(V)
    NN = NN + [bras[1]]; V, A, N = (np.concatenate(x) for x in zip(*TT)); K = np.concatenate(K); sur = tri[I, J] >= 0; print("pixels de cuir retrouves sur les nappes : %.1f %% ; %.1f s" % (100 * sur.mean(), time.time() - t0), flush=True)
    # sens des axes de la planche sur chaque triangle, d'apres la carte des positions
    LL = np.zeros((H, H, 3), np.float32); LL[I, J] = L; dT = np.zeros((len(V), 3)); dB = np.zeros((len(V), 3)); nT = np.zeros(len(V)); nB = np.zeros(len(V)); m = (tri[:, 1:] >= 0) & (tri[:, 1:] == tri[:, :-1]); i = tri[:, 1:][m]; v = LL[:, 1:][m] - LL[:, :-1][m]; dT = np.stack([np.bincount(i, v[:, j], len(V)) for j in range(3)], 1); nT = np.bincount(i, None, len(V)); m = (tri[1:] >= 0) & (tri[1:] == tri[:-1]); i = tri[1:][m]; v = LL[:-1][m] - LL[1:][m]; dB = np.stack([np.bincount(i, v[:, j], len(V)) for j in range(3)], 1); nB = np.bincount(i, None, len(V)); del LL, m, i, v
    dT, dB = dT / np.maximum(nT, 1)[:, None], dB / np.maximum(nB, 1)[:, None]; bon = (nT > 0) & (nB > 0)
    if (~bon).any():                                      # triangles d'un seul pixel : l'axe du plus proche voisin de la meme nappe
        from scipy.spatial import cKDTree
        G = V.mean(1); 
        for k in np.unique(K[~bon]): s_, r = np.flatnonzero(~bon & (K == k)), np.flatnonzero(bon & (K == k)); j = r[cKDTree(G[r]).query(G[s_])[1]] if len(r) else None; dT[s_], dB[s_] = (dT[j], dB[j]) if len(r) else ((1, 0, 0), (0, 1, 0))
    px = float(np.median(np.linalg.norm(dT[bon], axis=1))); sens = np.sign((np.cross(dT, dB) * N.mean(1)).sum(1)); print("un pixel : %.3f mm ; axes retournes : %d triangles" % (px, (sens[bon] < 0).sum()), flush=True); sens[sens == 0] = 1
    b1, b2, b3 = Bruit(1, 5), Bruit(2, 6), Bruit(3, 7); SX, SY, HH, OM, PO, HA = (np.zeros((H, H), np.float32) for _ in range(6)); ids = tri[I, J]; numero = {n: i for i, n in enumerate(FI)}

    def lot(z):
        k = ids[z]; w = W[z].astype(float); tq = np.einsum("ij,ijc->ic", w, A[k]); Nb = u(np.einsum("ij,ijc->ic", w, N[k])); pl = L[z]; T = u(dT[k] - (dT[k] * Nb).sum(1, keepdims=True) * Nb); B = np.cross(Nb, T) * sens[k][:, None]; nh = np.zeros_like(pl); h, om, po, ha = (np.zeros(len(z)) for _ in range(4))
        for q in np.unique(K[k]):
            i = np.flatnonzero(K[k] == q); n = NN[q]; t, s_ = tq[i, 0], tq[i, 1]; nh[i] = n.normale(t, s_, n.F) if n.genre else Nb[i]; hh = 0 * t if not n.genre else vie(n, pl[i], t, s_, (b2, b3)) + (fronces_fines(n, t, s_) if n.genre == "bourrelet" else 0); po[i], ha[i] = usage(n, t, s_, (b2, b3)); oo = np.zeros(len(i))
            for nom in PAR.get(n.nom, []):
                g, fil = FI[nom]; dd, ss, co = fil(pl[i], Nb[i]); j = np.flatnonzero(dd < 60)
                if len(j): r, o_ = plis_de_couture(g, dd[j], ss[j], co[j], numero[nom], (b1, b2), .25 if n.genre == "reins" else 1.0); hh[j] += r; oo[j] = np.maximum(oo[j], o_ * (1.0 if g == "joint" else .35))
            h[i], om[i] = hh, oo
        c_ = np.maximum((nh * Nb).sum(1), .2); a_, b_ = I[z], J[z]; SX[a_, b_] = (nh * T).sum(1) / c_; SY[a_, b_] = (nh * B).sum(1) / c_; HH[a_, b_] = h; OM[a_, b_] = om; PO[a_, b_] = po; HA[a_, b_] = ha
    zz = np.flatnonzero(sur); lots = np.array_split(zz, max(1, len(zz) // 150000))
    with ThreadPoolExecutor(6) as ex: list(ex.map(lot, lots))
    print("normales exactes et relief : %.1f s" % (time.time() - t0), flush=True)
    # pentes du relief peint, sans deborder d'un ilot sur l'autre
    M = tri >= 0; KK = np.where(M, K[np.maximum(tri, 0)], -1); gx, gy = np.zeros((H, H), np.float32), np.zeros((H, H), np.float32)
    for g, ax in ((gx, 1), (gy, 0)):
        q = np.diff(HH, axis=ax); v = (np.diff(KK, axis=ax) == 0) & (M[:, 1:] & M[:, :-1] if ax else M[1:] & M[:-1]); q = np.where(v, q, 0); s_ = np.zeros((H, H), np.float32); n_ = np.zeros((H, H), np.float32); hi, lo = ((slice(None), slice(1, None)), (slice(None), slice(None, -1))) if ax else ((slice(1, None),), (slice(None, -1),)); s_[hi] += q; n_[hi] += v; s_[lo] += q; n_[lo] += v; g[:] = s_ / np.maximum(n_, 1) / px
    X, Y = SX - gx, SY + gy; g = np.minimum(1, 1.9 / np.maximum(np.hypot(X, Y), 1e-6)); X, Y = X * g, Y * g      # ligne vers le bas : le haut de la planche est du cote - ; pas de pente de plus de 62 degres
    flou = lambda a, s_: ND.gaussian_filter(np.where(M, a, 0).astype(np.float32), s_ / px) / np.maximum(ND.gaussian_filter(M.astype(np.float32), s_ / px), 1e-3)
    # creux et cretes : divergence des pentes a deux echelles ; positif dans un creux
    div = -(np.gradient(np.where(M, X, 0), axis=1) - np.gradient(np.where(M, Y, 0), axis=0)) / px; bord = ND.binary_erosion(M, iterations=2); div = np.where(bord, div, 0); cr = np.zeros((H, H), np.float32)
    for s_, k in ((1.1, .55), (3.0, .45)): cr += k * np.clip(flou(div, max(s_, .8 * px)) * s_ * 2.2, -1, 1)
    creux_, crete = np.clip(cr, 0, 1), np.clip(-cr, 0, 1); z = (I[sur], J[sur]); pl = L[sur]; nu = [(.6 * b3(*(pl[i].T / 23.0 + 11)) + .4 * b3(*(pl[i].T / 8.0 + 3))) for i in np.array_split(np.arange(len(pl)), max(1, len(pl) // 500000))]; nu = np.concatenate(nu); cl = np.concatenate([b3(*(pl[i].T / 31.0 + 27)) for i in np.array_split(np.arange(len(pl)), max(1, len(pl) // 500000))])
    C, O, NO, AO = lis("couleur").copy(), lis("orm").copy(), lis("normale").copy(), lis("ao", "L").copy(); srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 1e-9, 1) ** (1 / 2.4) - .055); o8 = lambda x: np.clip(np.round(x * 255), 0, 255).astype(np.uint8)
    k_, r_, o_, p_, h_ = creux_[z], crete[z], OM[z], np.clip(PO[z], 0, 1), np.clip(HA[z], 0, 1); v = (1 + .016 * np.clip(cl, -2.2, 2.2) + .010 * np.clip(nu, -2.2, 2.2) + .035 * r_) * (1 - .20 * k_) * (1 - .30 * o_); T = np.stack([v * (1 + .004 * cl), v * (1 - .02 * k_), v * (1 - .006 * cl - .05 * k_)], 1) * (1 - h_[:, None] * np.array((.022, .032, .048))); C[z] = o8(srgb(T * np.array(CUIR_CLAIR)))
    reste = cuir & ~M; C[reste] = o8(srgb(np.array(CUIR_CLAIR) * 1.0)); rug = np.clip(.465 - .065 * np.clip(1.6 * r_, 0, 1) + .11 * k_ + .032 * np.clip(nu, -2.2, 2.2) + .05 * o_ - .045 * p_, .36, .66); O[z[0], z[1], 1] = o8(rug); O[z[0], z[1], 2] = 0; O[reste, 1] = o8(.465)
    nn = u(np.stack([X[z], Y[z], np.ones(len(z[0]))], 1)); NO[z] = o8(np.stack([.5 + .5 * nn[:, 0], .5 - .5 * nn[:, 1], .5 + .5 * nn[:, 2]], 1)); ao = AO[z] / 255.0; ao = np.where(np.isin(KK[z], [i for i, n in enumerate(NN) if n.nom == "dossier_reins"]), 1 - .35 * (1 - ao), ao); AO[z] = o8(ao * (1 - .55 * k_) * (1 - .45 * o_))
    # bord des ilots : reprend le pixel retouche le plus proche, pour qu'aucun lisere de l'ancienne teinte ne reste
    marge = ~plein & (lis("couleur").sum(2) > 0); ij = ND.distance_transform_edt(~plein, return_distances=False, return_indices=True); q = (ij[0][marge], ij[1][marge])
    for im in (C, O, NO, AO): im[marge] = im[q]
    for n, im in zip(NOMS, (C, O, NO, AO)): Image.fromarray(im).save(f(n + ".png"), compress_level=3); anc[n] = os.path.getmtime(f(n + ".png"))
    json.dump(anc, open(note, "w")); s_ = np.hypot(X[z], Y[z]); print("pente : mediane %.1f deg, 95 %% %.1f deg, plus grande %.0f deg ; relief peint %.2f a %.2f mm ; rugosite %.2f a %.2f ; %.1f s" % (*np.degrees(np.arctan(np.percentile(s_, [50, 95, 100]))), HH.min(), HH.max(), rug.min(), rug.max(), time.time() - t0)); return dict(SX=SX, SY=SY, X=X, Y=Y, HH=HH, M=M, KK=KK, cr=cr, px=px)


if __name__ == "__main__":
    import sys; relief(sys.argv[1])
