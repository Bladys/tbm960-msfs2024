import bpy, sys, collections
for f in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.open_mainfile(filepath=f); print("##",f)
    for o in sorted(bpy.data.objects,key=lambda o:o.name):
        if o.type=="MESH" and ("PP_" in o.name or "PILOTE" in o.name or "CABINE" in o.name or "VITRE" in o.name or "PORTE" in o.name): print("  ",o.name,len(o.data.polygons),[m.name for m in o.data.materials if m][:5],o.parent.name if o.parent else "",len(o.modifiers), o.hide_render)
    M=collections.Counter()
    for m in bpy.data.materials:
        if m.use_nodes: print("  mat",m.name,[ (n.type,n.image.filepath if n.image else "") for n in m.node_tree.nodes if n.type=="TEX_IMAGE"][:4])
