import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from lev3 import *; from cam980 import p980, r980; from cam330 import p330, r330; from camh3 import ph3, rh3
def solve(rr, px, g):
    o, d = rr(np.array(px, float)); d = d[0] if np.ndim(d) > 1 else d; x = np.arange(20.5, 25.0, .02); t = (x - o[0]) / d[0]; P = o + t[:, None] * d; v = g(P); i = np.nonzero(v[:-1] * v[1:] <= 0)[0]; return [P[k].round(2).tolist() for k in i]
_AF = np.arange(-150.0, -110.0, .05); _YT = pch(_AF, YT)
top = lambda P: P[:, 1] - np.interp(P[:, 2], _AF, _YT) - np.interp(P[:, 2], [-128.5, -124.5], [.02, .20]) * np.clip(P[:, 0] - 20.9, 0, 3)
print("jonction hls : point ou le rayon coupe le dessus de l'accoudoir")
for px in [(520, 975), (560, 940), (600, 905), (650, 870), (700, 845), (750, 829), (800, 822), (850, 814), (900, 805), (930, 790), (960, 770), (1000, 735)]: print(px, solve(rh3, px, top))
print("couture ext hls : meme chose")
for px in [(710, 1000), (750, 960), (800, 920), (850, 886), (900, 862), (950, 845), (1000, 833), (1050, 825), (1100, 810)]: print(px, solve(rh3, px, top))
