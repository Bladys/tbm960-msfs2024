import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from pts2 import *
def surf(cam, px):
    o, d = ray(cam, px); t = np.arange(10, 300, .01); P = o + t[:, None] * d; P = P[(P[:, 0] > 18) & (P[:, 0] < 26) & (P[:, 1] > 2) & (P[:, 1] < 14) & (P[:, 2] > -142) & (P[:, 2] < -114)]
    if not len(P): return None
    g = P[:, 0] - (x_fond(P[:, 2]) - .02); i = np.nonzero(g[:-1] * g[1:] <= 0)[0]; return P[i[0]] if len(i) else None
z = 2228 / 2000
def t(X, Y): return 400 + X * z / 5, 600 + Y * z / 5
def n(X, Y): return X * z / 3.6, 630 + (Y * z - 958) / 3.6
def h(X, Y): return 600 + (X * z - 1108) / 2.8, 520 + Y * z / 2.8
PT = {"t980 fin int": ("980", t(266, 360)), "t980 fin ext": ("980", t(300, 343)), "t980 lim ext": ("980", t(224, 188)), "t980 lim int": ("980", t(212, 240)), "t980 pointe": ("980", t(118, 240)), "t980 dessous rouge": ("980", t(165, 283)),
      "n330 fin int": ("330", n(300, 1162)), "n330 fin ext": ("330", n(386, 1112)), "n330 lim ext": ("330", n(132, 940)), "n330 lim int": ("330", n(122, 1022)), "n330 haut ext": ("330", n(260, 985)),
      "hls fin int": ("hls", h(1447, 372)), "hls fin ext": ("hls", h(1494, 335)), "hls lim ext": ("hls", h(1404, 172)), "hls lim int": ("hls", h(1374, 250)), "hls pointe": ("hls", h(1145, 285)), "hls base h": ("hls", h(1232, 188)), "hls base b": ("hls", h(1240, 288)), "hls bouton": ("hls", h(1665, 420)),
      "hls HOLD bas g": ("hls", h(1505, 402)), "hls HOLD fin d int": ("hls", h(1790, 350)), "hls HOLD fin d ext": ("hls", h(1838, 345)), "hls HOLD haut": ("hls", h(1730, 185)),
      "n330 HOLD bas g": ("330", n(312, 1335)), "n330 HOLD bas d": ("330", n(405, 1335)), "n330 HOLD fin ext": ("330", n(800, 1300)), "n330 HOLD fin int": ("330", n(715, 1310)), "n330 HOLD haut": ("330", n(560, 1062)),
      "t980 HOLD bas g": ("980", t(262, 535)), "t980 HOLD fin ext": ("980", t(446, 490)), "t980 HOLD haut": ("980", t(352, 316))}
for k, (c, px) in PT.items():
    p = surf(c, px); print("%-20s px %s" % (k, np.round(px, 1).tolist()), "-" if p is None else "a %.2f y %.2f" % (p[2], p[1]))
