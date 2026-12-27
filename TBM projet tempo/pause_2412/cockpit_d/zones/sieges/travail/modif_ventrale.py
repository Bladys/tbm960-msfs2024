p="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src/"
s=open(p+"sangles.py",encoding="utf8").read(); a='ilot=s.nom.split("_")[0] + "_face"'; b='ilot=s.nom.split("_")[0] + "_dos"'; print(s.count(a), s.count(b))
s=s.replace(a,'ilot=getattr(s, "ilot", s.nom.split("_")[0]) + "_face"').replace(b,'ilot=getattr(s, "ilot", s.nom.split("_")[0]) + "_dos"')
i=s.index("def ventrale(sg):"); j=s.index("def positionneur():")
s=s[:i]+'''class Ventrale(Sangle):
    """Sangle ventrale : ruban DROIT dans le developpement du dessus et de l'arriere de l'assise. Elle passe donc l'arete arriere en biais comme une vraie sangle ; ses rangs tournent pour suivre l'arete, puis elle descend dans le creux."""
    XC, FIN = 165.0, -30.0                                  # croisement avec l'arete arriere (mm) ; profondeur du bout dans le creux

    def __init__(s, nom, sg):
        s.nom, s.sg, s.larg, s.ondule, s.bout, s.ilot = nom, sg, LARG, None, 4.4, nom; z0 = C.Z_ARR; o = EP / 2 + .45; arc = o * math.pi / 2; w = LARG / 2; E = np.array([RAYON_SORTIE * sg + BOUCLE[0], 90.0 - z0]); A = np.array([s.XC * sg, 0.0]); d = E - A; k = -d[0] / d[1]                 # pente dX/dv vers l'arriere
        v = np.r_[np.linspace(s.FIN, 0, 90)[:-1], np.linspace(0, E[1], 420)]; X = np.where(v < 0, A[0] + k * 11.0 * (1 - np.exp(np.minimum(v, 0) / 11.0)), A[0] - k * v); P = np.stack([X, v], 1); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = 460; tt = np.linspace(0, t[-1], n); X, v = np.interp(tt, t, X), np.interp(tt, t, v); T = np.stack([np.gradient(X, tt), np.gradient(v, tt)], 1); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([T[:, 1], -T[:, 0]], 1); sig = T[:, 0] / T[:, 1] * lisse(v, 58, 14); q = np.linspace(-1, 1, 25); D = np.stack([X, v], 1)[:, None] + (N + T * sig[:, None])[:, None] * (q * w)[None, :, None]
        XX, vv = D[..., 0], D[..., 1]; h = sol(XX, z0 + np.maximum(vv, .02)); bord = sol(XX, np.full_like(XX, z0 + .02)); haut = h + o; ye = float(sol(E[0], E[1] + z0)) + EP / 2 + 9.0; Y = haut.copy()
        for a in range(len(q)):
            i0 = int(np.argmax(vv[:, a] >= 0)); s_ = np.r_[0, np.cumsum(np.hypot(np.diff(XX[i0:, a]), np.diff(vv[i0:, a])))]; H = haut[i0:, a].copy(); H[-1] = ye; e = np.sort(len(H) - 1 - np.array(_hull(np.stack([-s_, H], 1)[::-1]))); B = np.interp(s_, s_[e], H[e]); b = B * .85 + H * .15; b[-1] = ye; b = np.maximum(b, haut[i0:, a]); g = np.convolve(np.pad(b, 14, mode="edge"), np.ones(29) / 29, "valid"); m = lisse(vv[i0:, a], 3, 16); Y[i0:, a] = np.maximum(b * (1 - m) + g * m, haut[i0:, a])
        Z = z0 + vv; r = vv < 0; th = np.clip(-vv / arc, 0, 1) * math.pi / 2; Y = np.where(r, bord + o * np.cos(th) - np.maximum(-vv - arc, 0), Y); Z = np.where(r, z0 - o * np.sin(th), Z); s.t, s.q, s.G = tt, q, np.stack([XX, Y, Z], -1); s.L = float(tt[-1]); s.vv = vv
        a, b = np.gradient(s.G, tt, axis=0), np.gradient(s.G, q, axis=1); s.Nn = u(np.cross(a, b)); s.Nn *= np.sign(s.Nn[-1, 12, 1]); s.ep = lambda t: EP + s.bout * lisse(np.asarray(t, float), s.L - 24, s.L - 9)

        class Fibre:                                         # ce que demandent panneaux() et la peinture : tangente et longueur
            L = s.L
            T = staticmethod(lambda t: s.repere(t)[1])
            P = staticmethod(lambda t: s.repere(t)[0])
        s.c = Fibre

    def lit(s, X, t, q):
        t, q = np.broadcast_arrays(np.asarray(t, float), np.asarray(q, float)); i = np.clip(t / s.t[-1] * (len(s.t) - 1), 0, len(s.t) - 1.0001); j = np.clip((q + 1) / 2 * (len(s.q) - 1), 0, len(s.q) - 1.0001); a, b = i.astype(int), j.astype(int); x, y = (i - a)[..., None], (j - b)[..., None]; return X[a, b] * (1 - x) * (1 - y) + X[a + 1, b] * x * (1 - y) + X[a, b + 1] * (1 - x) * y + X[a + 1, b + 1] * x * y

    def F(s, cote):
        def f(t, q): t, q = np.broadcast_arrays(np.asarray(t, float), np.asarray(q, float)); e = np.abs(q) > .985; return s.lit(s.G, t, q * (1 - .015 * e)) + u(s.lit(s.Nn, t, q)) * (cote * s.ep(t) / 2 * (1 - .55 * e))[..., None]
        return f

    def repere(s, t): t = np.asarray(t, float); a, b = np.clip(t - 1.5, 0, s.L), np.clip(t + 1.5, 0, s.L); T = u(s.lit(s.G, b, 0.0) - s.lit(s.G, a, 0.0)); n = u(s.lit(s.Nn, t, 0.0)); b = u(np.cross(n, T)); return s.lit(s.G, t, 0.0), T, np.cross(T, b), b

    def rangs(s):
        """Abscisses des rangs : serres sur l'arete, ou les rangs sont paralleles a elle."""
        v = s.vv[:, 12]; at = lambda x: float(np.interp(x, v, s.t)); a = [0.0, at(-14), at(-3.2), at(-1.3), at(-.1), at(2.2), at(8), at(18)]; return np.r_[a, np.linspace(a[-1], s.L, 11)[1:]]


def ventrale(sg): return Ventrale("ventrale_%s" % ("e" if sg > 0 else "a"), sg)


'''+s[j:]
a="for sg in (1, -1): s = ventrale(sg); O.append((s, SG.pas_courbure(s.c, 15, k0=.006)))"; assert s.count(a)==1; s=s.replace(a,"for sg in (1, -1): s = ventrale(sg); O.append((s, s.rangs()))")
a="z = np.array([-3.0, 6, 26, 46, 66, 84]); y = sol(0 * z + 4, np.maximum(z, 3)) + EP / 2 + np.array([-14, .5, .6, .6, .6, .6])"; assert s.count(a)==1; s=s.replace(a,"z = np.array([-3.2, 5, 26, 46, 66, 84]); y = sol(0 * z + 4, np.maximum(z, 3)) + EP / 2 + np.array([-26, .5, .6, .6, .6, .6])")
open(p+"sangles.py","w",encoding="utf8",newline="\n").write(s)
