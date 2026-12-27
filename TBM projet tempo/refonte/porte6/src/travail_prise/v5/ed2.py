f="src/pieces6_prise.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("FOND = (3, 2) ","CHARGE = ((3.0, -80.0, 25.0, .72, .16), None)                                      # poussee sur la plaque : fleche (mm), place et largeur le long de x, place et largeur sur la coupe\nFOND = (3, 2) ")
r("def _plaque(xa, xb, bord, pas=(2.0, 1.5)):","def _plaque(xa, xb, charge=None, pas=(2.0, 1.5)):")
r("f[li] = np.linalg.solve(H[np.ix_(li, li)], -H[np.ix_(li, ~li)] @ f[~li]);","""b = -H[np.ix_(li, ~li)] @ f[~li]
    if charge:
        q, x0, lx, s0, ls = charge; X = xa + np.sign(xb - xa) * hx * (np.arange(nx) - 2) - XC; p = np.exp(-.5 * ((X - x0) / lx) ** 2)[:, None] * np.exp(-.5 * ((g / S - s0) / ls) ** 2)[None]; b = np.c_[b, p.ravel()[li]]
    y = np.linalg.solve(H[np.ix_(li, li)], b); f[li] = y[:, :2]
    if charge: z = y[:, 2] / y[:, 2].max() * q; un = np.interp(np.interp(g, c["g"], c["ug"]), np.linspace(0, 1, len(c["an_nu"])), c["an_nu"]); un = np.broadcast_to(un, (nx, ns)).ravel()[li]; f[li] += z[:, None] * np.stack([np.sin(un), -np.cos(un)], 1)          # poussee suivant la normale de l'ebrasement
   """)
r("_plaque(XC + n[0], XC + n[1], None)","_plaque(XC + n[0], XC + n[1], CHARGE[k])")
r("uA=u[iA], v=vn","an_nu=an, uA=u[iA], v=vn")
open(f,"w",encoding="utf-8",newline="\n").write(s)
