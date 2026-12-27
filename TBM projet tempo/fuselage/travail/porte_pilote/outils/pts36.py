import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *
for n, s, e, dz in (("cordon porte", 110.42, -1.05, .16), ("vis ovale", 110.62, -1.66, 0), ("tige", 116.44, -1.28, .15), ("piece claire", 4.87, -.61, 0)): print(n, K.point(au([s], e)[0], float(Q.d_bride(s)) - dz)[0].round(3), "d_bride", round(float(Q.d_bride(s)), 2))
# anneau : aspect de l'ellipse dans t980 selon la normale
M0 = Q._REP.get("anneau") if False else None
c = [(23.0, -1.6, -140.4)]
from pieces_fus_porte_pilote import *
P0 = sur_porte(f_bas, 27.45, -3.40)
for sn in (31.5, 30.0, 29.0, 28.0, 27.0, 26.0, 25.0):
    n = sur_porte(f_bas, sn, -3.40)[:3, 2]; M = X.repere(P0[:3, 3], n, P0[:3, 0]); a = np.linspace(0, 2 * np.pi, 73)[:-1]; E = p980(P0[:3, 3] + 1.375 * (np.cos(a)[:, None] * M[:3, 0] + np.sin(a)[:, None] * M[:3, 1])); E -= E.mean(0); u, sv, vt = np.linalg.svd(E, full_matrices=False); ax = 2 * sv / np.sqrt(36); print("normale prise a s", sn, "n", n.round(2), "axes", ax.round(0), "angle du grand axe %.0f" % np.degrees(np.arctan2(vt[0, 1], vt[0, 0])))
