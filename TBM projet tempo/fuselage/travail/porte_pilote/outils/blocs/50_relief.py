# ================================================================== relief de la porte : (x, y, a) -> u, a, d, e, w, bases et pentes du chant, profondeur de la face vue
def tps(Q, z, P, lisse=.004):
    """surface lisse (plaque mince) par des points : Q (n, 2), z (n,), evaluee en P (m, 2)."""
    Q = np.asarray(Q, float); z = np.asarray(z, float); n = len(Q); U = lambda r2: np.where(r2 > 1e-12, .5 * r2 * np.log(np.maximum(r2, 1e-12)), 0.0); c, s = Q.mean(0), Q.std()
    q = (Q - c) / s; A = np.zeros((n + 3, n + 3)); A[:n, :n] = U(((q[:, None] - q) ** 2).sum(2)) + lisse * np.eye(n); A[:n, n] = 1; A[:n, n + 1:] = q; A[n:, :n] = A[:n, n:].T; k = np.linalg.solve(A, np.r_[z, 0, 0, 0]); out = np.empty(len(P))
    for i in range(0, len(P), 40000):
        p = (P[i:i + 40000] - c) / s; out[i:i + 40000] = U(((p[:, None] - q) ** 2).sum(2)) @ k[:n] + k[n] + p @ k[n + 1:]
    return out


# Face vue de la garniture. Le chant suit a peu pres la direction ou part la porte quand elle s'ouvre : horizontal en haut et en bas, penche vers l'avant en haut de l'arriere [M] cretes calees a la fois sur t980_pilote_z, hahf_pilote et n960dh_pilote (haut, pan oblique, coin avant), et sur n330kt_ml_pil (avant et bas)
FACE_S = [(39.5, -1.95, -3.35), (37.0, -1.87, -3.45), (34.4, -1.60, -3.72), (32.0, -1.35, -4.1), (30.0, -1.20, -4.5), (27.0, -.90, -4.95), (20.0, -.45, -5.1), (16.0, -.30, -5.2), (11.5, 0.0, -5.3), (42.8, -2.0, -3.3), (46.0, -2.05, -3.4), (50.0, -2.05, -3.4), (56.6, -2.0, -3.42), (59.0, -1.6, -3.34),
          (60.3, -1.1, -3.10), (61.2, -.1, -3.06), (62.2, 1.1, -3.28), (63.2, 1.35, -3.41), (64.5, 1.45, -3.43), (66.0, 1.5, -3.40), (67.6, 1.5, -3.42), (69.0, 1.40, -3.50), (70.2, 1.0, -3.56), (71.2, .65, -3.56), (72.6, .30, -3.46), (75.0, -.10, -3.44), (77.5, -.20, -3.43), (80.0, -.26, -3.36), (85.0, -.40, -3.27), (90.0, -.56, -3.24), (93.0, -.68, -3.02), (94.5, -.90, -2.97), (96.5, -1.20, -3.02), (98.8, -1.36, -3.20), (100.0, -1.28, -3.45), (101.4, -1.24, -3.72), (102.4, -1.18, -4.00), (103.2, -1.14, -4.25), (104.4, -1.10, -4.50),
          (106.2, -1.54, -5.01), (107.0, -1.52, -5.05), (108.0, -1.40, -4.99), (109.8, -1.35, -5.04), (110.8, -1.28, -5.05), (111.4, -1.32, -5.01)]      # crete : (s, e, d)
