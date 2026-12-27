import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from langue import *
OR2 = np.array([178, -4.26, -129.35]); W = lambda P: (np.asarray(P) - OR2)
def plan(k, p, a, dec):
    r = rayon(CA[k], p)[0]; o = CA[k]["pos"] + dec; t = (a - o[2]) / r[2]; return o + t * r
FENTE = [(4097, 1985), (4090, 2015), (4080, 2045), (4066, 2080), (4050, 2115), (4027, 2152), (4000, 2190), (3975, 2222), (3950, 2253), (3925, 2280), (3900, 2300), (3875, 2314), (3850, 2327)]
for a in (-143.7, -143.95):
    P = np.array([plan("hegm", p, a, np.array([0, 0, -.47])) for p in FENTE]); s = P[:, 0] - 178; h = (P - OR2) @ np.array([0, math.cos(2.3 * math.pi / 180), -math.sin(2.3 * math.pi / 180)]); print("section a", a, " ".join("(%.2f, %.2f)" % t for t in zip(s, h)))
    # ajustement : superellipse
    def res(q): B, E, D, p = q; r = D - E; return (np.abs(s / B) ** p + np.abs((h + E) / r) ** p) ** (1 / p) - 1
    for p in (1.4, 1.6, 1.8, 2.0, 2.3):
        f = lambda q: np.r_[res([q[0], q[1], q[2], p]) * 4, .1 * (q[2] - 4.55)]; z = least_squares(f, [4.5, 1.1, 4.4]); print("   p %.1f B %.2f E %.2f D %.2f  ecart max %.3f" % (p, *z.x, np.abs(z.fun).max()))
