f="refonte/porte6/src/pieces6_prise.py"; s=open(f,encoding="utf8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("PIED_H = (-19.0, 53.5), (14.0, 16.0)          # pied de la rampe du haut, deux points (t, d) releves sur le F-HAHF","PIED_H, COIN_H = ((-19.0, 53.5), (12.5, 16.0)), (12.5, 47.9)          # rampe du haut : deux points (t, d) de son pied, et le coin haut de la face rouge cote fente (F-HAHF)")
r("u = lev[ip]; v = pf[ip] if p2 is None else sur(p2); o = sur(pied);","u = lev[ip]; v = pf[ip]; o = sur(pied)\n            if p2 is not None: X, m, _, _ = s.nu(np.array([COIN_H[0]]), np.array([COIN_H[1] * s.k])); u = X[0] + m[0] * L_H * s.k / IN; v = sur(p2)\n           ")
open(f,"w",encoding="utf8",newline="\n").write(s)
