import sys, bpy
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); d = {}
for o in bpy.data.objects:
    if o.type == "MESH": d.setdefault((o.get("module", "?"), o.get("cote", "")), []).append(o.name + ("(cache)" if o.hide_render else ""))
for k in sorted(d): print(k, len(d[k]), " ".join(sorted(d[k])))
