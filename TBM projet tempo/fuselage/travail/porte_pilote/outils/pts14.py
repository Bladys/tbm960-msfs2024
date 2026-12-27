"""memes details du chant releves sur trois photos (t980, F-HAHF, N960DH) et reportes sur la garniture, porte ramenee fermee"""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *; import commun as CO
import pieces_fus_porte_pilote as Q
A_, B_, _ = F.AXES["PORTE_PILOTE"]; MI = {z: np.linalg.inv(F.matrice(A_, B_, a)) for z, a in (("ho", -117.25), ("dh", -119.75))}; MO = {z: np.linalg.inv(m) for z, m in MI.items()}
def rai(z, px):
    if z == "980": return ray("980", px)
    o, d = CO.rayonz(z, px); d = np.atleast_2d(d)[0]; M = MI[z]; return M[:3, :3] @ np.asarray(o, float).ravel() + M[:3, 3], M[:3, :3] @ d
def px_bande(z, s, x):
    q, w, _ = au([s]); f = lambda d: CO.projz(z, F.applique(MO[z], K.point(q, d)))[0]; a, b = f(0.0), f(-1.0); return a + x * (b - a)
def rep(z, px, f=tout):
    o, d = rai(z, px); t = np.arange(0, 500, .04); P = o + t[:, None] * d; ok = (P[:, 0] > 14.2) & (P[:, 0] < 27) & (P[:, 1] > -14.5) & (P[:, 1] < 30) & (P[:, 2] > -148.5) & (P[:, 2] < -112.7); P = P[ok]
    if not len(P): return None
    v = f(P); i = np.nonzero(v <= 0)[0]
    if not len(i): return None
    p = P[i[0]]; r = REL(p[None])[:, 0]; return s_ex(p), r[3], r[2], p
D_ = {"dh": {"teton": (166, 837), "plaque teton g": (147, 837), "plaque teton d": (188, 837), "plaque teton h": (160, 816), "plaque teton b": (160, 856), "vis": (170, 968), "anneau": (275, 1120), "anneau ext g": (236, 1118), "anneau ext d": (313, 1122), "anneau ext h": (270, 1090), "anneau ext b": (278, 1150), "pene bas coin h": (196, 1156), "pene bas pointe": (248, 1172), "pene bas coin b": (216, 1192), "vis basse": (243, 1212), "pene ar hg": (250, 346), "pene ar hd": (280.4, 351), "pene ar bd": (261.4, 409.5), "pene ar bg": (238, 403), "vis haute": (244.3, 276.6), "vis mi": (160, 633), "ferrure hg": (147, 680.4), "ferrure hd": (196.8, 683), "ferrure bd": (196.2, 738.6), "ferrure bg": (147, 741.8)},
      "ho": {n: px_bande("ho", s, x) for n, (s, x) in {"teton": (39.85, 1.3), "plaque teton d": (39.9, 2.0), "vis": (34.7, 1.0), "anneau": (28.4, 3.87), "anneau ext g": (28.0, 2.42), "anneau ext d": (28.7, 5.32), "anneau ext h": (26.8, 3.9), "anneau ext b": (30.0, 3.9), "pene bas pointe": (24.5, 2.6), "vis basse": (20.2, 1.35), "pene ar g": (57.05, 2.2), "pene ar d": (57.1, 3.42), "pene ar h": (58.35, 2.8), "pene ar b": (55.75, 2.8), "vis haute": (60.0, 1.05), "vis mi": (47.2, 1.2), "ferrure d": (44.6, 2.67), "ferrure h": (45.7, 1.7), "ferrure b": (43.5, 1.7), "bout arriere poignee": (42, 4.5)}.items()},
      "980": {"teton": (148.3, 765), "vis": (201, 906.6), "anneau": (346.7, 1056), "anneau ext g": (304.5, 1048), "anneau ext d": (386.5, 1067), "gache": (359.5, 1095.5), "vis basse": (411, 1113), "pene ar hg": (135, 170), "pene ar hd": (172, 176), "pene ar bd": (157, 255), "pene ar bg": (123, 251), "vis haute": (135, 99), "vis mi": (88, 530), "ferrure hg": (80, 586), "ferrure hd": (140, 595), "ferrure bd": (150, 651), "ferrure bg": (103, 656), "ferrure vis 2": (125, 595.8), "ferrure vis 3": (136.7, 640), "ferrure vis 1": (91.7, 599), "voyant ar": (186, 190)}}
if __name__ == "__main__":
    for n in dict.fromkeys(k for z in ("980", "ho", "dh") for k in D_[z]):
        L = []
        for z in ("980", "ho", "dh"):
            if n in D_[z]: v = rep(z, D_[z][n]); L.append("%s %-22s" % (z, "-" if v is None else "s %.2f e %.2f d %.2f" % v[:3]))
        print("%-18s" % n, " | ".join(L))
