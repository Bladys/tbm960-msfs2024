"""Surface de reference du fuselage du TBM 960 (repere H : x gauche, y haut, a vers le nez, pouces, origine = axe de calage des pales ; bras officiel = (43,25 - a) x 0,0254 m).
Chaque section a = cste est etoilee autour de (0, Y0) : R(theta, a), theta = 0 en haut, 90 a gauche, 180 en bas ; la droite est le miroir.
Sources : photo d'usine du fuselage nu (toit, ventre, coutures), photos de TBM 960 calees ensemble (faisceau.py), plan trois vues (largeurs), capot moteur deja modelise (joint arriere du capot : a = -73,15)."""
import os, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); Y0 = 3.0; A_CAPOT = -73.15; A_CADRE = -363.6      # raccord du capot, cadre arriere du fuselage metallique
arm = lambda a: (43.25 - np.asarray(a, float)) * .0254
a_de = lambda b: 43.25 - np.asarray(b, float) / .0254
def pchip(x, y):
    """interpolation monotone C1 (Fritsch-Carlson), x croissant."""
    x = np.asarray(x, float); y = np.asarray(y, float); h = np.diff(x); d = np.diff(y) / h; m = np.zeros_like(x)
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0: w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]; m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    m[0] = ((2 * h[0] + h[1]) * d[0] - h[0] * d[1]) / (h[0] + h[1]); m[-1] = ((2 * h[-1] + h[-2]) * d[-1] - h[-1] * d[-2]) / (h[-1] + h[-2])
    for k, a, b in ((0, 0, 1), (-1, -1, -2)):                                  # bouts : jamais de depassement
        if m[k] * d[a] <= 0: m[k] = 0.0
        elif d[a] * d[b] <= 0 and abs(m[k]) > 3 * abs(d[a]): m[k] = 3 * d[a]
    def f(q):
        q = np.asarray(q, float); i = np.clip(np.searchsorted(x, q) - 1, 0, len(h) - 1); t = (q - x[i]) / h[i]; t = np.where(q < x[0], np.minimum(t, 0), t); H = h[i]
        v = (1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * H * m[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * H * m[i + 1]
        return np.where(q < x[0], y[0] + m[0] * (q - x[0]), np.where(q > x[-1], y[-1] + m[-1] * (q - x[-1]), v))
    return f
def lisse(x, y, pas=2.0, sigma=6.0):
    """table -> fonction C2 : pchip puis filtre gaussien (bords prolonges par la tangente)."""
    f = pchip(x, y); g = np.arange(x[0] - 5 * sigma, x[-1] + 5 * sigma, pas); v = f(g); k = np.arange(-int(4 * sigma / pas), int(4 * sigma / pas) + 1) * pas; w = np.exp(-.5 * (k / sigma) ** 2); w /= w.sum()
    n = len(k) // 2; gg = np.concatenate([g[0] + np.arange(-n, 0) * pas, g, g[-1] + np.arange(1, n + 1) * pas]); s = np.convolve(f(gg), w, "valid"); return pchip(g, s)
def _t(txt): return np.array([[float(v) for v in l.split("/")] for l in txt.split()])[::-1].T      # 'a/valeur' du nez vers la queue
# --- lignes maitresses (a / valeur, pouces) ---------------------------------------------------------------------------------------------------------------------------
PONT = pchip(*_t("-60/15.75 -70/16.52 -77.35/17.06 -86.2/17.78 -94.5/18.45 -106/19.3 -116/20.0"))                                  # dessus du nez, prolonge sous la verriere
TOIT = lisse(*_t("-60/36.2 -110/36.7 -140/36.72 -150/36.7 -161/36.25 -173/35.8 -184/35.45 -195.4/35.05 -224/34.0 -254/32.95 -282/31.85 -299.6/30.7 -313.7/29.6 -327.8/28.55 -343/27.6 -354.9/27.0 -363.5/26.55 -384/25.4 -404/24.3"), sigma=5.0)
VENTRE = lisse(*_t("-60/-24.72 -70/-25.0 -77.35/-25.12 -87.5/-25.24 -91/-25.30 -97/-25.43 -103/-25.56 -109/-25.69 -115/-25.84 -121/-26.0 -127/-26.16 -133/-26.32 -139/-26.5 -146/-26.78 -153.6/-27.2 -162/-27.6 -170/-27.75 -188/-27.75 -202/-27.2 -216/-26.1 -230/-24.4 -243/-22.25 -254/-20.1 -265/-17.75 -280/-14.0 -300/-8.5 -322/-2.55 -340.5/2.48 -354.2/6.23 -364.3/9.12 -384/14.7 -404/20.4"), sigma=4.0)
LARGEUR = lisse(*_t("-60/25.21 -69.3/25.63 -77.35/25.80 -88/25.95 -98/26.05 -120/26.12 -160/26.14 -200/26.10 -215/25.75 -225/25.25 -235/24.55 -245/23.65 -255/22.65 -265/21.55 -275/20.35 -285/19.05 -295/17.6 -305/16.1 -315/14.55 -325/12.95 -335/11.3 -345/9.6 -355/7.95 -363.6/6.0 -384/3.6 -404/1.7"), sigma=4.0)
HLARG = lisse(*_t("-60/-1.5 -77.35/0.0 -95/1.0 -120/2.6 -150/3.6 -185/3.4 -215/3.2 -245/4.2 -275/7.0 -300/10.0 -325/13.4 -345/16.0 -363.6/18.05 -384/20.2 -404/22.45"), sigma=6.0)      # hauteur du maitre-bau
N_HAUT = lisse(*_t("-60/2.95 -77.35/2.9 -95/2.8 -115/2.7 -150/2.70 -215/2.65 -245/2.55 -285/2.45 -363.6/2.5 -404/2.3"), sigma=6.0)      # exposants des demi-sections
N_PONT = lisse(*_t("-60/2.95 -77.35/2.9 -86/3.0 -95/3.3 -103/3.8 -110/4.2 -130/4.3"), sigma=3.0)      # l'epaule du nez se resserre vers le pare-brise
N_BAS = lisse(*_t("-60/3.25 -77.35/3.3 -110/3.3 -150/3.2 -200/3.0 -240/2.75 -285/2.55 -363.6/2.5 -404/2.3"), sigma=6.0)
YC = lisse(*_t("-60/3.0 -235/3.0 -260/4.2 -280/6.3 -300/9.2 -325/13.4 -345/16.0 -363.6/18.0 -384/20.2 -404/22.4"), sigma=5.0)      # centre des sections : Y0 = 3 jusqu'a la porte cabine, puis il suit la queue
def _rayon(th, T, B, w, yw, nh, nb, yc=Y0):
    """rayon depuis (0, yc) d'une section superelliptique (haut nh, bas nb), par dichotomie vectorisee."""
    c, s = np.cos(th), np.sin(th); lo = np.zeros(np.broadcast(th, T).shape); hi = lo + 90.0
    for _ in range(46):
        m = (lo + hi) / 2; x = np.maximum(np.abs(m * s), 1e-9); y = yc + m * c - yw; y = np.where(np.abs(y) < 1e-9, 1e-9, y); h = np.where(y >= 0, T - yw, yw - B); n = np.where(y >= 0, nh, nb); f = (x / w) ** n + (np.abs(y) / h) ** n; lo = np.where(f < 1, m, lo); hi = np.where(f < 1, hi, m)
    return (lo + hi) / 2
def tube(th, a):
    """cabine et fuselage arriere, prolonges fictivement vers l'avant sous le capot."""
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); ep = .38 * np.exp(-((np.degrees(np.abs(th)) - 48) / 12.5) ** 2) * np.clip((a + 300) / 60, 0, 1) ** 2 * (3 - 2 * np.clip((a + 300) / 60, 0, 1))      # epaule un peu plus pleine que la superellipse (coins de hublots)
    return _rayon(th, TOIT(a), VENTRE(a), LARGEUR(a), HLARG(a), N_HAUT(a), N_BAS(a), YC(a)) + ep
def _pont0(th, a): return _rayon(th, PONT(a), VENTRE(a), LARGEUR(a), HLARG(a), N_PONT(a), N_BAS(a))
# pied du pare-brise, mesure sur quatre avions (F-HAHF, N330KT, N961PG, N960DH) et sur la vue de dessus officielle : couture |x| -> a, hauteur de la tole a la couture |x| -> y [M] +/- 0,3 in
PIED_A = pchip([0, 1.6, 4, 6, 8, 10, 12, 14, 16, 18, 20, 21, 22, 23], [-93.75, -93.8, -93.9, -94.1, -94.5, -94.95, -95.35, -95.85, -96.35, -96.95, -97.7, -98.05, -98.45, -98.8])
PIED_Y = pchip([0, 2, 4, 7, 9.7, 12.3, 14.9, 18.1, 21.5, 23.1], [18.395, 18.37, 18.28, 18.00, 17.6, 17.2, 16.7, 16.0, 15.0, 14.5])
_D = None
def _pied():
    """correction du dessus du nez au pied du pare-brise : theta, a de la couture, ecart radial ; nulle au joint du capot et sur les flancs."""
    global _D
    if _D is None: x = np.linspace(0, 23, 140); y, b = PIED_Y(x), PIED_A(x); t = np.arctan2(x, y - Y0); d = np.hypot(x, y - Y0) - _pont0(t, b); _D = (np.r_[t, np.radians([68.0, 73.0, 180.0])], np.r_[b, -101.0, -103.0, -103.0], np.r_[d, d[-1] * .35, 0.0, 0.0])
    return _D
def pont(th, a):
    """nez : suite du capot, prolongee fictivement sous la verriere ; vers le pied du pare-brise il s'arrondit davantage que la section du capot."""
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); T, B, D = _pied(); t = np.abs(th); q = np.clip((-75.5 - a) / (-75.5 - np.interp(t, T, B)), 0, 1); return _pont0(th, a) + np.interp(t, T, D) * q * q * (3 - 2 * q)
def xy(th, r, a=-150.0): return r * np.sin(th), YC(a) + r * np.cos(th)
# --- verriere : surface lisse ajustee par ajuster_verriere.py sur les points mesures (grille theta x a) -----------------------------------------------------------------
_V = None
def _verriere():
    global _V
    if _V is None: z = np.load(os.path.join(ICI, "verriere.npz")); _V = (z["th"], z["a"], z["R"], z["sth"], z["sa"])
    return _V
