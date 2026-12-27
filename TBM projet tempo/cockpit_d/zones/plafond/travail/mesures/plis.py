"""Quelles nappes de `coque` font les plis vus aux deux bouts du panneau superieur."""
import runpy, numpy as np, io, contextlib
b = io.StringIO()
with contextlib.redirect_stdout(b): J = runpy.run_path("../travail/mesures/jour.py", run_name="j")
z = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/nappes.npz", allow_pickle=True); C = []; NO = []
for f in z.files:
    if not f.endswith("_b_v"): continue
    i = f[:-4]; v = np.asarray(z[i + "_b_v"], float); q = np.asarray(z[i + "_b_q"], int)
    if len(q): t = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); C.append(v[t]); NO += [int(i)] * len(t)
C = np.concatenate(C); NO = np.array(NO); N = np.cross(C[:, 1] - C[:, 0], C[:, 2] - C[:, 0]); A = np.linalg.norm(N, axis=1) / 2; N /= np.maximum(2 * A, 1e-12)[:, None]; M = C.mean(1)
from PIL import Image
for nom, o, pts in (("b_g", (4, 22, -140), [(40, 208), (100, 205), (240, 525), (330, 565), (375, 586), (300, 440)]), ("b_d", (-4, 22, -140), [(870, 208), (800, 200), (640, 500), (600, 540), (560, 575), (660, 440)])):
    s = 1 if nom == "b_g" else -1; o = np.array(o, float); f = np.array((s * 10.5, 30.5, -133.0)) - o; f /= np.linalg.norm(f); d = np.cross(f, (0, 1.0, 0)); d /= np.linalg.norm(d); d = d if (d @ np.array([-1.0, 0, 0])) * f[2] > 0 or abs(f[2]) < .2 and (d @ np.array([0, 0, 1.0])) * f[0] > 0 else -d; u = np.cross(d, f); u = u if u[1] > 0 else -u; k = 450 / np.tan(np.radians(20))
    for x, y in pts:
        r = f + d * (x + .5 - 450) / k + u * (320 - y - .5) / k; r /= np.linalg.norm(r); e1, e2 = C[:, 1] - C[:, 0], C[:, 2] - C[:, 0]; h = np.cross(r, e2); de = (e1 * h).sum(1); ok = np.abs(de) > 1e-12; g = np.where(ok, 1 / np.where(ok, de, 1), 0); w = o - C[:, 0]; a = g * (w * h).sum(1); q = np.cross(w, e1); c = g * (q @ r); t = g * (e2 * q).sum(1); m = np.nonzero(ok & (a >= 0) & (c >= 0) & (a + c <= 1) & (t > .1))[0]
        if len(m): j = m[np.argmin(t[m])]; print(nom, (x, y), "nappe", NO[j], "H", np.round(o + r * t[j], 2), "triangle", np.round(C[j], 2).tolist())
