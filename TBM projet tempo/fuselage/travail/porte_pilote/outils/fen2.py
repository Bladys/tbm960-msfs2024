import io, contextlib, sys
from pts25 import *
print("relief pret"); Q.fente_air = lambda P, q, *k: np.full(len(P), 9.0)
C980 = np.array([-9.5, 13.6, -194.1])
def tape(px, cam="980", f=None, t0=30, t1=110):
    """premier point de la garniture claire sur le rayon du pixel"""
    o, v = ray2(cam, px); o, v = np.asarray(o, float).ravel(), np.asarray(v, float).ravel(); v = v / np.linalg.norm(v); t = np.arange(t0, t1, .02); P = o + t[:, None] * v; k = (P[:, 0] > 15.3) & (P[:, 0] < 25.9) & (P[:, 1] > 4) & (P[:, 1] < 28.7) & (P[:, 2] > -146.5) & (P[:, 2] < -113.5); P = P[k]; d = (f or Q.f_haut)(P); i = np.nonzero(d <= 0)[0]
    return P[i[0]] if len(i) else np.full(3, np.nan)
if __name__ == "__main__":
    for px in ((520, 527), (519.5, 534), (518, 545), (516, 556), (513, 566), (509.5, 577), (506, 586), (503.5, 593)):
        P = tape(px); r = REL(P[None])[:, 0]; print(px, np.round(P, 2), "w %.2f d %.2f e %.2f pw %.2f wi %.2f" % (r[4], r[2], r[3], r[9], r[12]))
