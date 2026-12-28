f="refonte/porte6/src/pieces6_prise.py"; s=open(f,encoding="utf8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a); s=s.replace(a,b)
r("(14., 27., 50., 67., 93., 118., 131.), (21.8, 22.3, 23.0, 22.9, 20.4, 16.2, 15.5), 10.2, .15 ","(14., 27., 50., 67., 93., 118., 131.), (21.1, 21.4, 22.2, 22.0, 19.8, 15.8, 15.0), 8.7, .15 ")
r("(-20.0, 13.0, 112.0, 131.0), (25.0, 28.0, 134.0, 142.0) ","(-16.0, 13.2, 112.0, 131.0), (28.5, 30.0, 140.0, 142.0) ")
i=s.index('        a, b = tl.min(), tl.max(); tp = np.interp(tl, (a,) + BOUT_L'); j=s.index("\n",i)
s=s[:i]+'''        a, b = tl.min(), tl.max(); k = s.k; A, B, C, D = BOUT_L; E = np.array((a, A, B, C, D, b)); i = np.clip(np.searchsorted(E, tl, "right") - 1, 0, 4); f = (tl - E[i]) / (E[i + 1] - E[i])
        def aretes(d):
            """t des quatre aretes a la distance d : les deux rampes sont PLANES, donc leur longueur suit la hauteur de la prise (plan de la rampe : son pied et le haut de la face rouge, F-HAHF)"""
            d = np.asarray(d, float) / k; v = np.clip(d / S_L, 0, 1); h = np.interp(d, (D_P, 21.5, S_L), (0, P_H, L_H)) / L_H; e0, e3 = BOUT_P[0] + (A - BOUT_P[0]) * v, BOUT_P[3] + (D - BOUT_P[3]) * v
            return np.stack(np.broadcast_arrays(a + 0 * d, e0, e0 + np.maximum(h * (B - A), 1.5), e3 - np.maximum(h * (D - C), 1.5), e3, b + 0 * d))
        def T(d):
            e = aretes(d)
            if e.ndim == 1: return e[i] * (1 - f) + e[i + 1] * f
            g = np.arange(len(tl)); return e[i, g] * (1 - f) + e[i + 1, g] * f
        return T'''+s[j:]
r("c = _s(tl, F_H, F_H + 6) * (1 - _s(tl, F_B - 6, F_B));","c = _s(tl, F_H, F_H + 3.2) * (1 - _s(tl, F_B - 3.2, F_B));")
r("F_H, F_B = 5.6, 103.0","F_H, F_B = 4.6, 99.5 ")
r("82., 88., 95., 100., 107., 118.), (73., 71., 67., 65.5, 65.3, 65.1, 64.2, 63.7, 62.8, 62., 61.3, 60., 58.8, 55.6, 53.5, 54.5, 58.)","82., 88., 94., 100., 107., 118.), (73., 71., 67.5, 66., 65.6, 65.2, 64.3, 63.8, 62.9, 62.1, 61.4, 60.3, 59.4, 57.8, 57.2, 58., 60.)")
open(f,"w",encoding="utf8",newline="\n").write(s)