FACE_H = [(23.24, 10.5, -135.26), (20.95, -2.47, -135.9), (20.6, -4.5, -133.0), (20.45, -7.0, -130.0), (20.24, -10.27, -125.74), (20.5, -4.0, -127.0), (20.5, 0.0, -126.5), (20.9, 2.5, -131.0), (20.75, 1.0, -119.0), (20.6, -8.0, -119.0)]
FACE_D = [(-131.0, 9.9, -2.86), (-127.0, 9.1, -3.2), (-121.9, 8.45, -3.55), (-118.3, 8.0, -3.85), (-131.0, 11.8, -2.89), (-134.0, 12.2, -2.87), (-129.0, 11.45, -3.03), (-127.0, 11.08, -3.13), (-125.0, 10.71, -3.17), (-123.0, 10.34, -3.18), (-121.0, 9.98, -3.20), (-140.0, 11.0, -2.98), (-137.5, 13.2, -2.92), (-138.0, 26.4, -3.30), (-129.0, 21.9, -3.33), (-121.2, 16.33, -3.10), (-119.4, 14.6, -3.12)]                      # (a, y, d)
PLI_AR = [(-147.0, 0.0), (-144.2, -.02), (-143.35, -.06), (-143.0, -.035), (-142.5, .11), (-142.0, .18), (-141.3, .16), (-140.2, .10), (-138.9, .045), (-137.4, 0.0), (-110.0, 0.0)]                    # le montant arriere avance de .3 in sur la face : pli vertical a a -143,2, sous la glace [M] t980_pilote_z : pli et decrochement de la limite claire
BASE_C = [(0.0, -1.06), (36.0, -1.03), (41.0, -.80), (72.0, -.80), (76.0, -.80), (82.0, -.77), (88.2, -.77), (89.5, -.80), (91.4, -.83), (92.5, -.44), (93.7, -.42), (94.3, -.62), (95.0, -.94), (96.0, -1.13), (97.2, -1.23), (99.2, -1.28), (100.2, -1.38), (102.2, -1.53), (102.8, -1.51), (103.8, -1.24), (105.0, -.95), (106.2, -.88), (109.0, -.88), (TOUR, -1.06)]                    # retrait du chant de la partie claire, a .77 in sous la peau (1.82 derriere les charnieres)
BASE_F = [(0.0, -1.33), (.6, -1.32), (1.6, -1.18), (2.8, -.92), (3.7, -.74), (4.5, -.64), (7.0, -.60), (9.5, -.70), (11.3, -.83), (13.0, -.84), (16.0, -.80), (50.0, -.80), (100.0, -1.6), (106.0, -1.85), (112.0, -1.84), (114.0, -1.56), (116.0, -1.40), (117.5, -1.28), (119.0, -1.27), (TOUR, -1.33)]                          # partie foncee
PENTE_C = [(0.0, .25), (40.0, .43), (41.0, .45), (55.5, .45), (57.4, .37), (59.2, .26), (60.2, .0), (60.8, -.22), (61.4, -.54), (61.9, -.86), (62.5, -1.04), (63.2, -1.11), (64.2, -1.10), (66.0, -1.15), (68.2, -1.21), (69.4, -1.20), (70.0, -1.15), (70.7, -1.03), (71.7, -.80), (72.4, -.69), (73.0, -.59), (74.9, -.36), (76.0, -.28), (78.0, -.22), (80.0, -.19), (85.0, -.13), (91.0, -.06), (92.5, .02), (93.7, .05), (94.5, .06), (96.0, .06), (98.8, .08), (100.0, .0), (102.4, -.09), (103.8, -.055), (105.0, .03), (106.5, .08), (109.0, .08), (TOUR, .25)]      # retrait en plus par pouce de profondeur
PENTE_F = [(0.0, -.11), (1.5, -.08), (3.5, -.10), (5.0, -.16), (6.0, -.18), (8.5, -.11), (10.3, -.09), (12.0, -.10), (16.0, -.10), (20.0, -.08), (23.0, -.04), (27.0, .02), (30.0, .11), (32.0, .16), (34.4, .27), (37.0, .39), (40.0, .45), (45.0, .45), (50.0, .43), (100.0, -.05), (106.0, -.12), (108.0, -.15), (111.4, -.16), (113.5, -.12), (117.0, -.11), (TOUR, -.11)]
# paroi de l'embrasure de la glace : un pan le long de chaque cote de la glace, raccordes par cinq conges ; elle habille l'encadrement interieur de la glace et le recouvre partout.
# Un pan : retrait de la levre (vers la glace), puis (abscisse sur le contour de la glace, ecart w a 2,60 in sous la peau, ecart w a 3,30 in). En bas, l'appui est presque plat, puis un chanfrein ou se plie le placard des limites
# [M] arete de la paroi et de la face relevee sur t980_pilote_z et hahf_pilote, qui s'accordent a .2 in pres ; appui et chanfrein croises entre t980_pilote_z, n330kt_ml_pil et hls_vyb
CV0 = T.serre(V0, .15, .15); LV0 = T.longueur(CV0); TV0 = float(LV0[-1])
PANS = [(-.305, [(2.8, .04, .37), (6.0, .04, .38), (10.5, .03, .37), (18.2, .00, .35), (21.0, .00, .35)]), (-1.53, [(26.6, .0, .87), (32.0, .0, .87)]), (-.375, [(38.0, .44, 1.50), (40.4, .44, 1.60)]),
        (-.415, [(46.0, .46, 2.12), (47.0, .46, 2.05), (48.0, .465, 1.93), (49.0, .475, 1.79), (50.4, .485, 1.58), (51.8, .49, 1.38), (53.2, .485, 1.20), (54.6, .46, 1.02), (56.0, .412, .84), (57.4, .364, .74), (58.8, .32, .65), (60.2, .282, .58), (61.6, .253, .53), (62.8, .22, .48)]), (-1.10, [(66.6, -.12, .41), (67.2, -.12, .41)])]
