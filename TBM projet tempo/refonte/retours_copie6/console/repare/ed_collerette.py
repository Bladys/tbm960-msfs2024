import re,sys
f="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils/mobiles.py"; s=open(f,encoding="utf-8").read()
a=s.index("    # toile ecartee par la tige : une bande"); b=s.index("    out += [bande(-1), bande(1)]; return somme(out)")
n='''    # toile ecartee par la tige : une bande qui contourne l'avant, monte contre les flancs, puis s'effile le long du bord libre de chaque levre et y finit en pointe. Le 26/12 (retour de la copie 6) elle finissait coupee net, avec deux pointes anguleuses et un contour a facettes
    ze = TC + DEMI + 3.4; zs = TC - 2.; za = TC - DEMI * np.cos(np.linspace(0, np.pi / 2, 10 if N == 0 else 26))[:-1]; ar = TC + (ze - TC) * np.sin(np.linspace(0, np.pi / 2, 15 if N == 0 else 40)); Z = np.r_[za, ar]; F = np.array([0, .03, .10, .34, .64, .9, 1.]) if N == 0 else np.r_[0, .012, .03, .06, .10, np.linspace(.15, .9, 14), .95, .98, 1.]
    ls = lambda x: x * x * x * (x * (6 * x - 15) + 10)                                       # passage de 0 a 1 sans cassure de pente ni de courbure
    def larg_(z): x = np.clip((z - zs) / (ze - zs), 0, 1); return .42 + 5.08 * (1 - ls(x ** .82))
    def bord_(z): a_, b_ = float(_barque(z)) + .12, float(_ouv(z)) + .15; k = .9; h = min(1., max(0., .5 + .5 * (a_ - b_) / k)); return b_ + (a_ - b_) * h + k * h * (1 - h) if z > TC else a_          # la tige puis la levre ouverte, raccord arrondi
    def bande(sg):
        G = []
        for z0 in Z:
            L = []; w = larg_(z0); fin = ls(min(1., max(0., (z0 - (ze - 4.5)) / 4.5)))
            for f in F:
                if z0 < TC: tt = (z0 - TC) / DEMI; u = (LARG + .12 + w * f) * max(0., 1 - abs(tt) ** (2.4 - .2 * f)) ** .8; z = TC + (z0 - TC) * (1.004 + .012 * f); hi = 2.2
                else: z = z0; u = bord_(z) + w * f; hi = 1.12 + 1.08 * (.5 + .5 * math.cos(np.pi * min(1., max(0., (z - TC) / (DEMI - 4.)))))
                h = .12 + (hi - .12) * (.5 + .5 * math.cos(np.pi * f)); b = (1.15 if z0 < TC - 9 else .84) * min(1., max(0., (5.35 - u) / .5)); h = max(h, b, .30 if z0 < TC - 9 else 0.)                                                       # au-dessus du bourrelet du sillon
                if f < .1 and z0 > TC + 8: h = max(.84, h - .3 * (1 - f / .1) ** 2)
                h = h * (1 - fin) + (b + .1 if u < 5.35 else .1) * fin; r = RA - float(D_LEV(max(u, .5))) + h; L.append((sg * u, math.sqrt(r * r - z * z), z))
            G.append(L)
        # ourlet replie sous le bout et sous le bord libre : on ne voit pas l'envers de la bande depuis l'arriere
        G = np.array(G); jl = int(np.argmin(np.abs(F - .9))) + 1; ka = int((Z < TC + DEMI - 1.2).sum()) - 1; D = G[ka:, :jl].copy(); R_ = np.hypot(D[..., 1], D[..., 2]); u = np.abs(D[..., 0]); h = R_ - RA + D_LEV(np.maximum(u, .5)); o = np.where(u > 4.7, np.maximum(.5 * h, .06), .09); o[:, 0] = 0; o[-1] = 0; D[..., 1:] *= (1 - o / R_)[..., None]
        return _tri(grille(G, "toile", vers=(0, 1, 0))) + _tri(grille(D, "toile", vers=(0, -1, 0)))
'''
s=s[:a]+n+s[b:]; open(f,"w",encoding="utf-8",newline="").write(s)
