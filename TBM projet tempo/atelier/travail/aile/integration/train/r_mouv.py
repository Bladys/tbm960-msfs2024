R = [
('''    [1.735, 2.637, 2.840, -3.158, 6.607, 3.612, -6.911, 8.349], [1.831, 2.798, 2.898, -2.497, 7.170, 3.649, -6.700, 8.869], [1.837, 2.895, 2.872, -1.907, 7.772, 3.607, -6.477, 9.262],''',
 '''    [2.692, 2.342, 5.143, -3.080, 2.002, 3.881, -6.788, 7.083], [2.218, 2.593, 3.908, -2.759, 4.844, 3.753, -6.740, 8.065], [1.940, 2.829, 3.145, -2.048, 7.080, 3.640, -6.514, 9.000],'''),
('''La boucle : courbe de Bezier de degre 5 dont les points ont ete cherches une fois pour toutes (flexion la plus faible a longueur donnee, tous les 10 % de course), puis comparee a la boucle relevee sur la photo Daher b (amortisseur a .64)."""''',
 '''La boucle : courbe de Bezier de degre 5 dont les points ont ete cherches une fois pour toutes (flexion la plus faible a longueur donnee, tous les 10 % de course), puis comparee a la boucle relevee sur la photo Daher b (amortisseur a .64).
Amortisseur detendu (0 a .2), le mou part sur le cote et non vers l'avant : le train se replie dans cet etat et la boucle passe a .33 in (de son axe) derriere le bord avant de l'ouverture, a 1.2 in au-dessus de la peau une fois rentree [E].
Flexible hydraulique du verin : du coude de la valve selectrice, qui bascule avec le corps du verin, au tuyau fixe derriere la poche."""'''),
('''def poses(v):
    """N_OS reperes regulierement espaces le long du flexible, sans vrille ; Z suit le flexible"""
    P = courbe(float(v)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.linspace(0, L[-1], N_OS); O = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1)
    e = .06; T = np.stack([np.interp(np.minimum(s + e, L[-1]), L, P[:, i]) - np.interp(np.maximum(s - e, 0), L, P[:, i]) for i in range(3)], 1); T /= np.linalg.norm(T, axis=1)[:, None]
    x = np.array([1.0, 0, 0]); R = []
    for o, t in zip(O, T):
        x = _u(x - (x @ t) * t); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(t, x), t, o + BASE; R.append(M)
    return np.array(R)


CHAINES = {"FLEXIBLE_FREIN": dict(cle="amorti", parent="JAMBE", repos=poses(0.0), poses=poses)}''',
 '''def _reperes(P, n, x):
    """n reperes regulierement espaces le long d'une ligne, sans vrille depuis la direction x ; Z suit la ligne"""
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; s = np.linspace(0, L[-1], n); O = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1)
    e = .06; T = np.stack([np.interp(np.minimum(s + e, L[-1]), L, P[:, i]) - np.interp(np.maximum(s - e, 0), L, P[:, i]) for i in range(3)], 1); T /= np.linalg.norm(T, axis=1)[:, None]
    x = np.array(x, float); R = []
    for o, t in zip(O, T):
        x = _u(x - (x @ t) * t); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(t, x), t, o; R.append(M)
    return np.array(R)


def poses(v):
    """N_OS reperes le long du flexible de frein"""
    return _reperes(courbe(float(v)) + BASE, N_OS, (1, 0, 0))


# ------------------------------------------------------------------ flexible hydraulique du verin de train (positions absolues : il va d'une piece mobile a une piece fixe)
_VF, _VT = np.asarray(G.VERIN_FIXE, float), np.asarray(G.VERIN_TIGE0, float); _vz = _u(_VT - _VF); _vx = _u(np.array([0, 1.0, 0]) - _vz[1] * _vz); _vy = np.cross(_vz, _vx)      # repere du verin : x vers le haut, y vers l'avant, z le long de l'axe depuis l'oeil fixe
N_OS_V, LONGUEUR_V = 10, 4.68
COUDE_V = _VF + 2.96 * _vx - .44 * _vy + 1.05 * _vz                                      # bout du coude de la valve selectrice
TUYAU_V, T_TUYAU_V = np.array([46.70, -17.10, -165.38]), _u(np.array([-1.0, .22, -.18]))      # bout du tuyau rigide fixe et sa direction [E]


def courbe_v(t):
    """le corps du verin bascule de 9,7 degres pendant le repli et rapproche son coude du tuyau de .44 in : le flexible, de longueur constante, pend alors un peu plus bas"""
    C = G.etat(dict(volet=0, aileron=0, tab=0, train=min(max(float(t), 0.0), 1.0), amorti=0, roue=0))["VERIN_CORPS"]; S = G.applique(C, COUDE_V); ts = G.applique(C, COUDE_V - _vz) - S; F = TUYAU_V; u = _u(F - S); n = np.array([0, -1.0, -.05]); n = _u(n - (n @ u) * u)
    def b(k): return _BZ @ np.array([S, S + 1.15 * ts, S * .62 + F * .38 + n * k, S * .38 + F * .62 + n * k, F - 1.15 * T_TUYAU_V, F])
    lo, hi = 0.0, 3.0
    for _ in range(40):
        k = (lo + hi) / 2
        if _lg(b(k)) > LONGUEUR_V: hi = k
        else: lo = k
    return b((lo + hi) / 2)


def poses_v(t):
    """N_OS_V reperes le long du flexible du verin"""
    return _reperes(courbe_v(t), N_OS_V, (0, 0, 1))


CHAINES = {"FLEXIBLE_FREIN": dict(cle="amorti", parent="JAMBE", repos=poses(0.0), poses=poses), "FLEXIBLE_VERIN": dict(cle="train", repos=poses_v(0.0), poses=poses_v)}'''),
]
