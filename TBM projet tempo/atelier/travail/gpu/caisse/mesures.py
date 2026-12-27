import bpy, numpy as np, re
from mathutils.bvhtree import BVHTree
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/caisse/ensemble.blend",load_ui=False)
IN=.0254; dg=bpy.context.evaluated_depsgraph_get()
def pts(o): V=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices])/IN; return np.c_[-V[:,1]*-1*0+V[:,0], V[:,2], -V[:,1]]*25.4
C=[o for o in bpy.data.objects if o.type=="MESH" and o.name.startswith("CAISSE")]
def etendue(noms):
    P=np.concatenate([pts(o) for o in C if any(re.match(n,o.name) for n in noms)]); return P.min(0).round(1),P.max(0).round(1)
for lab,n in (("coque blanche",["CAISSE_FLANC","CAISSE_MONTANT","CAISSE_PORTE","CAISSE_PANNEAU"]),("toit",["CAISSE_TOIT$"]),("capot",["CAISSE_CAPOT"]),("coins",["CAISSE_COIN"]),("tout",["CAISSE"])):
    a,b=etendue(n); print("MES",lab,"lat",a[0],b[0],"haut",a[1],b[1],"s",-b[2],-a[2])
def arbre(o):
    me=o.data; return BVHTree.FromPolygons([o.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons])
v=bpy.data.objects["CAISSE_VIS"]; tv=arbre(v)
for o in bpy.data.objects:
    if o.type=="MESH" and o.name.startswith("INT_APPAR"):
        t=arbre(o); d=min(t.find_nearest(v.matrix_world@q.co)[3] for q in v.data.vertices)/IN; print("MES",o.name,"faces croisees",len(tv.overlap(t)),"distance mini des vis (po)",round(d,2))
