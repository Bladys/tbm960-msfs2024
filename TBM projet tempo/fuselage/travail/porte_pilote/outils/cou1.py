import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from pts25 import *
Z = np.load("vitre.npz")
V = np.r_[Q.V0, Q.V0[:1]]; Y = K.point(V)[:, 1]
def station(a):
    c = [(Y[i] + (Y[i + 1] - Y[i]) * t, V[i] + (V[i + 1] - V[i]) * t) for i in range(len(V) - 1) if (V[i, 1] - a) * (V[i + 1, 1] - a) <= 0 and V[i, 1] != V[i + 1, 1] for t in [(a - V[i, 1]) / (V[i + 1, 1] - V[i, 1])]]; return min(c, key=lambda z: z[0])[1]
ST = [-131.5, -129.35, -127, -124.5, -122, -120.5, -119.8, -119.2]; q = np.array([station(a) for a in ST]); t = Q._n(q[-1] - q[1]); w = np.array([t[1], -t[0]]); mi = K.point(q + .2 * w)[:, 1] - K.point(q)[:, 1]; w = w if mi.mean() < 0 else -w
print("q", np.round(q, 2).tolist(), "w", w)
def ray(o, d, Vv, T):
    a, b, c = Vv[T[:, 0]], Vv[T[:, 1]], Vv[T[:, 2]]; e1, e2 = b - a, c - a; p = np.cross(d, e2); de = (e1 * p).sum(1); de = np.where(abs(de) < 1e-12, 1e-12, de); s = o - a; u = (s * p).sum(1) / de; qv = np.cross(s, e1); v = (d * qv).sum(1) / de; tt = (e2 * qv).sum(1) / de; k = (u >= 0) & (v >= 0) & (u + v <= 1) & (tt > 1e-6); return tt[k].min() if k.any() else np.nan
for i, a in enumerate([]):
    r = []
    for ww in np.arange(-.5, 1.61, .1):
        o = K.point((q[i] + ww * w)[None], -6.0)[0]; e = K.point((q[i] + ww * w)[None], 0.0)[0]; d = (e - o) / 6.0; c = ray(o, d, Z["VITRE_PILOTE_CADRE_INT:v"], Z["VITRE_PILOTE_CADRE_INT:t"]); g = ray(o, d, Z["PP_GARNITURE_HAUT:v"], Z["PP_GARNITURE_HAUT:t"]); r.append((round(ww, 1), round(-6 + c, 2), round(-6 + g, 2)))
    print("a %.2f" % a, " ".join("%.1f:%s/%s" % x for x in r))
