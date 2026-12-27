import sys, os
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import numpy as np, lignes as LI
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
PC = LI.PC; A = LI.A; np.set_printoptions(precision=3, suppress=True, linewidth=170)
AV = np.array([(104.2,247.5),(115,257.5),(126.7,270.8),(138.3,288.3),(148.3,307.5),(155.8,328.3),(160.8,351.7),(164.2,376.7),(165,396.7),(164.7,420),(164.7,458.3),(164,467.5),(162.5,486.7),(159.2,506.7),(154.2,523.3),(148.3,538.3),(141.7,548.3)])
AR = np.array([(430.8,185),(446.7,191.7),(463.3,201.7),(480,215),(495,233.3),(508.3,255),(518.3,278.3),(525,303.3),(528.3,328.3),(530,355),(529.2,393.3),(526.7,418.3),(525,435),(523.3,448.3),(518.3,466.7),(511.7,478.3),(503.3,488.3),(493.3,496.7)])
PTS = [((103.5,248.5), (3.365, None, 31.9)), ((75,241), (-3.365, None, 31.9)), ((431.5,184.5), (3.365, None, 69.3)), ((164.5,466.5), (None, -6.12, 31.36)), ((525,435.5), (None, -7.28, 69.3))]
def P3(q):
    x, y, s = q
    if y is None: return PC.pt(s, PC.abscisse(s, x=abs(x)), 1 if x > 0 else -1)
    return PC.pt(s, PC.abscisse(s, y=y), 1)
X3 = np.array([P3(q) for _, q in PTS]); x2 = np.array([p for p, _ in PTS])
def anneau(s, ys=None):
    d = np.asarray(PC.demi(s)); return np.c_[d, np.full(len(d), A(s))]
def dense(C, n=400):
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; u = np.linspace(0, L[-1], n); return np.stack([np.interp(u, L, C[:, i]) for i in range(3)], 1)
RAV = dense(anneau(31.4)); RAV[:, 2] = A(31.54 + .03 * np.clip(RAV[:, 1], -12, 15)); RAR = dense(anneau(69.3))
def proj(q, X, k=(1, 1, 1)):
    X = np.asarray(X, float).copy(); a0 = A(31.5); X[:, 2] = a0 + (X[:, 2] - a0) * k[0]; X[:, 1] = X[:, 1] * k[1]; X[:, 0] = X[:, 0] * k[2]
    f = np.exp(q[0]); Xc = Rot.from_rotvec(q[1:4]).as_matrix() @ X.T + np.array([q[4], q[5], np.exp(q[6])])[:, None] * 1.0; return np.stack([q[7] + f * Xc[0] / Xc[2], q[8] + f * Xc[1] / Xc[2]], 1)
def ecart(P, C):
    """distance de chaque point P a la polyligne C."""
    a, b = C[:-1], C[1:]; d = b - a; l = (d ** 2).sum(1) + 1e-12; t = np.clip(((P[:, None] - a) * d).sum(2) / l, 0, 1); v = P[:, None] - (a + t[..., None] * d); r = np.linalg.norm(v, axis=2); j = r.argmin(1); return v[np.arange(len(P)), j]
def res(p, k=None, libre=()):
    q = p[:9]; kk = [1, 1, 1]
    for i, n in enumerate(libre): kk[n] = p[9 + i]
    if k is not None: kk = k
    r = [1.5 * (proj(q, X3, kk) - x2).ravel(), ecart(AV, proj(q, RAV, kk)).ravel(), ecart(AR, proj(q, RAR, kk)).ravel()]; return np.concatenate(r)
def cale(libre=(), k=None):
    best = None
    for f in (600, 1200, 2500, 6000):
        for yaw in (-50, -65, -35):
            for tx in (0,):
                # camera : devant et a gauche, un peu au-dessus. axes image : x droite, y bas, z avant
                z = np.array([-np.sin(np.radians(-yaw)), -.15, -np.cos(np.radians(-yaw))]); z = np.array([-np.cos(np.radians(90 + yaw)), -.15, -np.sin(np.radians(90 + yaw))]); z /= np.linalg.norm(z); x = np.cross(z, [0, 1, 0]); x = -x / np.linalg.norm(x) * -1; y = np.cross(z, x); R = np.stack([x, y, z]); c = np.array([12.0, 0, -52]); dist = f / 8.5; t = -R @ c + np.array([0, 0, dist])
                q0 = np.r_[np.log(f), Rot.from_matrix(R).as_rotvec(), t[0], t[1], np.log(max(t[2], 1)), 300, 330]; p0 = np.r_[q0, [1.0] * len(libre)]
                try: s = least_squares(res, p0, args=(k, libre), loss="soft_l1", f_scale=2.0, max_nfev=400, x_scale=np.r_[.1, .05, .05, .05, 1, 1, .1, 20, 20, [.05] * len(libre)])
                except Exception as e: continue
                if best is None or s.cost < best.cost: best = s
    return best
if __name__ == "__main__":
    for libre in ((), (0,), (0, 1), (0, 1, 2)):
        s = cale(libre); r = res(s.x, None, libre); n = len(r) // 2; e = np.linalg.norm(r.reshape(-1, 2), axis=1); print("libre", libre, "cout %.2f rms %.2f px" % (s.cost, np.sqrt((e ** 2).mean())), "f %.0f centre (%.0f, %.0f) dist %.0f" % (np.exp(s.x[0]), s.x[7], s.x[8], np.exp(s.x[6])), "echelles", s.x[9:])
        print("   points", e[:5] / 1.5, "avant", e[5:5 + len(AV)].round(1), "arriere", e[5 + len(AV):].round(1))
        np.save(os.path.join(D, "cam_%d.npy" % len(libre)), s.x)
