import cal_b2 as C, rast as R, ch, numpy as np, cotes_aile as G, mouvement as K
J, B = G.de_ferme("porte_jambe"), G.de_ferme("porte_basse")
def ferme(c, uv, M, x0, dy=0.0, ep=0.0):
    q = np.array(x0, float); f = lambda q: R.proj(c, G.applique(M, G.peau(q[0], q[1], "b", ep)).reshape(-1, 3) + np.array([0, dy, 0]))[0][0]
    for _ in range(40):
        r = f(q) - uv; Jc = np.stack([(f(q + d) - f(q - d)) / .1 for d in (np.array([.05, 0]), np.array([0, .05]))], 1); q = q - np.linalg.lstsq(Jc, r, rcond=None)[0] * .8
    return q
P = lambda u, v: (960 + u / 4, 480 + v / 4)
BASSE = [("levre g", P(150, 178), (50, -153)), ("levre d", P(265, 205), (50, -152)), ("col haut", P(276, 240), (50, -152)), ("creux", P(288, 325), (49, -152)), ("arc 1", P(350, 405), (48, -150)), ("arc 2", P(440, 580), (47, -149)), ("arc 3", P(490, 700), (45, -148)), ("arc 4", P(530, 850), (44, -147)), ("arc 5", P(552, 1000), (42, -147)), ("arc 6", P(555, 1150), (41, -147)),
         ("arc 7", P(548, 1300), (39, -147)), ("arc 8", P(530, 1420), (38, -147)), ("arc 9", P(510, 1500), (37, -147)), ("coin bas av", P(475, 1590), (36.5, -148)), ("bas 1", P(400, 1560), (36, -149)), ("bas 2", P(300, 1520), (36, -151)), ("bas 3", P(200, 1478), (36, -154)), ("bas 4", P(150, 1458), (36, -155))]
JAMBE = [("coin bas av", (1143.8, 803.2), (50.4, -152)), ("av 1", (1135, 732.5), (53, -152)), ("av 2", (1127.5, 680), (55, -152)), ("av 3", (1120, 620), (58, -153)), ("av 4", (1110, 547.5), (61, -153)), ("av 5", (1101.3, 487.5), (64, -153)), ("inflexion", (1091.7, 401.7), (67, -153)), ("desc 3", (1135, 310), (71, -150)), ("desc 2", (1150, 277), (72, -149)), ("desc 1", (1170, 235), (74, -147)),
         ("extreme", (1181.5, 185), (76, -146)), ("arr 2", (1175, 155), (77.5, -146)), ("arr 1", (1160, 125), (78.5, -147)), ("haut av", (1140, 110.5), (79, -148)), ("haut", (1120, 109), (79, -150))]
def dist(q, C): C = np.asarray(C, float); D = np.roll(C, -1, 0) - C; t = np.clip(((q - C) * D).sum(1) / np.maximum((D * D).sum(1), 1e-9), 0, 1); return np.linalg.norm(q - C - t[:, None] * D, axis=1).min()
if __name__ == "__main__":
    for f in (2700, 3500, 4200):
        s = C.fit(f); c = C.cam(s.x, f); dy = 6.5 * s.x[6]; print("=== f %d, amortisseur enfonce de %.2f in" % (f, dy)); print("porte basse (x, a) ferme"); 
        for n, uv, x0 in BASSE: q = ferme(c, np.array(uv), B, x0, dy); X = G.applique(B, G.peau(q[0], q[1], "b", 0)).reshape(-1); print("   %-12s" % n, q.round(2), "repos y %.2f a %.2f" % (X[1], X[2]), "ecart G %.2f" % dist(q, G.PORTE_BASSE), "r poche %.2f" % np.hypot(q[0] - 40.7, q[1] + 156.2))
        print("porte de jambe")
        for n, uv, x0 in JAMBE: q = ferme(c, np.array(uv), J, x0); print("   %-12s" % n, q.round(2), "ecart G %.2f" % dist(q, G.PORTE_JAMBE))
