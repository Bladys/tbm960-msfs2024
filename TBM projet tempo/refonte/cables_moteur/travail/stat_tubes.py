"""stat_tubes.py [PIECES] : pour chaque tube, cotes, sections, longueur, virage total, triangles ; pour trouver ou couper."""
import sys, numpy as np, atelier as AT
PI = set((sys.argv[1] if len(sys.argv) > 1 else "TRESSES,FAISCEAUX,FAISCEAUX_CLOISON,CONNECTEURS").split(",")); D, E = AT.tout(PI); tot = 0
for n, p in D.items():
    if n not in PI: continue
    T = {}; ids = np.array(AT.ids(p)); nf = np.array([len(f) - 2 for f in p.f])
    L = []
    for t in getattr(p, "tubes", []):
        P = np.asarray(t["P"], float); d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); u = d / np.maximum(l, 1e-9)[:, None]; a = np.degrees(np.arccos(np.clip((u[1:] * u[:-1]).sum(1), -1, 1))); tr = int(nf[ids == t["no"]].sum()); L.append((tr, t["qui"][0][:2], t["fin"], t["n"], len(P), l.sum(), a.sum(), float(np.max(t["r"])), P[0], P[-1]))
    L.sort(key=lambda q: -q[0]); s = sum(q[0] for q in L); tot += int(nf.sum()); print("== %s : %d triangles dont %d en %d tubes" % (n, nf.sum(), s, len(L)))
    for q in L[:60]: print("  %5d  %-28s %-14s %2d cotes %3d sections  long %5.1f  virage %4.0f  r %.3f  de (%.1f;%.1f;s%.1f) a (%.1f;%.1f;s%.1f)" % (q[0], "%s:%d" % q[1], q[2], q[3], q[4], q[5], q[6], q[7], q[8][0], q[8][1], -3.85 - q[8][2], q[9][0], q[9][1], -3.85 - q[9][2]))
print("total", tot)
