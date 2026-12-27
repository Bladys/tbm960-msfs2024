# marche et jour entre la peau de l'aile et le karman du fuselage, mesurés au rayon : raccord.py <ens.blend> <avion.blend>
import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); aile = [o for o in bpy.context.scene.objects if o.type == "MESH" and "os" in o and o.name.startswith("AILE_")]
with bpy.data.libraries.load(A[1], link=False) as (s, d): d.objects = list(s.objects)
fus = []
for o in d.objects:
    if o and o.type == "MESH" and not o.hide_render: bpy.context.scene.collection.objects.link(o); fus.append(o)
bpy.context.view_layer.update()
def arbre(L, sx=1):
    P, F, n, N = [], [], 0, []
    for o in L:
        v = np.empty(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); M = np.array(o.matrix_world); v = (v @ M[:3, :3].T + M[:3, 3]) / .0254; P.append(np.stack([sx * v[:, 0], v[:, 2], -v[:, 1]], 1)); o.data.calc_loop_triangles()
        for t in o.data.loop_triangles: F.append([n + i for i in t.vertices]); N.append(o.name)
        n += len(v)
    return BVHTree.FromPolygons([Vector(p) for p in np.vstack(P)], F), N
Tf = arbre(fus)
for cote, sx in (("g", 1), ("d", -1)):
    Ta = arbre([o for o in aile if o.get("cote", "") in ("", cote)], sx)
    for face, y0, dy in (("dessus", 25.0, -1), ("dessous", -60.0, 1)):
        R = []
        for a in np.arange(-132.0, -186.0, -1.5):
            X = np.arange(27.0, 33.0, .02); Y, W = [], []
            for x in X:
                o = Vector((sx * x, y0, a)); d_ = Vector((0, dy, 0)); hf = Tf[0].ray_cast(o, d_); ha = Ta[0].ray_cast(o, d_); f = hf[3] if hf[0] is not None else 1e9; w = ha[3] if ha[0] is not None else 1e9
                Y.append(y0 + dy * min(f, w) if min(f, w) < 1e8 else np.nan); W.append(0 if min(f, w) > 1e8 else 1 if f < w else 2)
            Y, W = np.array(Y), np.array(W); k = np.nonzero(W == 1)[0]
            if not len(k) or not (W == 2).any(): continue
            j = k[-1]; m = np.nonzero(W[j:] == 2)[0]
            if not len(m) or j < 20 or j + m[0] + 20 >= len(X): continue
            j2 = j + m[0]; pf = np.polyfit(X[j - 18:j - 3], Y[j - 18:j - 3], 1); pa = np.polyfit(X[j2 + 8:j2 + 23], Y[j2 + 8:j2 + 23], 1); xm = X[j]; R.append((a, xm, (np.polyval(pa, xm) - np.polyval(pf, xm)) * (-dy), X[j2] - X[j], np.nanmax(np.abs(Y[j - 3:j2 + 8] - np.interp(X[j - 3:j2 + 8], [X[j - 4], X[j2 + 9]], [Y[j - 4], Y[j2 + 9]])))))
        if not R: print("RACCORD", cote, face, "aucune coupe"); continue
        R = np.array(R); R = R[R[:, 0] > -174] if face == "dessous" else R; print("RACCORD %s %-7s %d coupes, x du joint %.2f a %.2f ; marche aile - karman : mediane %+.3f, extremes %+.3f (a %.1f) et %+.3f (a %.1f) ; saut sans matiere %.2f au plus ; creux local %.3f au plus (a %.1f)" % (cote, face, len(R), R[:, 1].min(), R[:, 1].max(), np.median(R[:, 2]), R[:, 2].min(), R[R[:, 2].argmin(), 0], R[:, 2].max(), R[R[:, 2].argmax(), 0], R[:, 3].max(), R[:, 4].max(), R[R[:, 4].argmax(), 0]))
