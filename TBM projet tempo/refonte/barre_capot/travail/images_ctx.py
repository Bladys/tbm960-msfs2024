import bpy, sys, os
A=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.open_mainfile(filepath=A[0]); av=set(bpy.data.images)
with bpy.data.libraries.load(A[1], link=False) as (a,b): b.objects=a.objects
for i in bpy.data.images: print("IMG", "essai" if i in av else "CONTEXTE", i.name, i.filepath)
for m in bpy.data.materials: print("MAT", m.name, [n.image.name for n in m.node_tree.nodes if n.type=="TEX_IMAGE" and n.image] if m.node_tree else None)
for n in ("BATI_MOTEUR","CONDUITS","VANNES_PRELEVEMENT"):
    for o in bpy.data.objects:
        if o.name.startswith(n): print("OBJ", o.name, [m.name for m in o.data.materials])
