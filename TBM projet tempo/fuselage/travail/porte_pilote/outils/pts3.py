import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
def chant(f, s, d, recul=.4): M = rep_chant(s, d, recul); p, z = pose_sur(f, M[:3, 3], -M[:3, 2], 6.0); return p, M[:3, 2], z
for n, f, s, d in (("AR", f_haut, 57.6, -2.15), ("HAUT", f_haut, 78.2, -2.15), ("AV", f_haut, 91.9, -2.15), ("BAS", f_bas, 22.9, -2.0)):
    p, z, m = chant(f, s, d); r = REL(p[None])[:, 0]; h = habit(np.array([s]))[0]; print(n, "p", p.round(3).tolist(), "dir", z.round(3).tolist(), "chant n", m.round(2).tolist(), "e %.2f d %.2f w %.2f" % (r[3], r[2], r[4]), "cadre e %.2f" % np.interp(-d, -h[:7, 1], h[:7, 0]))
def emb(px, dec=.03):
    o, d = ray("hls", px); t = np.arange(20, 260, .01); P = o + t[:, None] * d; P = P[(P[:, 0] > 17) & (P[:, 0] < 26.5) & (P[:, 1] > 6) & (P[:, 1] < 20) & (P[:, 2] > -146) & (P[:, 2] < -114)]
    r = REL(P); g = r[2] + 1.28 + 1.295 * (r[4] + .35) + dec; ok = (r[4] > -.6) & (r[4] < 2.5); i = np.nonzero((g[:-1] * g[1:] <= 0) & ok[1:])[0]; return (P[i[0]], r[4][i[0]], r[2][i[0]]) if len(i) else None
for px in ((505, 497), (540, 515), (640, 480), (650, 497), (760, 442), (770, 465), (900, 415), (905, 440), (990, 397), (1018, 414)):
    v = emb(px); print("grille", px, "-" if v is None else "%s w %.2f d %.2f" % (v[0].round(2), v[1], v[2]))
