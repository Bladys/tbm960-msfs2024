"""Ou se trouve la petite fente magenta au bord haut avant du coffret des disjoncteurs."""
import runpy, sys, numpy as np, math
sys.argv = ["jp"]; Q = runpy.run_path("../travail/mesures/jour_pieces.py", run_name="q"); S, TR, CL = Q["S"], Q["TR"], Q["CL"]
NOM = []; 
import itertools
z = Q["J"]["z"]; 
for f in z.files:
    if f.endswith("_b_v"):
        q = np.asarray(z[f[:-4] + "_b_q"], int)
        if len(q): NOM += ["nappe " + f[:-4]] * (2 * len(q))
for n, (V, K) in S.items(): NOM += [n] * len(K)
assert len(NOM) == len(TR), (len(NOM), len(TR)); NOM = np.array(NOM); g = (TR[:, :, 0].min(1) < -20.5) & (TR[:, :, 1].min(1) < 5) & (TR[:, :, 1].max(1) > -3) & (TR[:, :, 2].min(1) < -112) & (TR[:, :, 2].max(1) > -121); TR, NOM = TR[g], NOM[g]; print(len(TR), 'triangles'); N = np.cross(TR[:, 1] - TR[:, 0], TR[:, 2] - TR[:, 0])
def tir(o, d):
    """Premier triangle de face touche par le rayon."""
    e1, e2 = TR[:, 1] - TR[:, 0], TR[:, 2] - TR[:, 0]; p = np.cross(d, e2); det = (e1 * p).sum(1); ok = det > 1e-12; t0 = o - TR[:, 0]; u = np.where(ok, (t0 * p).sum(1) / np.where(ok, det, 1), -1); q = np.cross(t0, e1); v = np.where(ok, (q @ d) / np.where(ok, det, 1), -1); t = np.where(ok, (e2 * q).sum(1) / np.where(ok, det, 1), -1); m = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > .01)
    if not m.any(): return None
    i = np.nonzero(m)[0][t[m].argmin()]; return NOM[i], o + d * t[i], t[i]
o = np.array([11.4, 25.2, -135.0])
# balaye un quadrillage de points visant le haut avant du coffret
H = []
for x in np.arange(-24.2, -21.9, .02):
    for a in np.arange(-116.4, -114.9, .02):
        d = np.array([x, .9, a]) - o; d /= np.linalg.norm(d); r = tir(o, d)
        if r is None: H.append((x, a))
H = np.array(H); print(len(H), "rayons sans rien ; par le plan y = 0,9 : x", H.min(0) if len(H) else "", H.max(0) if len(H) else "")
if len(H):
    c = H.mean(0); print("centre", c)
    for dx, da in ((0, 0), (.06, 0), (-.06, 0), (.12, 0), (-.12, 0), (0, .06), (0, -.06), (0, .12), (0, -.12)):
        d = np.array([c[0] + dx, .9, c[1] + da]) - o; d /= np.linalg.norm(d); r = tir(o, d); print((dx, da), None if r is None else (r[0], np.round(r[1], 3)))
