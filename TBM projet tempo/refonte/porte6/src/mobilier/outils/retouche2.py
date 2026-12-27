# bretelle entiere, d'apres la photo 11 (Daher) : epaule, boucle de reglage chromee, languette, sangle qui descend jusqu'au pli, passant noir
import os, re
M = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); p = os.path.join(M, "pieces_fus_sieges.py"); s = open(p, encoding="utf-8", newline="").read(); nl = "\r\n" if "\r\n" in s else "\n"; s = s.replace("\r\n", "\n")
a = s.index("def bretelle(d, rang):"); b = s.index("def rouleau():")
s = s[:a] + '''def bretelle(d, rang):
    """Bretelle rangee comme sur la photo 11 du vrai 960 : elle sort du renvoi chrome au sommet de l'epaule, cote paroi, passe la crete, tient une boucle de reglage chromee d'ou pend la languette, puis descend souplement sur le bourrelet, doublee jusqu'a son passant noir, et rentre dans le pli de l'assise a cote de la sangle de hanche. Rend (sangle, metal)."""
    e = d.E; h = lambda v: e.ou(1, v); f = lambda v: e.ou(0, v, h(480)); V = lambda P: RS.dossier_vers_siege(P, rang); XL = np.linspace(-24, 24, 9); hs = np.array([0, 60, 150, 260, 345, 372, 520.0]); x_ = lambda v: np.interp(v, hs, [164, 163.5, 160, 154.5, 151.5, 151, 151])
    def peau_(t, x):                                      # points du cuir (ce que la maille suit), aux abscisses t et aux distances x de l'axe du siege
        t = np.asarray(t, float); q = np.linspace(1, 2, 121); P = d.dessus(t[:, None], q[None], 1); k = np.array([np.interp(a, r[:, 0], q) for a, r in zip(x, P)]) if x.ndim == 2 else None; return V(d.dessus(np.repeat(t, x.shape[1]), k.ravel(), 1)).reshape(x.shape + (3,))
    def pose_(ts, haut, tend=.5, large=1.0, vague=None):
        """Dessus d'une sangle posee sur le cuir : droite ou presque en travers, tendue en long au-dessus des creux. Rend G (m, 5, 3), N."""
        ts = np.asarray(ts, float); x0 = x_(np.array([e.P(t)[1] if t < h(480) else 520.0 for t in ts])); S = peau_(ts, x0[:, None] + XL[None] * large); E = u(S[:, -1] - S[:, 0]); mid = S[:, 4]; D = u(np.gradient(mid, axis=0)); N = u(np.cross(E, D)); C = V(np.array([[0, 300.0, 0], [0, 300.0, 100]])); N = N * np.sign(N[0] @ (C[1] - C[0])); y = ((S - mid[:, None]) * N[:, None]).sum(-1)
        cb = np.array([np.polyfit(XL, r, 2)[0] for r in y]); cb = .7 * np.clip(cb, -.012, .012); pt = np.array([np.polyfit(XL, r, 1)[0] for r in y]); z = (y - pt[:, None] * XL - cb[:, None] * XL ** 2).max(1)      # la plus basse place ou rien ne perce
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]; Q = mid + N * z[:, None]; H = np.zeros(len(ts))                                                                                                       # corde tendue par-dessus les creux
        for i in range(1, len(ts) - 1):
            for a in range(max(0, i - 7), i):
                for b in range(i + 1, min(len(ts), i + 8)): w = (l[i] - l[a]) / (l[b] - l[a]); H[i] = max(H[i], (Q[a] * (1 - w) + Q[b] * w - Q[i]) @ N[i])
        H = np.minimum(H, 9.0) * tend
        for _ in range(2): H[1:-1] = np.maximum(.25 * H[:-2] + .5 * H[1:-1] + .25 * H[2:], 0)
        z = z + H + np.asarray(haut, float) + (0 if vague is None else vague); X5 = W5 * large; return mid[:, None] + E[:, None] * X5[None, :, None] + N[:, None] * (z[:, None] + pt[:, None] * X5 + cb[:, None] * X5 ** 2 + .25 * (1 - (X5 / 24) ** 2))[..., None], N
    ep = EP_SANGLE; tb = h(372.0); o = tb - 12
    # 1. de l'epaule a la barre haute de la boucle, et retour cousu par-dessus
    ts = np.array([tb - 1.5, tb + 2, tb + 6, tb + 12, tb + 20, h(400), h(416), h(432), h(448), h(463), h(476), h(488), f(-45), f(-56), f(-68), f(-77), f(-84), f(-88)]); G, N = pose_(ts, ep + np.array([4.0, 4.2, 3.4, 1.6, .5] + [.3] * 11 + [1.4, -2.0]), .3); s = sangle(G, N)
    t2 = np.array([tb - 1.0, tb + 3, tb + 9, tb + 18, tb + 32, tb + 46]); G, N = pose_(t2, 2 * ep + np.array([5.4, 4.6, 3.0, 1.4, .7, .6]), .3, .97); s += sangle(G, N, u0=.37, bouts=(False, True))
    # 2. le brin qui descend : tendu sur le bourrelet, un peu de mou au-dessus du pli
    ts = np.r_[o - 11, o - 15, o - 21, np.linspace(o - 32, h(40), 19), h(27), h(14), h(2)]; v = (o - ts) / (o - h(40)); mou = 1.5 * np.sin(math.pi * np.clip(v, 0, 1)) ** 2 + 1.6 * RS.cloche(v, .72, .2) + 1.0 * RS.cloche(v, .38, .16); hh = np.full(len(ts), ep + .3); hh[:3] += [3.6, 3.0, 1.2]; hh[-2:] -= [1.0, 2.5]; G, N = pose_(ts, hh, .5, vague=mou); s += sangle(G, N, u0=.11)
    n2 = 9; G2 = G[:n2] + N[:n2, None] * (ep + .25); G2[:, :] = G2[:, 2:3] + (G2 - G2[:, 2:3]) * .965; s += sangle(G2, N[:n2], u0=.53, bouts=(False, True))      # sangle doublee, de la boucle au passant
    def ici(G, N, i, dz): ex = u(G[i, 4] - G[i, 0]); y = u(np.cross(N[i], ex)); return rep(G[i, 2] + N[i] * dz, np.cross(ex, y), ex)
    # 3. boucle de reglage : cadre chrome a deux fentes et barre, sur le nu du cuir
    x0 = float(x_(np.array(372.0))); P = np.array([peau_(np.array([o + k, o + k + .01]), np.full((2, 9), x0) + XL)[0] for k in (-6, 6)]); y = u(P[1].mean(0) - P[0].mean(0)); ex = u(P[0][-1] - P[0][0]); z = u(np.cross(ex, y)); C = V(np.array([[0, 300.0, 0], [0, 300.0, 100]])); z = z * np.sign(z @ (C[1] - C[0])); ex = np.cross(y, z); c0 = P.reshape(-1, 3).mean(0); c0 = c0 + z * (((P.reshape(-1, 3) - c0) @ z).max() + .6); M = rep(c0, z, ex)
    m = blo(rec(63, 36, 7, pas=30), 0, 4.2, 1.2, "chrome", .6, [rec(50.5, 7.5, 2.6, 0, 9.5), rec(50.5, 7.5, 2.6, 0, -9.5)]).T(M) + blo(rec(52, 6.5, 2.6, pas=30), 4.0, 6.2, 1.0, "chrome").T(M)
    # 4. languette d'inox posee sur la sangle, sous la boucle : semelle a fente, col, plaque percee
    k = 3; Ml = ici(G2, N, k, .5); C_ = X.adouci([(-29, 15), (29, 15), (29, -1), (15.5, -8), (15.5, -36), (-15.5, -36), (-15.5, -8), (-29, -1)], [4, 4, 5, 5, 4, 4, 5, 5], 30); m += blo(C_, 0, 2.4, .7, "inox_poli", .3, [rec(48, 5.5, 2.4, 0, 8.0), rec(14, 13, 1.8, 0, -24)]).T(Ml) + blo(rec(56, 9, 3, 0, -.5, pas=30), 2.2, 5.4, 1.6, "plastique_noir").T(Ml)
    # 5. passant noir qui serre les deux epaisseurs
    Mp = ici(G2, N, n2 - 2, .0); m += (blo(rec(55, 15, 3.0, pas=30), -.2, 2.0, .8, "plastique_noir") + blo(rec(3.0, 15, .8, 26.0, 0), -5.2, .4, .4, "plastique_noir") + blo(rec(3.0, 15, .8, -26.0, 0), -5.2, .4, .4, "plastique_noir")).T(Mp)
    # 6. renvoi d'epaule
    t = f(-86); P = np.array([V(d.dessus(np.array([t + k]), np.array([1.5]), 0))[0] for k in (-4, 4)]); g = peau_(np.array([t, t + .01]), np.array([[151.0], [151.0]]))[0, 0]; y = u(P[1] - P[0]); ex = np.array([1.0, 0, 0]); M = rep(g, np.cross(ex, y), ex)
    m += blo(rec(66, 25, 7, pas=30), -1.5, 2.6, 1.0, "chrome", 0, [rec(52, 9, 4)]).T(M) + blo(rec(56, 13, 2), -2.2, -.2, .3, "noir_mat").T(M); return s, m


''' + s[b:]
compile(s, p, "exec"); open(p, "w", encoding="utf-8", newline="").write(s.replace("\n", nl))
