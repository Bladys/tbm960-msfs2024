"""maille.py -- a.blend sortie.npz motif : sommets (repere H, pouces), triangles et matieres des objets dont le nom repond au motif"""
import sys, re, bpy, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente
f, s, m = sys.argv[sys.argv.index("--") + 1:][:3]; bpy.ops.wm.open_mainfile(filepath=f); D = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not re.search(m, o.name): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = c @ M[:3, :3].T + M[:3, 3]; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); k = np.zeros(len(me.loop_triangles), int); me.loop_triangles.foreach_get("material_index", k)
    D[o.name + "|v"] = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; D[o.name + "|t"] = t.reshape(-1, 3); D[o.name + "|m"] = k; D[o.name + "|n"] = np.array([x.name if x else "" for x in me.materials])
np.savez(s, **D); print(len(D) // 4, "objets ->", s)
