import bpy, sys, numpy as np, math
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes/trappes.blend")
o=bpy.data.objects["TRAPPE_PORTE_D"]; m=o.data
print("NID polys",len(m.polygons),"verts",len(m.vertices),"loops",len(m.loops), "custom normals", m.has_custom_normals)
sharp=sum(e.use_edge_sharp for e in m.edges); print("NID aretes vives",sharp, "lisses",sum(p.use_smooth for p in m.polygons))
import bmesh; bm=bmesh.new(); bm.from_mesh(m); n=0
from collections import Counter
h=Counter()
for e in bm.edges:
    if len(e.link_faces)==2: h[int(math.degrees(e.calc_face_angle())//5*5)]+=1
print("NID angles",sorted(h.items()))