RAYONS = [(1.475, 1.74, 2.15), (1.975, .60, .60), (3.40, 3.2, 2.8), (4.575, 5.3, 1.3), (1.575, 1.8, 2.1)]          # conges aux sommets : a la levre, a 2,60 in, a 3,30 in
LEVRE = [(0.0, -.97), (1.0, -.93), (2.0, -.84), (3.0, -.75), (21.0, -.75), (22.0, -.86), (22.8, -1.15), (23.5, -1.22), (36.0, -1.22), (37.2, -1.20), (38.0, -1.13), (39.0, -.90), (40.0, -.77), (41.0, -.75), (62.6, -.75), (63.3, -.88), (64.0, -1.15), (64.7, -1.24), (65.5, -1.25), (66.8, -1.20), (67.6, -1.06), (TV0, -.97)]          # profondeur du bord libre de la garniture, devant la levre de l'encadrement
FAC = .16                                                                            # petite facette droite au bord libre
S5 = K.flanc(np.array(F._PAN["vitre_pilote"][2], float))[[4, 3, 2, 1, 0]]; T5 = np.array([_n(S5[(i + 1) % 5] - S5[i]) for i in range(5)]); N5 = np.stack([T5[:, 1], -T5[:, 0]], 1); N5 *= np.sign(((S5 - S5.mean(0)) * N5).sum(1))[:, None]          # sommets de la glace dans le sens du contour, directions et normales sortantes des cotes
SA5 = np.arctan2(N5[:, 1], N5[:, 0]); DA5 = np.array([(SA5[j] - SA5[j - 1] + PI_) % (2 * PI_) - PI_ for j in range(5)]); MI5 = [np.linalg.inv(np.array([N5[j - 1], N5[j]])) for j in range(5)]


def _cv0(s): return np.stack([np.interp(s, LV0, np.r_[CV0[:, k], CV0[:1, k]]) for k in (0, 1)], -1)


TP = [np.array(sorted([(float((_cv0(s) - S5[i]) @ T5[i]), m, c) for s, m, c in L])) for i, (_, L) in enumerate(PANS)]; LP = np.array([p[0] for p in PANS]); RP = np.array(RAYONS)


def paroi_v(s):
    """paroi de l'embrasure a l'abscisse s du contour de la glace : ecart w a 2,6 in sous la peau, evasement par pouce de profondeur vers la peau, puis vers la cabine"""
    t = np.array([(s_, l, m, c) for l, L in PANS for s_, m, c in L]); l, m, c = (np.interp(s, t[:, 0], t[:, k], period=TV0) for k in (1, 2, 3)); return m, (m - l) / (pch(s, LEVRE) - FAC + 2.6), (c - m) / .70


def tranche5(q, E, EC, R):
    """distance dans le plan (u, a) a un polygone a coins ronds dont chaque cote est decale de E (n, 5), EC (2, n, 5) aux deux bouts, rayons R (n, 5) ; positive du cote de la glace ; et poids des cotes (n, 5)"""
    n = len(q); X_ = np.stack([(q - S5[i]) @ N5[i] for i in range(5)], 1); h = E - X_; i = h.argmin(1); k = np.arange(n); p = h[k, i]; W_ = np.zeros((n, 5)); W_[k, i] = 1
    for j in range(5):
        a, b = EC[1][:, j - 1] - R[:, j], EC[0][:, j] - R[:, j]; u = q - S5[j] - np.stack([a, b], 1) @ MI5[j].T; z = np.nonzero((u @ T5[j - 1] > 0) & (u @ T5[j] < 0))[0]
        if len(z): g = np.clip(((np.arctan2(u[z, 1], u[z, 0]) - SA5[j - 1] + PI_) % (2 * PI_) - PI_) / DA5[j], 0, 1); p[z] = R[z, j] - np.linalg.norm(u[z], axis=1); W_[z] = 0; W_[z, j - 1] = 1 - g; W_[z, j] = g
    return p, W_


