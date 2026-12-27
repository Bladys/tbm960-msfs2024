"""Vanne carree : plan, bords et reperes sur huit vues ; puis axe des tubes parallele au petit cote de la plaque."""
from tri6 import *
from scipy.spatial.transform import Rotation as Ro
P6b = {v: dict(d) for v, d in P6.items()}
NO = ["A", "B", "C", "anneau", "v1", "v2", "v3", "conn"]; Z = {"A": 1.67, "B": 1.67, "C": 1.67, "anneau": 1.69, "v1": 1.82, "v2": 1.82, "v3": 1.82, "conn": 1.72}
def rep(x): M = PA._q1().copy(); D = np.eye(4); D[:3, :3] = Ro.from_rotvec(x[3:6]).as_matrix(); D[:3, 3] = x[:3]; return M @ D
def c_(x): return {"A": x[[6, 8]], "B": x[[7, 8]], "C": x[[7, 9]], "anneau": x[10:12], "v1": x[12:14], "v2": x[14:16], "v3": x[16:18], "conn": x[18:20]}
X0 = np.r_[np.zeros(6), -2.265, .895, -1.39, 3.77, -.61, .25, -.55, -1.05, .43, 1.05, -1.81, .93, -.72, 2.67]
def f(x, det=False, sans=()):
    M = rep(x); c = c_(x); r = []; K = []
    for v, d in P6b.items():
        if v in sans: continue
        for n, q in d.items():
            if n in c: r.append((pix(v, H2S(PA._l(M, *c[n], Z[n])[None]))[0][0] - q) / 65); K.append((v, n))
    r = np.array(r); return (r, K, M, c) if det else np.r_[r.ravel(), .01 * x[:3], .03 * x[3:6], .01 * (x[6:] - X0[6:])]
if __name__ == "__main__":
    for sans in ((), ("873",), ("865g",), ("873", "854"), ("846", "876")):
        s = least_squares(lambda x: f(x, False, sans), X0, loss="soft_l1", f_scale=.04); r, K, M, c = f(s.x, True, sans); e = np.linalg.norm(r, axis=1)
        print("sans", sans, "deplace", np.round(s.x[:3], 2), "tourne", np.round(np.degrees(s.x[3:6]), 1), "plaque", np.round(s.x[6:10], 2), "anneau", np.round(s.x[10:12], 2), "restes %.3f max %.3f" % (e.mean(), e.max()), "C1", np.round(H2S(M[:3, 3][None])[0], 2), "x", np.round(M[:3, 0], 3), "z", np.round(M[:3, 2], 3))
    s = least_squares(f, X0, loss="soft_l1", f_scale=.04); r, K, M, c = f(s.x, True); print({k: np.round(v, 2).tolist() for k, v in c.items()}); np.save("m1.npy", M)
    for v in P6b: print(v, [(n, np.round(q, 2).tolist()) for q, (w, n) in zip(r, K) if w == v])
