# ================================================================== relief de la porte : (x, y, a) -> u, a, d, e, w, base du chant, profondeur de la face vue
def tps(Q, z, P, lisse=.004):
    """surface lisse (plaque mince) par des points : Q (n, 2), z (n,), evaluee en P (m, 2)."""
    Q = np.asarray(Q, float); z = np.asarray(z, float); n = len(Q); U = lambda r2: np.where(r2 > 1e-12, .5 * r2 * np.log(np.maximum(r2, 1e-12)), 0.0); c, s = Q.mean(0), Q.std()
    q = (Q - c) / s; A = np.zeros((n + 3, n + 3)); A[:n, :n] = U(((q[:, None] - q) ** 2).sum(2)) + lisse * np.eye(n); A[:n, n] = 1; A[:n, n + 1:] = q; A[n:, :n] = A[:n, n:].T; k = np.linalg.solve(A, np.r_[z, 0, 0, 0]); out = np.empty(len(P))
    for i in range(0, len(P), 40000):
        p = (P[i:i + 40000] - c) / s; out[i:i + 40000] = U(((p[:, None] - q) ** 2).sum(2)) @ k[:n] + k[n] + p @ k[n + 1:]
    return out


# face vue de la garniture : points releves (x, y, a) sur les photos calees [M], completes par des points (a, y, d)
FACE_H = [(17.5, 27.4, -134.1), (22.74, 10.23, -143.73), (23.43, 10.5, -135.26), (21.36, 7.68, -116.17), (22.19, 10.34, -115.94), (22.62, 11.76, -115.81), (23.23, 13.16, -115.74), (21.41, 8.04, -116.11), (21.14, 5.79, -116.37),
          (22.43, 7.35, -143.6), (22.44, 4.4, -142.5), (22.33, 1.4, -141.5), (22.0, -.8, -140.65), (21.3, -2.65, -139.5), (20.95, -2.47, -135.9), (20.6, -4.5, -133.0), (20.45, -7.0, -130.0), (20.24, -10.27, -125.74), (20.5, -4.0, -127.0), (20.5, 0.0, -126.5), (20.9, 2.5, -131.0), (20.75, 1.0, -119.0), (20.6, -8.0, -119.0)]
FACE_D = [(-144.3, 12.0, -3.45), (-144.3, 15.0, -3.45), (-144.3, 20.0, -3.20), (-144.2, 24.5, -3.0), (-142.5, 27.3, -2.95), (-138.0, 27.6, -2.95), (-130.0, 24.3, -2.75), (-126.0, 21.6, -2.80), (-122.0, 18.9, -2.90), (-119.0, 16.6, -2.90), (-130.0, 9.6, -2.80), (-130.0, 11.4, -2.80), (-125.0, 8.75, -3.6), (-124.5, 10.4, -3.5), (-135.0, 12.3, -2.62), (-140.0, 13.0, -3.0), (-119.5, 9.3, -4.1)]
CHANT_S = [(0.0, -1.95), (2.5, -1.95), (6.0, -1.75), (12.5, -1.5), (17.0, -1.15), (24.0, -1.10), (60.0, -1.10), (72.0, -1.10), (80.0, -1.30), (92.0, -1.35), (99.0, -1.42), (105.0, -1.45), (107.5, -1.60), (110.5, -1.90), (TOUR, -1.95)]      # retrait de la base du chant de garniture (e a d = -.72) le long du contour [M]


