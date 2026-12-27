"""isole_cm.py <projet fini.blend> <sortie.blend> <PIECE1,PIECE2> : ne garde que ces pieces (nom exact), pour les poser dans un contexte sans doublon"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; L = set(a[2].split(",")); bpy.ops.wm.open_mainfile(filepath=a[0]); b = lambda n: n.split(".")[0]; V = sorted(b(o.name) for o in bpy.data.objects if o.type == "MESH")
print("avant", len(V), "hors liste", [n for n in V if n not in L][:80]); print("absentes", sorted(L - set(V)))
for o in list(bpy.data.objects):
    if o.type == "MESH" and b(o.name) not in L:
        for k in o.children: m = k.matrix_world.copy(); k.parent = None; k.matrix_world = m
        bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=a[1], copy=True); print("gardees", sum(o.type == "MESH" for o in bpy.data.objects))
