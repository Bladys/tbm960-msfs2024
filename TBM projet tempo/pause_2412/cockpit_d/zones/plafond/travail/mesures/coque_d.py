"""Lieu des croisements avec `coque`, en mm dans le repere local de chaque piece encastree."""
import runpy, numpy as np, io, contextlib
b = io.StringIO()
with contextlib.redirect_stdout(b): Q = runpy.run_path("../travail/mesures/coque_c.py", run_name="__main__")
import voute as VO
S, M, croise, bouge, W, T, ori = [Q[k] for k in ("S", "M", "croise", "bouge", "W", "T", "ori")]
for i in (9, 10, 12, 14, 19, 25, 26, 28, 32, 33):
    t = T[ori == i]; p = W[np.unique(t)] / 25.4; print("nappe", i, len(t), "tris ; boite", p.min(0).round(2), p.max(0).round(2))
def bord(nom, n, k):
    p = VO.PLACES[k]; R = np.linalg.inv(VO.M_plafond(p["x"], p["a"])); L = lambda P: (np.c_[P / 25.4, np.ones(len(P))] @ R.T)[:, :3]
    t = np.unique(T[ori == n]); q = L(W[t]); print(nom, "nappe", n, "local : z", q[:, 2].min().round(2), q[:, 2].max().round(2)); r = np.hypot(q[:, 0], q[:, 1]); 
    for z0 in sorted(set(q[:, 2].round(1)))[:14]: s = np.abs(q[:, 2] - z0) < .06; print("   z %.1f : rayon %.2f a %.2f (%d points) ; x max %.2f y max %.2f" % (z0, r[s].min(), r[s].max(), s.sum(), np.abs(q[s, 0]).max(), np.abs(q[s, 1]).max()))
    v = L(S[nom][0]); r = np.hypot(v[:, 0], v[:, 1]); print("   ma piece :"); 
    for z0 in sorted(set(v[:, 2].round(1)))[:16]: s = np.abs(v[:, 2] - z0) < .06; print("   z %.1f : rayon %.2f a %.2f ; x max %.2f y max %.2f" % (z0, r[s].min(), r[s].max(), np.abs(v[s, 0]).max(), np.abs(v[s, 1]).max()))
bord("SUP_030_01_FIXE", 10, "SUP_030_G"); bord("SUP_028_FIXE", 12, "SUP_028"); bord("SUP_035_FIXE", 14, "SUP_035")
