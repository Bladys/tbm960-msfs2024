import sys; sys.dont_write_bytecode = True
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, bpy, numpy as np, cotes_aile as G
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); D = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("MVOLET_") or o.get("cote") == "d": continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); k = min("ICE", key=lambda k: abs(float(np.median(c[:, 0])) - G.RAILS[k].x)); D[o.name[7:]] = np.array([G.RAILS[k].sht(x) for x in c]); D[o.name[7:] + "__t"] = t.reshape(-1, 3)
np.savez(A[1], **D); print("EXPORT", len(D) // 2)