def cotes5(d, dl, k):
    """decalages et rayons a la profondeur d : k = 0 facette du bord libre, 1 pan vers la peau, 2 pan vers la cabine ; rend f(t (n, 5)) -> (E, pentes), les bouts, les rayons"""
    h = -2.6 - d; d0 = dl - FAC; g = np.clip((d0 - d) / (d0 + 2.6), 0, 1.6)[:, None]

    def e(i, t):
        m, c = np.interp(t, TP[i][:, 0], TP[i][:, 1]), np.interp(t, TP[i][:, 0], TP[i][:, 2])
        return (np.full(len(d), LP[i]), 0 * d) if k == 0 else (m + (m - LP[i]) / (d0 + 2.6) * h, (m - LP[i]) / (d0 + 2.6)) if k == 1 else (m + (c - m) / .70 * h, (c - m) / .70)
    R = np.broadcast_to(RP[:, 0], (len(d), 5)) if k == 0 else RP[:, 0] + (RP[:, 1] - RP[:, 0]) * g if k == 1 else np.maximum(RP[:, 1] + (RP[:, 2] - RP[:, 1]) * np.clip(h / .70, -.6, 1.5)[:, None], .25); return e, R


R_CRETE = .20                                                                        # arrondi entre les deux pans


def paroi5(q, d, dl):
    """distance signee a la paroi, positive du cote de la glace : points (u, a) et profondeurs d"""
    n = len(d); t = np.stack([(q - S5[i]) @ T5[i] for i in range(5)], 1); P_, S_ = [], []
    for k in range(3):
        e, R = cotes5(d, dl, k); A = [e(i, t[:, i]) for i in range(5)]; E, G = np.stack([a[0] for a in A], 1), np.stack([a[1] for a in A], 1); EC = [np.stack([e(i, np.full(n, v))[0] for i, v in enumerate(w)], 1) for w in (np.full(5, -99.0), np.full(5, 99.0))]; p, W_ = tranche5(q, E, EC, R); s = (W_ * G).sum(1); P_.append(p / np.sqrt(1 + s * s)); S_.append(s)
    a, b = P_[1] + R_CRETE, P_[2] + R_CRETE; co = (1 + S_[1] * S_[2]) / np.sqrt((1 + S_[1] ** 2) * (1 + S_[2] ** 2)); si = np.maximum(1 - co * co, 1e-6); ar = np.where((a > b * co) & (b > a * co) & (si > 1e-3), np.sqrt(np.maximum(a * a + b * b - 2 * a * b * co, 0) / si) - R_CRETE, np.maximum(P_[1], P_[2]))
    ba = np.where(d > -2.6, P_[1], P_[2]); return np.maximum(P_[0], np.where(ba >= np.maximum(P_[1], P_[2]) - 1e-9, ar, ba))          # arete saillante arrondie ; pli rentrant laisse vif


def flou(g, k):
    """lissage d'une carte (n, m) : moyenne glissante passee trois fois sur 2 k + 1 points"""
    for _ in range(3):
        for ax in (0, 1): c = np.cumsum(np.pad(g, [(k + 1, k) if i == ax else (0, 0) for i in (0, 1)], mode="edge"), axis=ax); n = g.shape[ax]; g = (np.take(c, np.arange(n) + 2 * k + 1, ax) - np.take(c, np.arange(n), ax)) / (2 * k + 1)
    return g


