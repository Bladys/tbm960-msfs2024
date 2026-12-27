import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import pieces_train_bas as M
def bords(F):
    from collections import Counter
    c = Counter(tuple(sorted((int(t[i]), int(t[(i+1)%3])))) for t in F for i in range(3)); return sum(1 for v in c.values() if v != 2), [k for k, v in c.items() if v != 2][:8]
r0, d0, c0 = M._reduit, M._defroisse, M._coque
def r1(V, F, *a, **k):
    print("ESSAI avant reduit", len(F), bords(F)); v, f = r0(V, F, *a, **k); print("ESSAI apres reduit", len(f), bords(f)); return v, f
def d1(f, V, F, *a, **k):
    v, t = d0(f, V, F, *a, **k); print("ESSAI apres defroisse", len(t), bords(t)); A = np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]], v[t[:,2]]-v[t[:,0]]), axis=1)/2; k = np.argsort(A)[:6]; print("ESSAI aires", A[k], [v[t[i]].mean(0).round(3).tolist() for i in k]); L = np.linalg.norm(v[t]-np.roll(v[t],1,1),axis=2).min(1); k=np.argsort(L)[:6]; print("ESSAI aretes courtes", L[k], [v[t[i]].mean(0).round(3).tolist() for i in k]); return v, t
M._reduit, M._defroisse = r1, d1
o = M.mastic_genou(); me = o.data if hasattr(o, "data") else None
if me:
    from collections import Counter
    c = Counter(tuple(sorted((p.vertices[i], p.vertices[(i+1)%len(p.vertices)]))) for p in me.polygons for i in range(len(p.vertices))); q = [k for k, v in c.items() if v != 2]; print("ESSAI objet", len(me.polygons), len(q), [[tuple(round(x, 3) for x in me.vertices[i].co) for i in k] for k in q[:6]])
