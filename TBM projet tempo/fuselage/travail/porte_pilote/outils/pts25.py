import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts20 import *; import pieces_fus_porte_pilote as Q
def coupe_d(px, d, cam="330", sens=0):
    """rayon coupe a la profondeur d (nombre, ou fonction de s)"""
    o, r = ray2(cam, px); t = np.arange(60, 190, .02); P = o + t[:, None] * r; R = REL(P); ok = (np.abs(R[3]) < 9) & (R[2] > -9); P, R = P[ok], R[:, ok]
    if callable(d): S = LS[((R[:2].T[:, None] - CF[::4]) ** 2).sum(2).argmin(1) * 4]; v = R[2] - np.array([d(s) for s in S])
    else: v = R[2] - d
    k = np.abs(v).argmin(); return P[k], s_ex(P[k]), float(R[3, k]), float(R[2, k]), float(v[k])
def pr(n, px, d, cam="330"): P, s, e, dd, v = coupe_d(px, d, cam); print("%-22s %s -> s %6.2f e %6.2f d %5.2f H (%.2f %.2f %.2f)%s" % (n, px, s, e, dd, *P, "" if abs(v) < .1 else "  ?? %.2f" % v)); return s, e, dd
if __name__ == "__main__":
    br = lambda s: float(Q.d_bride(s)) - .02
    for px in ((25, 70), (50, 82), (100, 102), (150, 125), (200, 147), (250, 172), (300, 195), (350, 217), (400, 228), (455, 252), (487, 285), (517, 310), (540, 340), (552, 370), (559, 400), (560, 445), (561, 532), (562, 545), (572, 595), (582, 645), (590, 695), (595, 745), (596, 760)): pr("bord garniture claire", px, br)
    for px in ((215, 192), (265, 212), (315, 232)):
        for d in (-1.5, -2.0, -2.5): pr("fente av", px, d)
    for px in ((152, 126), (430, 239), (557, 376), (571, 421), (581, 510), (601, 813), (615, 1017), (630, 1235), (607, 1410)): pr("vis doree", px, br)
    pr("vis ovale", (570, 892), br); pr("tige grise", (607, 1152), br); pr("cordon", (597, 885), br); pr("piece claire bas", (556, 1442), br)
    for px in ((480, 642), (518, 645), (540, 648), (600, 645.6)): pr("limite claire t980", px, -4.2, "980")
