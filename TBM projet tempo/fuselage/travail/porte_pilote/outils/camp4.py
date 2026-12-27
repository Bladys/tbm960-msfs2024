"""camera de la photo de presse, calee sur le levier (contour de la lame), l'arc HOLD, le bouton et la fente d'air"""
from camp1 import *
CONT = np.array([(183.5, 805), (190, 838), (205, 852), (222, 857.5), (245, 851), (262, 838), (280, 815), (310, 755), (340, 690), (377, 623), (412, 560), (200, 760), (250, 668), (300, 580), (547, 272), (540, 306), (527, 340), (506, 240), (526, 236), (542, 250), (548, 264), (447.5, 335), (400, 412), (350, 492), (532, 330), (500, 392), (460, 470), (427, 527), (392, 602)], float)
def lame(th, xf, L=5.98, r1=.66, r2=.53):
    c = lambda t, r, cx: (cx + r * np.cos(t), r * np.sin(t)); a = math.acos((r1 - r2) / L); t1 = np.linspace(a, 2 * math.pi - a, 60); t2 = np.linspace(-a, a, 60); x1, y1 = c(t1, r1, 0); x2, y2 = c(t2, r2, L); l = np.linspace(0, 1, 60)[1:-1]
    P = np.r_[np.c_[x1, y1], np.c_[x1[-1] + (x2[0] - x1[-1]) * l, y1[-1] + (y2[0] - y1[-1]) * l], np.c_[x2, y2], np.c_[x2[-1] + (x1[0] - x2[-1]) * l, y2[-1] + (y1[0] - y2[-1]) * l]]; ct, st = math.cos(th), math.sin(th)
    return np.stack([np.full(len(P), xf), 5.93 + P[:, 0] * st + P[:, 1] * ct, -132.72 + P[:, 0] * ct - P[:, 1] * st], 1)
IDX = [0, 1, 2, 3, 4, 5, 9, 10, 11]
def res(v, det=False):
    q = proj(v[:7], X[IDX]) + v[9:11]; r = ((q - U[IDX]) / S[IDX][:, None]).ravel(); C = proj(v[:7], lame(v[7], v[8])) + v[9:11]; d = np.concatenate([C, C[:1]]); a, b = d[:-1], d[1:]; e = b - a; t = np.clip(((CONT[:, None] - a) * e).sum(2) / np.maximum((e * e).sum(1), 1e-9), 0, 1); D = np.linalg.norm(CONT[:, None] - a - t[:, :, None] * e, axis=2).min(1)
    if det: return q, D
    return np.r_[r, D / 1.5, (v[8] - 22.5) / .6, v[9] / 150, v[10] / 150]
if __name__ == "__main__":
    best = None; R0 = np.array([[0, 0, 1.0], [0, -1, 0], [1, 0, 0]])
    for pos in ((12, 5, -142), (15, 4, -140), (8, 4, -146), (14, 8, -142)):
        for roul in (-25, 0, 25):
            for th in (.3, .8):
                z = np.array([23.2, 7.5, -128.0]) - pos; z /= np.linalg.norm(z); x = np.cross(z, [0, 1.0, 0]); x /= np.linalg.norm(x); R = np.stack([x, np.cross(z, x), z]); R = Ro.from_euler("z", roul, degrees=True).as_matrix() @ R
                v0 = np.r_[pos, Ro.from_matrix(R).as_rotvec(), 1200.0, th, 22.5, 0, 0]
                try: o = least_squares(res, v0, loss="soft_l1", x_scale=[1, 1, 1, .05, .05, .05, 100, .1, .1, 50, 50], max_nfev=400)
                except Exception: continue
                if best is None or o.cost < best.cost: best = o; print(pos, roul, th, "cout %.1f" % o.cost, flush=True)
    v = best.x; print("pos", v[:3].round(2), "f %.0f" % v[6], "levier %.1f deg" % (v[7] / RAD), "x lame %.2f" % v[8], "point principal", v[9:11].round(0)); q, D = res(v, True)
    for i, a in zip(IDX, q): print("   %-14s ecart %5.1f %5.1f" % (PTS[i][0], *(a - U[i])))
    print("contour", D.round(1).tolist()); np.save("camp4.npy", v)
