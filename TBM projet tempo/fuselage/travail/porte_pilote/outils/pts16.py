"""positions exactes des penes sur la garniture, distance a l'habillage, retrait et volume balaye du doigt basculant"""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
import pieces_fus_porte_pilote as Q
G_ = {"PP_PENE_AR": (f_haut, 56.8, -2.32, -.12, (-.95, -.22), (0, -.17), (0, .74)), "PP_PENE_HAUT": (f_haut, 78.2, -2.50, 0, (-.95, -.30), (0, -.25), (0, .40)), "PP_PENE_AV": (f_haut, 90.6, -2.70, 0, (-.90, -.30), (.08, -.25), (.10, .50)), "PP_PENE_BAS": (f_bas, 22.4, -1.25, 0, (-.75, -.25), (0, -.2), (0, .44))}
for n, (f, s, d, y0, pv, co, (bx, zt)) in G_.items():
    M = Q.sur_porte(f, s, d); p, m, X_, Y_ = M[:3, 3], M[:3, 2], M[:3, 0], M[:3, 1]; o = p + y0 * Y_; t = np.arange(0, 1.6, .01); g = o + t[:, None] * m; rr = REL(g); k = -1
    for i in range(len(t)):
        h = habit(np.array([LS[((rr[:2, i] - CF) ** 2).sum(1).argmin()]]))[0]
        if rr[3, i] >= np.interp(-rr[2, i], -h[:7, 1], h[:7, 0]): k = i; break
    r = np.hypot(bx - pv[0], zt - pv[1]); a0 = np.degrees(np.arctan2(zt - pv[1], bx - pv[0])); a1 = np.degrees(np.arcsin((-.07 - pv[1]) / r)); an = a0 - a1; c, s_ = np.cos(np.radians(an)), np.sin(np.radians(an)); rot_ = lambda x, z: (pv[0] + (x - pv[0]) * c + (z - pv[1]) * s_, pv[1] - (x - pv[0]) * s_ + (z - pv[1]) * c)
    print('    "%s": dict(p=(%.4f, %.4f, %.4f), n=(%.4f, %.4f, %.4f), x=(%.4f, %.4f, %.4f), y=%.2f, pivot=(%.2f, %.2f), coude=(%.2f, %.2f), bout=(%.2f, %.2f), angle=%.1f),   # distance a l\'habillage %.2f ; retire : coude (%.2f, %.2f), bout (%.2f, %.2f)' % (n, *p, *m, *X_, y0, *pv, *co, bx, zt, an, t[k], *rot_(*co), *rot_(bx, zt)))
    # epaisseur de garniture restante sous le balayage
    w = min(-f((o + (x) * X_ + z * m)[None])[0] for x, z in [rot_(*co), rot_(bx, zt), pv]); print("       garniture autour du coude retire : %.2f" % -f((o + rot_(*co)[0] * X_ + (rot_(*co)[1] - .12) * m)[None])[0], "s,d du bout", [round(float(v), 2) for v in (lambda r: (s_ex(o + zt * m), r[3], r[2]))(REL((o + zt * m)[None])[:, 0])])
