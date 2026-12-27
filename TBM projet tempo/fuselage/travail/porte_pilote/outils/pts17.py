import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
import pieces_fus_porte_pilote as Q
R = Q.trous_(); print(R["anneau"].round(3)); M = Q.sur_porte(Q.f_bas, 27.45, -3.4); print("decalage", (R["anneau"][:3, 3] - M[:3, 3]).round(3), R["anneau"][:3, 2] @ (R["anneau"][:3, 3] - M[:3, 3]))
for n in Q.MV.PENES: M = R[n]; print(n, np.linalg.det(M).round(3))
A = R["anneau"]
for r in (.0, .5, .9, 1.0, 1.2, 1.375, 1.5, 1.7):
    z = np.arange(-.9, .6, .02); v = []
    for t in range(0, 360, 30):
        P = (A @ [r * np.cos(np.radians(t)), r * np.sin(np.radians(t)), 0, 1])[:3] + z[:, None] * A[:3, 2]; f = Q.f_bas(P); k = np.where(f < 0)[0]; v.append(z[k.max()] if len(k) else -9)
    print("r %.2f : surface de garniture z" % r, " ".join("%+.2f" % x for x in v))
