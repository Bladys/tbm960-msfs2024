import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_haut"); sys.dont_write_bytecode = True
from projz import *
A, T = np.array(K.RELAIS_A, float), np.array(K.PEDALES_LOIN, float); d = (T - A) / np.linalg.norm(T - A)
for br in (-28, -20, -14, 0, 14, 28):
    M = K.etat(1, 0, br, 0)["BIELLE_RESSORT"]; a, u = M[:3, :3] @ A + M[:3, 3], M[:3, :3] @ d; q = a + u * (-93.12 - a[2]) / u[2]; print("braquage", br, "centre du tube a la paroi", q.round(3), "incl", u.round(3))
f = lambda P: " ".join("(%d,%d)" % (u, v) for u, v, _ in pz(P))
HA = [(-6.928, -15.15, -85.18), (-6.93, -15.2, -84.3), (-6.94, -15.7, -83.2), (-6.95, -16.5, -82.65), (-6.95, -18.0, -82.5), (-6.95, -19.0, -82.45), (-6.95, -19.5, -82.45), (-6.95, -20.0, -82.4), (-6.95, -20.5, -82.4), (-6.95, -21.0, -82.4), (-6.94, -21.78, -82.3)]
HB = [(-6.928, -14.0, -85.18), (-6.92, -14.02, -84.0), (-6.90, -14.35, -82.9), (-6.84, -15.3, -82.0), (-6.74, -16.7, -81.45), (-6.66, -18.1, -81.2), (-6.62, -19.3, -81.05), (-6.60, -20.6, -80.55), (-6.48, -21.4, -79.0)]
print("HA", f(HA)); print("HB", f(HB)); e2 = np.array([0, 1, 0]) - d[1] * d; e2 /= np.linalg.norm(e2); e1 = np.cross(d, e2); t = np.linspace(0, 2 * np.pi, 60)
for aa in (-78.6, -80, -81, -82, -83, -84, -85, -86):
    c = A + d * (aa - A[2]) / d[2]; q = pz(c + .58 * (np.cos(t)[:, None] * e1 + np.sin(t)[:, None] * e2)); i = q[:, 1].argmin(); j = q[:, 1].argmax(); print("tube a", aa, "haut (%d,%d) bas (%d,%d)" % (*q[i, :2], *q[j, :2]))
