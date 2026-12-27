"""mesure la fiche du modele fourni : materiaux rouges, vis, reperes ; lecture seule"""
import sys
sys.dont_write_bytecode = True; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente
import bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for o in sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name):
    m = [s.material.name if s.material else "-" for s in o.material_slots]; c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); P = c.reshape(-1, 3); M = np.array(o.matrix_world); P = P @ M[:3, :3].T + M[:3, 3]
    if len(A) > 1 and not any(k.lower() in (o.name + " " + " ".join(m)).lower() for k in A[1:]): continue
    print("%-34s %5d faces  x %.4f %.4f  y %.4f %.4f  z %.4f %.4f  %s" % (o.name, len(o.data.polygons), P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(), P[:, 2].min(), P[:, 2].max(), ",".join(m)[:60]))
