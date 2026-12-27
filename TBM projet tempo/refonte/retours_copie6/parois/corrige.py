T="H:/TBM 980/TBM 960/TBM projet tempo/"
f=T+"refonte/porte6/src/pieces6_porte.py"; s=open(f,encoding="utf-8",newline="").read(); nl="\r\n" if "\r\n" in s else "\n"; s=s.replace("\r\n","\n")
a='''def pare_brise(cote):
    """retour de la garniture vers la glace du pare-brise et son joint noir ; la partie sous la casquette n'est pas faite"""
'''
assert s.count(a)==1
b='''CONTACT_CASQUETTE = [(-119.5, 19.5), (-118.2, 18.92), (-117.3, 18.71), (-116.6, 18.50), (-115.7, 18.22), (-115.2, 18.02), (-114.7, 17.82), (-114.1, 17.60), (-113.55, 17.30), (-112.8, 16.88), (-111.5, 16.1)]          # (a, y) ou le cuir de COQ_CASQUETTE (27/12, 1 h 50) touche le retour de garniture prolonge ; mesure par retours_copie6/parois/jeu3.py, symetrique a .1 po


def rogne(m, f):
    """partie de la maille m ou f >= 0 (une valeur par sommet) ; les faces a cheval sont coupees net, normales et UV interpolees : pas de bord en escalier"""
    V, N, U, F, T, memo = list(m.V), list(m.N), list(m.UV), [], [], {}; f = np.where(np.abs(f) < 1e-6, 0, f)
    def coupe(i, j):
        k = (min(i, j), max(i, j))
        if k not in memo: i, j = k; t = f[i] / (f[i] - f[j]); memo[k] = len(V); V.append(m.V[i] + t * (m.V[j] - m.V[i])); N.append(_n(m.N[i] + t * (m.N[j] - m.N[i]))); U.append(m.UV[i] + t * (m.UV[j] - m.UV[i]))
        return memo[k]
    for q, tag in zip(m.F, m.T):
        q = [int(i) for i in q if i >= 0]; r = []
        for i, j in zip(q, q[1:] + q[:1]):
            if f[i] >= 0: r.append(i)
            if f[i] * f[j] < 0: r.append(coupe(i, j))
        if len(r) < 3 or max(f[i] for i in q) <= 0: continue
        for p in ([r + [-1]] if len(r) == 3 else [r] if len(r) == 4 else [r[:4], [r[0]] + r[3:] + [-1] * (5 - len(r) + 1)]): F.append(p); T.append(tag)
    return K.Maille(np.array(V), np.array(N), np.array(F, int).reshape(-1, 4), np.array(U), T)._extrait(np.ones(len(F), bool)) if F else m._extrait(np.zeros(len(m.F), bool))


def pare_brise(cote):
    """retour de la garniture vers la glace du pare-brise et son joint noir ; sous la casquette il s'arrete a JEU mm d'elle (27/12 : il finissait avant, a -115,4, et la tole noire se voyait en se penchant au-dessus de la planche)"""
'''
s=s.replace(a,b)
i=s.index("    x = \"pare_brise_g\" if cote > 0 else \"pare_brise_d\"; m = K.ebrasement("); j=s.index("\n",i); L=s[i:j]; c="return m._extrait(v[np.where(m.F >= 0, m.F, m.F[:, :1])].any(1))"; assert L.endswith(c)
L=L.replace(c,'''g = v[np.where(m.F >= 0, m.F, m.F[:, :1])].any(1)
    X = K.point(q * [cote, 1]) if False else m.V; f = X[:, 1] - np.interp(X[:, 2], *np.array(CONTACT_CASQUETTE).T) - MARGE_CASQUETTE; z = (np.abs(X[:, 0]) > 20.0) & (X[:, 2] > -118.5) & (X[:, 2] < -111.5)          # le bout : du dernier rang d'avant jusqu'a la casquette
    return m._extrait(g) + rogne(m._extrait(~g & z[np.where(m.F >= 0, m.F, m.F[:, :1])].all(1)), f)''')
s=s[:i]+L+s[j:]
open(f,"w",encoding="utf-8",newline="").write(s.replace("\n",nl))
