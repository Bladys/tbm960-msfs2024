import sys,os; sys.dont_write_bytecode=True
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:]; proj,T,src=a[0],a[1],a[2]
bpy.ops.wm.open_mainfile(filepath=os.path.join(proj,"TBM960_ENSEMBLE.blend"),load_ui=False)
sys.path[:0]=[src]; dg=bpy.context.evaluated_depsgraph_get()
V,F=[],[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("PEAU_FEUILLURE") or not any(m and m.name in("TBM960_CAPOT","TBM960_FUSELAGE_AV") for m in o.data.materials): continue
    M=o.matrix_world; bb=[(M@Vector(c))/.0254 for c in o.bound_box]
    if min(-c.y for c in bb)>-71 or max(-c.y for c in bb)<-74.5: continue
    b=len(V); V+=[(M@v.co)/.0254 for v in o.data.vertices]; F+=[tuple(b+i for i in p.vertices) for p in o.data.polygons]
peau=BVHTree.FromPolygons(V,F); print("FEUIL peau",len(F))
o=bpy.data.objects["PEAU_FEUILLURE"]; M=o.matrix_world
S={"blend":([(M@v.co)/.0254 for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])}
import pieces_fus_peau as P
p=P.feuillure(); S["source"]=([Vector((float(x),float(-z),float(y))) for x,y,z in np.asarray(p.v)],[tuple(f) for f in p.f])
for nom,(v,f) in S.items():
    t=BVHTree.FromPolygons(v,f)
    for cote,O,D,U in (("dessous",lambda u,q:Vector((u,-q,-45)),Vector((0,0,1)),np.arange(-14,14.01,.1)),("dessus",lambda u,q:Vector((u,-q,60)),Vector((0,0,-1)),np.arange(-14,14.01,.1)),("gauche",lambda u,q:Vector((60,-q,u)),Vector((-1,0,0)),np.arange(-22,14.01,.15)),("droite",lambda u,q:Vector((-60,-q,u)),Vector((1,0,0)),np.arange(-22,14.01,.15))):
        vu=[]
        for q in np.arange(-73.12,-71.6,.02):
            for u in U:
                h=t.ray_cast(O(u,q),D)
                if h[0] is None: continue
                g=peau.ray_cast(O(u,q),D); e=(g[3] if g[0] is not None else 999)-h[3]
                if e>0.0005: vu.append((round(float(u),2),round(float(q),2),round(min(e,99),3)))
        n=len(vu); print("FEUIL",nom,cote,"points ou la bande passe devant la peau :",n,"" if not n else ("u",(min(z[0] for z in vu),max(z[0] for z in vu)),"a",(min(z[1] for z in vu),max(z[1] for z in vu)),"ecart max",max(z[2] for z in vu),"ex",vu[:: max(1,n//5)][:6]))
print("FEUIL OK")