def _cubique(R, i, t, axe):
    """interpolation cubique (Catmull-Rom) le long d'un axe d'une grille."""
    n = R.shape[axe]; k = [np.clip(i + d, 0, n - 1) for d in (-1, 0, 1, 2)]; return k, [-.5 * t + t * t - .5 * t ** 3, 1 - 2.5 * t * t + 1.5 * t ** 3, .5 * t + 2 * t * t - 1.5 * t ** 3, -.5 * t * t + .5 * t ** 3]
def verriere(th, a):
    """R de la verriere (pare-brise, montants, avant du toit) ; valable pour A_V1 <= a <= A_V0."""
    T, A, R, _, _ = _verriere(); th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); u = np.clip((np.abs(th) - T[0]) / (T[1] - T[0]), 0, len(T) - 1.0001); v = np.clip((a - A[0]) / (A[1] - A[0]), 0, len(A) - 1.0001); i, j = u.astype(int), v.astype(int)
    ki, wi = _cubique(R, i, u - i, 0); kj, wj = _cubique(R, j, v - j, 1); ki[0] = np.where(i == 0, 1, ki[0]); return sum(wi[p] * wj[q] * R[ki[p], kj[q]] for p in range(4) for q in range(4))      # symetrie en theta = 0
def a_couture(th):
    """a de la couture inferieure du cadre de pare-brise (jonction nez / verriere) a l'angle theta ; -inf hors de la couture."""
    _, _, _, sth, sa = _verriere(); t = np.abs(np.asarray(th, float)); return np.where(t <= sth[-1], np.interp(t, sth, sa), -np.inf)
