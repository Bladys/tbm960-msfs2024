import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import bpy, bmesh, numpy as np
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
import cotes_train as K
K.DIR_LIAISON = dict(K.DIR_LIAISON, y=K.DIR_ARBRE['y'][0] + .15 - .427); K.DIR_V2 = dict(K.DIR_V2, y=K.DIR_ARBRE['y'][0] + .15 + 2.068, bras=4.80, angle=118.3)
import fonte as fd
import pieces_train_direction as D
def ouv(V, F):
    e = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, n = np.unique(e, axis=0, return_counts=True); return u[n != 2], n[n != 2]
brute = fd.maille; garde = {}
def espion(f, lo, hi, pas=.05):
    V, F = brute(f, lo, hi, pas); b, n = ouv(V, F); print("TROU brut", len(V), len(F), "aretes ouvertes", len(b), n[:5].tolist()); garde["f"] = f; return V, F
fd.maille = espion
import types
def coule2(f, lo, hi, nom, triangles=8000, fin=None, M=None, pas=.05, **k):
    V, F = fd.maille(f, lo, hi, pas); b, n = ouv(V, F); print("TROU apres aretes", len(b)); me = bpy.data.meshes.new("t"); me.from_pydata(V.tolist(), [], F.tolist()); ob = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new("d", "DECIMATE"); m.ratio = triangles / len(F); m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    def lit(me): V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); F = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", F); return V.reshape(-1, 3), F.reshape(-1, 3)
    V, F = lit(m2); b, n = ouv(V, F); print("TROU apres reduction", len(F), "ouvertes", len(b)); A = V[F]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1) / 2; le = np.linalg.norm(A - np.roll(A, 1, 1), axis=2); print("TROU faces d'aire < 1e-5 :", (ar < 1e-5).sum(), "arete mini", le.min()); i = np.argsort(ar)[:4]; print("TROU", np.round(A[i], 4).tolist(), ar[i])
    bm = bmesh.new(); bm.from_mesh(m2); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4); print("TROU apres degenerees", len(bm.faces), sum(1 for e in bm.edges if not e.is_manifold), [np.round(e.verts[0].co, 3).tolist() for e in bm.edges if not e.is_manifold][:4]); bmesh.ops.triangulate(bm, faces=bm.faces); print("TROU apres triangles", len(bm.faces), sum(1 for e in bm.edges if not e.is_manifold)); raise SystemExit
D.coule = coule2; D.levier_v()
