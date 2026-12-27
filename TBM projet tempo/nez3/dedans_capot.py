"""Pieces du compartiment qui sortent de la peau du capot ou s'en approchent trop. b.sh 200 --python dedans_capot.py -- <moteur0.blend> [marge .20] src=<dossier src>"""
import sys, os
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, next(a[4:] for a in A if a.startswith("src=")))
import bpy, numpy as np
A = [a for a in A if not a.startswith("src=")]; bpy.ops.wm.open_mainfile(filepath=A[0]); MARGE = float(A[1]) if len(A) > 1 else .20
import pieces_capot as PC
from pieces_capot import A_S
SS = np.arange(5.0, 73.4, .25); C = {round(float(s), 2): PC.demi(float(s)) for s in SS}
def ecart(x, y, s):
    """distance signee a la peau (positive dedans), section par section"""
    d = C[round(round(float(s) * 4) / 4, 2)]; P = np.vstack([d, (d * [-1, 1])[1:-1][::-1]]); Q = np.roll(P, -1, 0); out = np.empty(len(x)); D = Q - P; L2 = (D ** 2).sum(1) + 1e-12
    for i, p in enumerate(np.stack([x, y], 1)):
        t = np.clip(((p - P) * D).sum(1) / L2, 0, 1); r = np.linalg.norm(p - (P + t[:, None] * D), axis=1).min(); k = (P[:, 1] > p[1]) != (Q[:, 1] > p[1]); xi = P[k, 0] + (p[1] - P[k, 1]) * D[k, 0] / D[k, 1]; out[i] = r if (xi > p[0]).sum() % 2 else -r
    return out
for o in sorted(bpy.data.objects, key=lambda q: q.name):
    if o.type != "MESH" or o.get("groupe") == "CAPOT": continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3) / .0254; x, y, a = c[:, 0], c[:, 2], -c[:, 1]; s = A_S - a; m = (s > 6) & (s < 73) & ((np.abs(x) > 12) | (y < -14) | (y > 9)); x, y, s = x[m], y[m], s[m]
    if not len(x): continue
    if len(x) > 1500: k = np.linspace(0, len(x) - 1, 1500).astype(int); x, y, s = x[k], y[k], s[k]
    d = np.empty(len(x)); g = np.round(s * 4) / 4
    for v in np.unique(g): i = g == v; d[i] = ecart(x[i], y[i], v)
    j = int(d.argmin())
    if d[j] < .14 + MARGE: print("PEAU %-24s jeu a la paroi interieure %.2f in en (%.1f, %.1f, s %.1f)" % (o.name, d[j] - .14, x[j], y[j], s[j]), flush=True)