_C = None
def _corr(th, a):
    """ecart ajoute pres du capot (raccord.npz, ajuster_raccord.py) : la surface y est exactement celle du capot et de la peau du puits du train avant."""
    global _C
    if _C is None: z = np.load(os.path.join(ICI, "raccord.npz")); _C = (z["th"], z["a"], z["D"])
    T, A, D = _C; u = np.clip((th - T[0]) / (T[1] - T[0]), 0, len(T) - 1.0001); v = np.clip((a - A[0]) / (A[1] - A[0]), 0, len(A) - 1.0001); i, j = u.astype(int), v.astype(int); ki, wi = _cubique(D, i, u - i, 0); kj, wj = _cubique(D, j, v - j, 1); ki[0] = np.where(i == 0, 1, ki[0]); ki[3] = np.where(i + 2 > len(T) - 1, len(T) - 2, ki[3])
    return np.where(a <= A[0], 0.0, sum(wi[p] * wj[q] * D[ki[p], kj[q]] for p in range(4) for q in range(4)))
def rayon(th, a, brut=False):
    """surface exterieure complete du fuselage."""
    th, a = np.broadcast_arrays(np.abs(np.asarray(th, float)), np.asarray(a, float)); _, A, _, sth, sa = _verriere(); r = tube(th, a); nez = a > sa.max(); r = np.where(nez, pont(th, a), r); m = (a <= sa.max()) & (a >= A[0])
    if m.any():
        t, b = th[m], a[m]; p, v = pont(t, b), verriere(t, b); q = np.clip((np.interp(sth[-1], sth, sa) - b) / np.clip((t - sth[-1]) / np.radians(16.0) * 20.0, .02, 20.0), 0, 1)
        w = np.where(t <= sth[-1], (b <= a_couture(t)).astype(float), q * q * (3 - 2 * q))      # nez devant la couture du pare-brise, verriere derriere ; sous le bout de la couture, l'un passe a l'autre en douceur
        v = p + (v - p) * w; T = _verriere()[0]; v = np.where(t > T[-1], tube(t, b), v); r = r.copy(); r[m] = v
    return r if brut else r + _corr(th, a)
