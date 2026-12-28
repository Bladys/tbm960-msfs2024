f="refonte/porte6/src/pieces6_prise.py"; s=open(f,encoding="utf8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("        def f(b, c):\n            r = 1.0\n","        def f(b, c, t):\n            r = _coude((t - T_MIN) / 8.0)\n")
r("rampe = s.rampes(tl, lev, pf, T); r = rampe(pl, lev);","rampe = s.rampes(tl, lev, pf, T); T = s.suit(tl, T); pl, nl, _, _ = s.nu(T(sl), sl); r = rampe(pl, lev, T(sl));")
r("rampe(b_, c_)), d)","rampe(b_, c_, T(d))), d)"); r("rampe(b_, fin));","rampe(b_, fin, T(dfin)));")
r("    def rangs(s, tl):\n",'''    def suit(s, tl, T):
        """les colonnes du maillage suivent les vraies aretes des rampes (pied : la rampe coupe l'ebrasement ; haut : elle coupe la plaque), cherchees a chaque distance d"""
        k = s.k; D = np.arange(D_P, S_L + .1, 2.0); g = np.arange(-45.0, 165.0, .25); R = []
        for d in D:
            b, m, _, _ = s.nu(g, np.full(len(g), d * k)); h = np.interp(d, (D_P, 21.5, S_L), (.6, P_H, L_H)) * k / IN; v = [((o - b) @ n) / (h * (m @ n)) for o, n in s.plans]; u = g < 60
            R.append((np.interp(0, v[0][u], g[u]), np.interp(1, v[0][u], g[u]), g[~u][::-1][np.searchsorted(v[1][~u][::-1], 1)], g[~u][::-1][np.searchsorted(v[1][~u][::-1], 0)]))
        s.tab = D * k, np.array(R).T; return T
    def rangs(s, tl):
''')
i=s.index("BOUT_L, BOUT_P = "); s=s[:i]+"T_MIN = -25.0                                                                         # la rampe s'arrete la, cote glace (F-HAHF)\n"+s[i:]
open(f,"w",encoding="utf8",newline="\n").write(s)
