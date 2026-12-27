# cale la camera de l'image 930_3 (depuis le siege) sur nos pieces, porte grande ouverte
import sys, numpy as np
sys.path.insert(0, sys.argv[1])
import mouvement_fus as MV
from scipy.optimize import least_squares
P = MV.etat(pilote=float(sys.argv[2]) if len(sys.argv) > 2 else 1.0)["PORTE_PILOTE"]; T = lambda p: P[:3, :3] @ np.array(p, float) + P[:3, 3]
W, H = 943, 1316
PTS = [((21.557, 17.464, -119.834), 640, 380), ((19.585, 24.14, -129.84), 365, 135), ((23.50, 6.11, -124.83), 534, 735), ((22.12, 5.6, -119.3), 612, 832), ((21.9, 5.93, -132.72), 368, 688), ((24.2, 12.9, -118.2), 706, 628), ((22.6, 12.6, -137.2), 345, 440), ((21.44, 23.2, -145.0), 205, 130), ((23.3, -10.6, -116.0), 600, 1290), ((20.3, -10.3, -125.7), 410, 1190)]
X = np.array([T(p) for p, _, _ in PTS]); Y = np.array([(x, y) for _, x, y in PTS], float)
def proj(v):
    o, yaw, pit, rol, f = v[:3], v[3], v[4], v[5], v[6]; a = np.array([np.sin(yaw) * np.cos(pit), np.sin(pit), np.cos(yaw) * np.cos(pit)]); r = np.cross(a, (0, 1., 0)); r /= np.linalg.norm(r); u = np.cross(r, a); c, s = np.cos(rol), np.sin(rol); r, u = r * c + u * s, u * c - r * s; d = X - o; z = d @ a; return np.stack([W / 2 + f * (d @ r) / z, H / 2 - f * (d @ u) / z], 1), z
best = None
for ox in (0, 8, 14):
    for oy in (20, 28):
        for oa in (-150, -138):
            t = np.array([36, 0, -112.0]) - (ox, oy, oa); y0 = np.arctan2(t[0], t[2]); p0 = np.arcsin(t[1] / np.linalg.norm(t))
            def e(v): q, z = proj(v); return np.r_[np.where((z > 2)[:, None], (q - Y) / 10, 50).ravel(), (v[5]) * 3, (np.log(v[6] / 1000)) * 1.0]
            s = least_squares(e, [ox, oy, oa, y0, p0, 0, 1000], loss="soft_l1", x_scale=[5, 5, 5, .1, .1, .1, 200], max_nfev=400)
            if best is None or s.cost < best[0]: best = (s.cost, s.x)
print("cout", best[0], "oeil", best[1][:3].round(2), "lacet, assiette, roulis", np.degrees(best[1][3:6]).round(2), "f", best[1][6].round(1)); q, z = proj(best[1]); print((q - Y).round(0).tolist())
v = best[1]; a = np.array([np.sin(v[3]) * np.cos(v[4]), np.sin(v[4]), np.cos(v[3]) * np.cos(v[4])]); print("cible", (v[:3] + 30 * a).round(2).tolist(), "champ (grand cote)", np.degrees(2 * np.arctan(H / 2 / v[6])).round(2))
