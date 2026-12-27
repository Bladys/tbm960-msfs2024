# cherche les aretes de bord de SAUMON_WINGLET qui ne suivent pas son contour
import sys, os; CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"; sys.path[:0] = [CO, FD]
import numpy as np, bpy, collections
import tolerie as T, pieces_aile_saumon as S
o = S.winglet(); me = o.data; V = np.array([v.co[:] for v in me.vertices]) / .0254; V = np.c_[V[:, 0], V[:, 2], -V[:, 1]]; E = collections.Counter()
for p in me.polygons:
    v = list(p.vertices)
    for a, b in zip(v, v[1:] + v[:1]): E[(min(a, b), max(a, b))] += 1
B = [e for e, n in E.items() if n == 1]; print("triangles", sum(len(p.vertices) - 2 for p in me.polygons), "aretes de bord", len(B), "aretes a plus de deux faces", sum(n > 2 for n in E.values()))
L = np.array([np.linalg.norm(V[a] - V[b]) for a, b in B]); M = np.array([(V[a] + V[b]) / 2 for a, b in B]); f = (M[:, 2] < -176.0) & (M[:, 0] > 240.2) & (M[:, 0] < 243); print([(M[i].round(2).tolist(), round(float(L[i]), 3)) for i in np.nonzero(f)[0]][:20])
C = S.uvq(S.contour_winglet()); Q = S.pt(S.uvq(C)[:, 0], S.uvq(C)[:, 1]) if False else S.pt(S.contour_winglet()[:, 0], S.contour_winglet()[:, 1])
A, D = Q, np.roll(Q, -1, 0)
def dist(p): d = D - A; t = np.clip(((p - A) * d).sum(1) / np.maximum((d * d).sum(1), 1e-12), 0, 1); return np.linalg.norm(A + t[:, None] * d - p, axis=1).min()
loin = [(V[a].round(2).tolist(), round(dist(V[a]), 3)) for a in {i for e in B for i in e} if dist(V[a]) > .07]; print("points de bord a plus de .07 in du contour :", loin[:12])
