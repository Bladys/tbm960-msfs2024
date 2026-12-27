import bpy, sys, collections
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); C=collections.Counter()
for o in bpy.data.objects:
    if o.type=="MESH":
        o.data.calc_loop_triangles(); C[o.name]+=len(o.data.loop_triangles)
for n in sorted(C):
    if any(n.startswith(k) for k in ("BATI","SILENT","RUBANS","TIGE","TIRANT","FERRURE_TIRANT","CROCHET","PORTE_","VIS_PORTE","PALETTE","CADRE_PORTES","JOINT_ROUGE")): print("TRI", n, C[n])