def point(th, a, d=0.0):
    """point(s) de la surface, a la distance d hors de la peau (d < 0 : dedans) ; theta < 0 = droite."""
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); r = rayon(th, a); P = np.stack([r * np.sin(th), YC(a) + r * np.cos(th), a], -1); return P if np.ndim(d) == 0 and d == 0 else P + np.asarray(d)[..., None] * normale(th, a)
def normale(th, a, e=1e-3, da=.05):
    """normale unitaire sortante (differences centrees)."""
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); q = lambda t, b: (lambda r: np.stack([r * np.sin(t), YC(b) + r * np.cos(t), b], -1))(rayon(t, b)); U = q(th + e, a) - q(th - e, a); V = q(th, a + da) - q(th, a - da); n = np.cross(V, U); n = n / np.linalg.norm(n, axis=-1, keepdims=True); s = np.stack([np.sin(th), np.cos(th), np.zeros_like(th)], -1); return np.where((n * s).sum(-1, keepdims=True) < 0, -n, n)
def theta_y(y, a, cote=1):
    """theta du point du flanc (cote = +1 gauche, -1 droite) a la hauteur y."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); lo, hi = np.zeros(y.shape), np.full(y.shape, np.pi)
    for _ in range(40): m = (lo + hi) / 2; v = YC(a) + rayon(m, a) * np.cos(m); lo = np.where(v > y, m, lo); hi = np.where(v > y, hi, m)
    return cote * (lo + hi) / 2
def theta_x(x, a, dessous=False):
    """theta du point du toit (ou du ventre si dessous) a l'abscisse x (signe conserve)."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); g = np.abs(x); lo, hi = (np.full(g.shape, np.radians(100.0)), np.full(g.shape, np.pi)) if dessous else (np.zeros(g.shape), np.full(g.shape, np.radians(80.0)))
    for _ in range(40): m = (lo + hi) / 2; v = rayon(m, a) * np.sin(m); c = (v > g) if dessous else (v < g); lo = np.where(c, m, lo); hi = np.where(c, hi, m)
    return np.where(x < 0, -1, 1) * (lo + hi) / 2
def flanc(y, a, cote=1, d=0.0): return point(theta_y(y, a, cote), a, d)
def toit(x, a, d=0.0): return point(theta_x(x, a), a, d)
def ventre(x, a, d=0.0): return point(theta_x(x, a, True), a, d)
