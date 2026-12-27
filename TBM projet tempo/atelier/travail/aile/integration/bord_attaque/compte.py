import bpy, sys
a=sys.argv[sys.argv.index("--")+1:]
for f in a:
    bpy.ops.wm.open_mainfile(filepath=f)
    L=[]
    for o in bpy.data.objects:
        if o.type!="MESH": continue
        n=sum(len(p.vertices)-2 for p in o.data.polygons); L.append((n,o.name,o.get("cote",""),o.get("ouvert",0)))
    L.sort(reverse=True); print("TOTAL",f,sum(l[0] for l in L)); print("  ".join("%s%s %d"%(n,"("+c+")" if c else "",t) for t,n,c,o in L))
