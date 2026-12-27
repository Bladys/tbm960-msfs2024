import sys, os; sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, A[0] + "/.."); sys.path.insert(0, A[0]); import bpy, numpy as np, collections
bpy.ops.wm.open_mainfile(filepath=A[1])
for n in ("ISSUE_PEAU", "ISSUE_POIGNEE_EXT", "ISSUE_CACHE", "ISSUE_GARNITURE"):
    m = bpy.data.objects[n].data; c = collections.Counter()
    for f in m.polygons: c[m.materials[f.material_index].name] += len(f.vertices) - 2
    print(n, dict(c))
import pieces_fus_vitrage as V
def tour(D):
    d = np.roll(D, -1, 0) - D; t = np.degrees(np.unwrap(np.arctan2(d[:, 1], d[:, 0]))); return np.abs(np.diff(np.r_[t, t[0] + 360 * np.sign(t[-1] - t[0])]))
for t, l in ((.022, 4.6), (.02, 4.2), (.05, 5.0), (.014, 4.8), (.012, 5.0), (.010, 5.0), (.008, 5.0), (.006, 5.0), (.010, 7.0)):
    q = V._ci(t, l); v = tour(q); print(t, l, len(q), "virage max", np.round(np.sort(v)[-6:], 1).tolist())
c = np.asarray(V.F.contour("issue")[1]); v = tour(c); print("contour", len(c), np.round(np.sort(v)[-10:], 1).tolist())
