import sys
f = sys.argv[1]; t = open(f, encoding="utf-8").read()
def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110]); t = t.replace(a, b)
# façade sans rabat : elle s'arrete contre la joue des montants blancs
a = t.index("class Pliage:"); b = t.index("AV = Pliage("); t = t[:a] + '''class Pliage:
    """panneau plié en haut, posé RT mm derrière la tôle blanche : (u, v) en pouces, u vers la droite de l'observateur, v développé depuis le bas. profil : trois points (s, y) de la tôle blanche, de bas en haut"""
    def __init__(self, profil):
        Q = np.array([(-s, y) for s, y in profil], float) * K; t = np.diff(Q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1); r = RT * K; self.t, self.q0, self.q1 = t, Q[0] - r * n[0], Q[1] - r * (n[0] + n[1]) / (1 + n[0] @ n[1])
        self.vc = float(np.linalg.norm(self.q1 - self.q0)); self.n = np.c_[np.zeros(2), n[:, 1], n[:, 0]]; self.m = (self.n[0] + self.n[1]) / (1 + self.n[0] @ self.n[1])

    def v(self, y):
        """hauteur vraie (mm) -> position développée (mm)"""
        y0, y1 = self.q0[1] / K, self.q1[1] / K; return y - y0 if y <= y1 else self.vc / K + (y - y1) / self.t[1, 1]

    def normale(self, P):
        """normale sortante ; sur le pli, vecteur d'onglet (les faces décalées restent planes et parallèles)"""
        v = np.asarray(P, float).reshape(-1, 2)[:, 1]; return np.where((np.abs(v - self.vc) < 1e-4)[:, None], self.m, np.where((v < self.vc)[:, None], self.n[0], self.n[1]))

    def point(self, P, d=0.0):
        P = np.asarray(P, float).reshape(-1, 2); u, v = P.T; X = np.where((v <= self.vc)[:, None], self.q0 + v[:, None] * self.t[0], self.q1 + (v - self.vc)[:, None] * self.t[1]); d = np.asarray(d, float); return np.stack([u, X[:, 1], X[:, 0]], 1) + (d[:, None] if d.ndim else d) * self.normale(P)

    def mm(self, C, d=0.0): return self.point(np.asarray(C, float) * K, np.asarray(d, float) * K) / K


''' + t[b:]
rem('''AV = Pliage([(s, R(h)) for s, h in G.COQUE[:3]], 1, G.FACE_AV["lat"], G.CH_AV)''', '''AV = Pliage([(s, R(h)) for s, h in G.COQUE[:3]])''')
rem('''    v1, vc, f = AV.v(R(H_HAUT)), AV.vc / K, AV.u0 / K; b = f + 10.0; C = [(-b, 0), (-f, 0), (f, 0), (b, 0), (b, vc), (b, v1), (f, v1), (-f, v1), (-b, v1), (-b, vc)]; po''',
    '''    v1, vc, b = AV.v(R(H_HAUT)), AV.vc / K, G.FACE_AV["lat"] - .5; C = [(-b, 0), (b, 0), (b, vc), (b, v1), (-b, v1), (-b, vc)]; po''')
rem('''    plis = [[(-b, vc), (-f, vc), (-q, vc)], [(q, vc), (f, vc), (b, vc)], [(-f, 0), (-f, vc), (-f, v1)], [(f, 0), (f, vc), (f, v1)]]
''', '')
rem('''pliures=[np.array(p) * K for p in plis])''', '''pliures=[np.array(p) * K for p in ([(-b, vc), (-q, vc)], [(q, vc), (b, vc)])])''')
rem('''AV.n[len(AV.n) // 2]''', '''AV.n[1]''')
# platine : feuille de fond moins haute (crochets du cable)
rem('''cadre(-l / 2 - 13, l / 2 + 13, -h / 2 - 12, h / 2 + 13, 20, k=3)''', '''cadre(-l / 2 - 13, l / 2 + 13, -h / 2 - 12, h / 2 + 8, 19, k=3)''')
# brides : appui sur le vrai chanfrein de la caisse
rem('''; k = G.CH_AV[0] / G.CH_AV[1]; lat = lambda s_, e=0.0: G.FACE_AV["lat"] + k * s_ - e
    C = [(x - 8, -s - 24), (x - 40, -s - 24), (lat(34, 1.0), -34), (lat(51, 1.0), -51), (x - 25, -53), (x - 17, -45)]; p, v = Piece(), []
    C = adouci(C, [2, 2, 1, 1, 5, 6], 30)''', '''; D, c0, cs = G.DEMI, G.FACE_AV["lat"] + 5.0, 30.0; lat = lambda s_: c0 + (D - c0) * s_ / cs - .7      # chanfrein du montant blanc tel que la caisse l'a tracé : (321, 0) -> (372, 30)
    C = [(x - 8, -s - 24), (x - 38, -s - 24), (lat(18), -18), (D - .7, -cs), (D - .7, -55), (x - 24, -55), (x - 17, -47)]; p, v = Piece(), []
    C = adouci(C, [2, 2, 1, 1, 1, 5, 6], 30)''')
rem('''a, b = np.array([x - 17, -45.0]), np.array([x - 8, -s - 24]); m = a + (b - a) * .20''', '''a, b = np.array([x - 17, -47.0]), np.array([x - 8, -s - 24]); m = a + (b - a) * .18''')
open(f, "w", encoding="utf-8").write(t); print("ok")
