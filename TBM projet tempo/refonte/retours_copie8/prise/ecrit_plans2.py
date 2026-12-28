f="refonte/porte6/src/pieces6_prise.py"; s=open(f,encoding="utf8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("for pied, bord in ((BOUT_L[0], BOUT_L[1]), (BOUT_L[3], BOUT_L[2])):","for pied, bord, p2 in ((PIED_H[0], BOUT_L[1], PIED_H[1]), ((BOUT_L[3], S_L), BOUT_L[2], None)):")
r("u, v = lev[ip], pf[ip]; o = s.nu(np.array([pied]), np.array([S_L * s.k]))[0][0];","sur = lambda q: s.nu(np.array([q[0]]), np.array([q[1] * s.k]))[0][0]; u = lev[ip]; v = pf[ip] if p2 is None else sur(p2); o = sur(pied);")
i=s.index("BOUT_L, BOUT_P = "); s=s[:i]+"PIED_H = (-19.0, 53.5), (14.0, 16.0)          # pied de la rampe du haut, deux points (t, d) releves sur le F-HAHF\n"+s[i:]
r("10.2, .15 " if "10.2, .15 " in s else "8.7, .15 ","7.6, .15 ")
open(f,"w",encoding="utf8",newline="\n").write(s)
