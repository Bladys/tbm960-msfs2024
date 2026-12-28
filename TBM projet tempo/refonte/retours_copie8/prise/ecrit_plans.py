f="refonte/porte6/src/pieces6_prise.py"; s=open(f,encoding="utf8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("w = _s(r, 0, .85);","w = 1.0;")
r("lev, pf = s.plane(tl, lev, pf);","lev, pf = s.plane(tl, lev, pf); rampe = s.rampes(tl, lev, pf, T); r = rampe(pl, lev); w = _s(r, 0, .85); ea, eb = E_A * w, E_B * w;")
r("met(mix(s.nu(T(d), d)[0], c_, r), d)","b_ = s.nu(T(d), d)[0]; met(mix(b_, c_, rampe(b_, c_)), d)")
r("Fp = mix(s.nu(T(dfin), dfin)[0], fin, r);","b_ = s.nu(T(dfin), dfin)[0]; Fp = mix(b_, fin, rampe(b_, fin));")
r("    def rangs(s, tl):\n",'''    def rampes(s, tl, lev, pf, T):
        """les deux rampes sont des faces PLANES : chacune passe par son pied (sur l'ebrasement, au droit de la levre) et par le bord de la plaque -> part de la hauteur atteinte en chaque point"""
        L = []
        for pied, bord in ((BOUT_L[0], BOUT_L[1]), (BOUT_L[3], BOUT_L[2])):
            ip = int(np.argmin(abs(tl - bord))); u, v = lev[ip], pf[ip]; o = s.nu(np.array([pied]), np.array([S_L * s.k]))[0][0]; n = np.cross(v - u, o - u); L.append((o, n / np.linalg.norm(n)))
        def f(b, c):
            r = 1.0
            for o, n in L: e = (c - b) @ n; e = np.where(abs(e) < 1e-7, 1e-7, e); r = r * _coude(np.clip(((o - b) @ n) / e, -4, 5))
            return r
        s.plans = L; return f
    def rangs(s, tl):
''')
r("(-16.0, 13.2, 112.0, 131.0), (28.5, 30.0, 140.0, 142.0) ","(-17.0, 13.4, 116.0, 132.0), (27.0, 30.0, 139.0, 142.0) ")
r("56.4, 54.7, 53.7, 52.6, 51.9, 51.1, 50.9, 50.0, 47.8, 45.6, 44.5)","55.6, 53.6, 52.4, 51.2, 50.5, 49.7, 49.5, 48.8, 47.2, 45.6, 44.5)")
r("[8, 5, 1.6, 1.6, 3.2, 3.2, .7, .7, 1.1, 5.5, 5.5, .7, .7, 1.1, 1.1, 3.2, 3.2, 1.6, 1.6, 5, 8.0]","[8, 5, 1.6, 1.6, 2.4, 2.4, .7, .7, 1.1, 5.5, 5.5, .7, .7, 1.1, 1.1, 2.4, 2.4, 1.6, 1.6, 5, 8.0]")
r("D - 9, D - 5, D + 6,","D - 7.5, D - 5, D + 6,")
open(f,"w",encoding="utf8",newline="\n").write(s)
