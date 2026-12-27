# ecarte les pieces selon leur vecteur « eclate » (pouces, repere H) : <entree.blend> <sortie.blend>
import sys
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente, bpy
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
for o in bpy.data.objects:
    if o.type == "MESH" and "eclate" in o: x, y, a = o["eclate"]; o.location = (o.location[0] + x * .0254, o.location[1] - a * .0254, o.location[2] + y * .0254)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=A[1])
