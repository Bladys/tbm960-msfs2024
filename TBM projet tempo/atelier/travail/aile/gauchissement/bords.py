# aretes ouvertes d'une piece : position en pouces et dans le repere de la commande (mm)
import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import bpy, numpy as np, mouv_aile_gauchissement as K, pieces_aile_gauchissement as P
from collections import Counter
np.set_printoptions(precision=2, suppress=True)
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0])
for n in a[1:]:
    o = bpy.data.objects[n]; me = o.data; c = np.array([v.co for v in me.vertices]); B = np.array(o.matrix_world); c = c @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
    cle = [tuple(np.round(q, 4)) for q in c]; C = Counter()
    for p in me.polygons:
        v = [cle[i] for i in p.vertices]
        for i in range(len(v)): C[frozenset((v[i], v[(i + 1) % len(v)]))] += 1
    for e, k in C.items():
        if k == 1 or k > 2: q = np.array(sorted(e)); print(n, k, q[0], q[-1], "cmd", K.vers_cmd(q)[[0, -1]].round(1).tolist())
