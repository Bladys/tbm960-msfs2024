import sys; import bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); L=[]
for o in bpy.data.objects:
    if o.type=="MESH" and o.get("module")=="cabine": L.append((sum(len(p.vertices)-2 for p in o.data.polygons),o.name))
L.sort(reverse=True); print(sum(l[0] for l in L)); print(" ".join("%s %d,"%(n.replace("CABINE_",""),k) for k,n in L))
