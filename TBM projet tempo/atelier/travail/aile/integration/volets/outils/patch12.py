# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/volets/outils"); sys.dont_write_bytecode = True
from patch1 import patch
patch("pieces_aile_mecavolet.py", [
    ('X_, Y_ = _surface(P, N, sv, 11.5, cote); p = p + (croix(', 'X_, Y_ = _pose_vis(V_, F, *_surface(P, N, sv, 11.5, cote)); p = p + (croix('),
    ('def _surface(P, N, s, prof, cote):', '''def _pose_vis(V_, F, X, Y, r=8.0):
    """plan moyen de la coque sous une coupelle de rayon r (mm) : la coque est a facettes, une coupelle posee sur la normale calculee s'enfoncait d'un cote"""
    T_ = BVHTree.FromPolygons(V_, F); X, Y = np.array(X, float), np.array(Y, float)
    for _ in range(3):
        a = np.cross(Y, (0.0, 1.0, 0.0) if abs(Y[1]) < .8 else (1.0, 0, 0)); a /= np.linalg.norm(a); b = np.cross(Y, a); L = []
        for i in range(16):
            u, v = r * math.cos(i * math.pi / 8), r * math.sin(i * math.pi / 8); h = T_.ray_cast(Vector((X + a * u + b * v + 8 * Y) * K), Vector(-Y), 16 * K)
            if h[0] is not None: L.append((u, v, 1.0, 8 - h[3] / K))
        if len(L) < 8: return X, Y
        L = np.array(L); c = np.linalg.lstsq(L[:, :3], L[:, 3], rcond=None)[0]; reste = float((L[:, 3] - L[:, :3] @ c).max()); X = X + Y * c[2]; Y = Y - a * c[0] - b * c[1]; Y /= np.linalg.norm(Y)
    return X + Y * min(reste, .6), Y


def _surface(P, N, s, prof, cote):'''),
    ('L = J[-1] * .8 + P[-1] * .2; L[:, 0] += 2.2; p = p + FO.balaye([tuple(v * K) for v in L], 2.3 * K, 5,', 'L = J[-1] * 1.0; L[:, 0] += 2.6; p = p + FO.balaye([tuple(v * K) for v in L], 2.7 * K, 5,'),
])
patch("pieces_aile_volet.py", [
    ('t0, t1 = float(np.interp(s, C[:, 0], C[:, 1])), T0["I"] - 30.4;', 't0, t1 = float(np.interp(s, C[:, 0], C[:, 1])), T0["I"] - 30.4 + 7.0 * float(np.clip((s - 60) / 327, 0, 1)) ** 1.3;'),
])
