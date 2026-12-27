"""rectangle du placard 1 ajuste sur les trois photos ; puis section de l'appui a a donne"""
from pts25 import *
from scipy.optimize import least_squares
print("pret")
pj_ = dict(hls=lambda X: ph3(np.atleast_2d(X)), n330=lambda X: N3.p330(np.atleast_2d(X)), t980=lambda X: p980(np.atleast_2d(X)))
def seg(q, a, b): a, b = np.array(a, float), np.array(b, float); n = np.array([-(b - a)[1], (b - a)[0]]); return float((q - a) @ n / np.linalg.norm(n))
def cadre(v):
    c, l, w = v[:3], v[6], v[7]; from scipy.spatial.transform import Rotation as Ro
    R0 = np.array([[0, 0, 1.0], [-1, 0, 0], [0, 1, 0]]).T            # colonnes : long (a), travers (dehors), normale
    U = Ro.from_rotvec(v[3:6]).as_matrix(); e = U @ np.array([0, 0, 1.0]); t = U @ np.array([1.0, 0, 0])      # e : long vers l'avant ; t : travers vers dehors
    return dict(fi=c + e * l / 2 - t * w / 2, fo=c + e * l / 2 + t * w / 2, ri=c - e * l / 2 - t * w / 2, ro=c - e * l / 2 + t * w / 2), e, t
def res(v, det=False):
    C, e, t = cadre(v); r = []; n = []
    def add(k, x, s): n.append((k, x)); r.append(x / s)
    D = v[8:14]; H = {k: pj_["hls"](p)[0] + D[:2] for k, p in C.items()}; T9 = {k: pj_["t980"](p)[0] + D[2:4] for k, p in C.items()}; T3 = {k: pj_["n330"](p)[0] + D[4:6] for k, p in C.items()}
    for k, q in dict(ro=(504, 493), ri=(537, 516), fo=(993, 397.5), fi=(1019, 415)).items(): add("hls " + k + " x", H[k][0] - q[0], 8); add("hls " + k + " y", H[k][1] - q[1], 2)
    # n330 : bandes y ; bout droit
    for k, y in dict(fo=552, ro=554, fi=562.5, ri=564).items(): add("330 " + k + " y", T3[k][1] - y, 3)
    add("330 fo x", T3["fo"][0] - 337, 6); add("330 fi x", T3["fi"][0] - 330, 6); add("decal h", D[0], 7); add("decal h", D[1], 7); add("decal t", D[2], 5); add("decal t", D[3], 5); add("decal n", D[4], 1.5); add("decal n", D[5], 1.5)
    # t980 : coin avant interieur, bord bas, bord haut
    add("980 fi x", T9["fi"][0] - 516, 4); add("980 fi y", T9["fi"][1] - 604, 3)
    m = lambda a, b, x: a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])
    for x, y in ((400, 587.8), (430, 592), (460, 595.9), (490, 600)): add("980 bas %d" % x, m(T9["ri"], T9["fi"], x) - y, 3)
    for x, y in ((400, 575.5), (430, 581)): add("980 haut %d" % x, m(T9["ro"], T9["fo"], x) - y, 3)
    if det: return n, C, H, T9, T3, e, t
    return np.array(r)
best = None
for w0 in (.8, 1.5):
    for th in (0, .5, 1.0):
        v0 = np.r_[22.6, 9.2, -124.8, 0, 0, th, 9.2, w0, 0, 0, 0, 0, 0, 0]; o = least_squares(res, v0, loss="soft_l1")
        if best is None or o.cost < best.cost: best = o
        print(w0, th, "cout %.2f" % o.cost, np.round(o.x, 2))
n, C, H, T9, T3, e, t = res(best.x, True)
print("cout", best.cost, "L %.2f l %.2f" % tuple(best.x[6:8]), "long", e.round(3), "travers", t.round(3), "pente du travers %.1f deg" % np.degrees(np.arctan2(t[1], t[0])))
for k, p in C.items(): R_ = REL(p[None])[:, 0]; print(k, p.round(2), "w %.2f d %.2f" % (R_[4], R_[2]), "hls", H[k].round(0), "t980", T9[k].round(0), "n330", T3[k].round(0))
print(" ".join("%s %.1f;" % q for q in n))

for w in (.4, .6, .8, 1.0, 1.25, 1.54):
    o = least_squares(lambda u: res(np.r_[u[:7], w, u[7:]]), np.r_[best.x[:7], best.x[8:]], loss="soft_l1"); v = np.r_[o.x[:7], w, o.x[7:]]; n, C, H, T9, T3, e, t = res(v, True)
    print("largeur imposee %.2f : cout %.2f" % (w, o.cost), "pente %.1f" % np.degrees(np.arctan2(t[1], t[0])), "fi", C["fi"].round(2), "fo", C["fo"].round(2), "ri", C["ri"].round(2), "ro", C["ro"].round(2), "decal", v[8:].round(1))
