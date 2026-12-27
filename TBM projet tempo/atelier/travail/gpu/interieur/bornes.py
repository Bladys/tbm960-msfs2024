import sys
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for o in bpy.data.objects:
    if o.type == "MESH" and any(o.name.startswith(n) for n in A[1].split(",")):
        c = np.empty(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3) * 1000; q = np.stack([c[:, 1], c[:, 2], c[:, 0]], 1)
        print("%-24s s %.1f..%.1f  z %.1f..%.1f  lat %.1f..%.1f  %s" % (o.name, *np.c_[q.min(0), q.max(0)].ravel(), o.get("os")))
