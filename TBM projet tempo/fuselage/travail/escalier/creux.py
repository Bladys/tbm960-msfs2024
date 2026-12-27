# espace libre autour de la rampe rangee, porte fermee : premier obstacle vers l'exterieur (+x) et vers la cabine (-x), depuis x = 22.6 ; et vers l'avant / l'arriere
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/escalier/"
bpy.ops.wm.open_mainfile(filepath=T+"voisins.blend"); dg=bpy.context.evaluated_depsgraph_get(); L=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.get("module")=="escalier": continue
    m=o.matrix_world; V=[(q[0]/.0254,q[2]/.0254,-q[1]/.0254) for q in (m@v.co for v in o.data.vertices)]
    if not V: continue
    A=np.array(V)
    if A[:,2].max()<-201 or A[:,2].min()>-193 or A[:,0].max()<17 or A[:,1].max()<-16 or A[:,1].min()>13: continue
    L.append((o.name,BVHTree.FromPolygons(V,[tuple(p.vertices) for p in o.data.polygons])))
print(len(L),"objets voisins")
def tir(o,d,m=12):
    b=None
    for n,t in L:
        h=t.ray_cast(Vector(o),Vector(d),m)
        if h[0] is not None and (b is None or h[3]<b[0]): b=(h[3],n)
    return b
for a in (-196.5,-196.8,-197.1,-197.4,-197.7,-198.0):
    print("a %.1f"%a)
    for y in (11,10.4,10,9.5,9,8,7,6,4,2,0,-2,-4,-6,-8,-10,-11,-12,-13,-13.7):
        e,i=tir((22.6,y,a),(1,0,0)),tir((22.6,y,a),(-1,0,0)); print("   y %6.1f  dehors x %s   dedans x %s"%(y,"%.2f %s"%(22.6+e[0],e[1]) if e else "-","%.2f %s"%(22.6-i[0],i[1]) if i else "-"))
print("vers l'avant / l'arriere depuis a=-197.1")
for x in (21.5,22.5,23.5,24.3):
    for y in (10,9,7,4,1,-1,-4,-8,-12): f,b=tir((x,y,-197.1),(0,0,1)),tir((x,y,-197.1),(0,0,-1)); print("   x %.1f y %5.1f  avant a %s   arriere a %s"%(x,y,"%.2f %s"%(-197.1+f[0],f[1]) if f else "-","%.2f %s"%(-197.1-b[0],b[1]) if b else "-"))