class Relief:
    """Tables : 2D sur la peau au pas de .125 in, puis 3D dans H au pas de .25 in, lues par interpolation lineaire. Une lecture coute huit prises, quel que soit le champ."""
    CH = ("u", "a", "d", "e", "w", "eb", "D")

    def __init__(self):
        self.u = np.arange(-20.0, 28.01, .125); self.a = np.arange(-150.0, -111.4, .125); U_, A_ = np.meshgrid(self.u, self.a, indexing="ij"); G = np.stack([U_.ravel(), A_.ravel()], 1); f = U_.shape; self.f = f; self.cle = np.r_[np.array(FACE_H).ravel(), np.array(FACE_D).ravel(), np.array(CHANT_S).ravel(), K.point(C0).ravel(), V0.ravel(), 3]
        self.o = np.array([14.0, -15.0, -149.0]); self.n = np.array([55, 187, 147]); h = self.h = .25; cache = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(F.__file__))), "travail", "porte_pilote", "relief.npz")
        try:                                                                         # table gardee d'un essai a l'autre dans le dossier de travail (refaite si une cote a change)
            z = np.load(cache)
            if len(z["cle"]) == len(self.cle) and np.abs(z["cle"] - self.cle).max() < 1e-9: self.t2, self.t2b, self.t3 = z["t2"], z["t2b"], z["t3"]; return
        except Exception: pass
        Xp = K.point(G).reshape(*f, 3); Eu, Ea = np.gradient(Xp, .125, axis=0), np.gradient(Xp, .125, axis=1); N = np.cross(Eu, Ea); N /= np.linalg.norm(N, axis=2, keepdims=True); N *= np.sign((N * (Xp - [0, 8, 0]) * [1, 1, 0]).sum(2, keepdims=True)); self.t2 = np.concatenate([Xp, N, Eu, Ea], 2).astype(np.float32)
        i = np.concatenate([((g[:, None] - CF) ** 2).sum(2).argmin(1) for g in np.array_split(G, 60)]); ve = epure(V0); e = T.distance(G, CE) * np.where(T.dedans(G, CE), -1, 1); w = T.distance(G, ve) * np.where(T.dedans(G, ve), -1, 1); eb = np.interp(LS[i], *np.array(CHANT_S).T)
        q = self.inverse(np.array(FACE_H)); D = tps(np.r_[q[:, :2], ay([(p[0], p[1]) for p in FACE_D])], np.r_[q[:, 2], [p[2] for p in FACE_D]], G); self.t2b = np.stack([e, w, eb, D], 1).reshape(*f, 4).astype(np.float32); g = [self.o[k] + np.arange(self.n[k]) * h for k in range(3)]; P = np.stack(np.meshgrid(*g, indexing="ij"), -1).reshape(-1, 3); 
        with ThreadPoolExecutor(6) as ex: r = np.concatenate(list(ex.map(self.inverse, np.array_split(P, 36))))
        self.t3 = np.concatenate([r, self.lit2(self.t2b, r[:, :2])], 1).reshape(*self.n, 7).astype(np.float32)
        try: np.savez(cache + ".%d.npz" % os.getpid(), cle=self.cle, t2=self.t2, t2b=self.t2b, t3=self.t3); os.replace(cache + ".%d.npz" % os.getpid(), cache)
        except OSError: pass

    def lit2(self, t, q):
        x = np.clip((q[:, 0] - self.u[0]) / .125, 0, self.f[0] - 1.001); y = np.clip((q[:, 1] - self.a[0]) / .125, 0, self.f[1] - 1.001); i, j = x.astype(int), y.astype(int); x, y = (x - i)[:, None].astype(np.float32), (y - j)[:, None].astype(np.float32)
        return (t[i, j] * (1 - x) + t[i + 1, j] * x) * (1 - y) + (t[i, j + 1] * (1 - x) + t[i + 1, j + 1] * x) * y

    def inverse(self, P, tours=6):
        """projection exacte sur la peau : (x, y, a) -> (u, a, d)."""
        P = np.asarray(P, float); q = K.de_points(P)
        for _ in range(tours):
            t = self.lit2(self.t2, q).astype(float); r = P - t[:, :3]; d = (r * t[:, 3:6]).sum(1); r -= d[:, None] * t[:, 3:6]; q = q + .92 * np.stack([(r * t[:, 6:9]).sum(1), (r * t[:, 9:12]).sum(1)], 1)
        t = self.lit2(self.t2, q); return np.c_[q, ((P - t[:, :3]) * t[:, 3:6]).sum(1)]

    def __call__(self, P):
        q = (P - self.o) / self.h; q = np.clip(q, 0, self.n - 1.001); i = q.astype(int); f = (q - i).astype(np.float32); a, b, c = i.T; x, y, z = f[:, :1], f[:, 1:2], f[:, 2:]; t = self.t3
        r = ((t[a, b, c] * (1 - x) + t[a + 1, b, c] * x) * (1 - y) + (t[a, b + 1, c] * (1 - x) + t[a + 1, b + 1, c] * x) * y) * (1 - z) + ((t[a, b, c + 1] * (1 - x) + t[a + 1, b, c + 1] * x) * (1 - y) + (t[a, b + 1, c + 1] * (1 - x) + t[a + 1, b + 1, c + 1] * x) * y) * z
        return r.astype(float).T


_REL = [None]


def REL(P):
    if _REL[0] is None: _REL[0] = Relief()
    return _REL[0](P)