class Relief:
    """Tables : 2D sur la peau au pas de .125 in, puis 3D dans H au pas de .25 in, lues par interpolation lineaire. Une lecture coute huit prises, quel que soit le champ."""
    CH = ("u", "a", "d", "e", "w", "ec", "ef", "pc", "pf", "pw", "D", "db", "dl", "li"); NC = 14

    def __init__(self):
        self.u = np.arange(-20.0, 28.01, .125); self.a = np.arange(-150.0, -111.4, .125); U_, A_ = np.meshgrid(self.u, self.a, indexing="ij"); G = np.stack([U_.ravel(), A_.ravel()], 1); f = U_.shape; self.f = f
        self.cle = np.concatenate([np.array(t, float).ravel() for t in (FACE_S, FACE_H, FACE_D, BASE_C, BASE_F, PENTE_C, PENTE_F, LEVRE, PLI_AR, TRANS, D_BRIDE, [v for p in PANS for v in p[1]])] + [K.point(C0).ravel(), V0.ravel(), [PROF, 21]])
        self.o = np.array([14.0, -15.0, -149.0]); self.n = np.array([55, 187, 147]); h = self.h = .25; cache = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(F.__file__))), "travail", "porte_pilote", "relief.npz")
        garde = os.environ.get("PP_CACHE") == "1"                                     # pour les essais seulement : table gardee dans le dossier de travail (70 Mo), refaite si une cote a change
        if garde and os.path.exists(cache):
            try:
                with np.load(cache) as z:
                    if len(z["cle"]) == len(self.cle) and np.abs(z["cle"] - self.cle).max() < 1e-9: self.t2, self.t2b, self.t3 = z["t2"], z["t2b"], z["t3"]; return
            except Exception: pass
        Xp = K.point(G).reshape(*f, 3); Eu, Ea = np.gradient(Xp, .125, axis=0), np.gradient(Xp, .125, axis=1); N = np.cross(Eu, Ea); N /= np.linalg.norm(N, axis=2, keepdims=True); N *= np.sign((N * (Xp - [0, 8, 0]) * [1, 1, 0]).sum(2, keepdims=True)); self.t2 = np.concatenate([Xp, N, Eu, Ea], 2).astype(np.float32)
        i = np.concatenate([((g[:, None] - CF) ** 2).sum(2).argmin(1) for g in np.array_split(G, 60)]); ve = epure(V0); e = T.distance(G, CE) * np.where(T.dedans(G, CE), -1, 1); w = T.distance(G, ve) * np.where(T.dedans(G, ve), -1, 1); s = LS[i]
        L = [e, w] + [flou(np.interp(s, *np.array(t).T).reshape(f), 4).ravel() for t in (BASE_C, BASE_F, PENTE_C, PENTE_F)]; r = flou((d_bride(s) + .75 + 1.05 * ch(s)).reshape(f), 4).ravel(); L[2:4] = [np.minimum(L[k] + L[k + 2] * r, -.42) for k in (2, 3)]; j = np.concatenate([((g[:, None] - CV0) ** 2).sum(2).argmin(1) for g in np.array_split(G, 40)]); dl, pw = (flou(v.reshape(f), 2).ravel() for v in (pch(LV0[j], LEVRE), paroi_v(LV0[j])[2])); L += [pw]
        q = self.inverse(np.array(FACE_H)); fs = np.array(FACE_S); qs = np.concatenate([au([v[0]], v[1])[0] for v in FACE_S]); D = tps(np.r_[qs, q[:, :2], ay([(p[0], p[1]) for p in FACE_D])], np.r_[fs[:, 2], q[:, 2], [p[2] for p in FACE_D]], G)
        D += pch(G[:, 1], PLI_AR) * lisse_(Xp[..., 1].ravel(), 7.2, 9.4) * (1 - lisse_(Xp[..., 1].ravel(), 15.5, 18.0))
        db = d_bride(s); k = lisse_(-e, 1.5, 3.5); db = db * (1 - k) + flou(db.reshape(f), 11).ravel() * k          # dos : loin du contour, une pente douce entre le chant avant, profond, et les autres
        self.t2b = np.stack(L + [D, db - .02, dl, np.interp(s, [60.3, 62.3, 71.0, 74.5], [0.0, 1.0, 1.0, 0.0])], 1).reshape(*f, self.NC - 3).astype(np.float32); g = [self.o[k] + np.arange(self.n[k]) * h for k in range(3)]; P = np.stack(np.meshgrid(*g, indexing="ij"), -1).reshape(-1, 3)
        with ThreadPoolExecutor(6) as ex: r = np.concatenate(list(ex.map(self.inverse, np.array_split(P, 36))))
        self.t3 = np.concatenate([r, self.lit2(self.t2b, r[:, :2])], 1).reshape(*self.n, self.NC).astype(np.float32)
        if garde:
            tmp = cache + ".%d.npz" % os.getpid()
            try: np.savez(tmp, cle=self.cle, t2=self.t2, t2b=self.t2b, t3=self.t3); os.replace(tmp, cache)
            except OSError:
                if os.path.exists(tmp): os.remove(tmp)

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
    return _REL[0](np.asarray(P, float))


def abs_ex(P):
    """abscisse exacte d'un point H : pied de la normale a la peau, puis point du contour le plus proche"""
    r = REL(np.asarray(P, float)[None])[:, 0]; return float(LS[((r[:2] - CF) ** 2).sum(1).argmin()])
