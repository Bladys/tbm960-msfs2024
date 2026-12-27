import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/escalier/"; bpy.ops.wm.open_mainfile(filepath=T+sys.argv[-1]); D={}
for o in bpy.data.objects:
    if o.type!="MESH": continue
    V=[(q[0]/.0254,q[2]/.0254,-q[1]/.0254) for q in (o.matrix_world@v.co for v in o.data.vertices)]; D[o.name]=(np.array(V),BVHTree.FromPolygons(V,[tuple(p.vertices) for p in o.data.polygons]),o.get("os"))
print("GAR",{n:(v[2],np.round(v[0].min(0),2).tolist(),np.round(v[0].max(0),2).tolist()) for n,v in D.items() if n in ("PP_GARNITURE_BAS","PP_PLAQUE_PIED","PP_SEUIL","MP_PALETTE","MP_PLATINE","MP_PLATINE_VIS","MP_NEZ")})
t=D["PP_GARNITURE_BAS"][1]; print("GAR premier point de la garniture en montant depuis y=-11,3 ; colonnes x, lignes a"); X=np.arange(20.4,24.01,.3); print("GAR a      "+" ".join("%6.1f"%x for x in X))
for a in np.arange(-125.5,-117.9,.5):
    r=[]
    for x in X: q=t.ray_cast(Vector((x,-11.3,a)),Vector((0,1,0)),4.); r.append("%6.2f"%q[0][1] if q[0] is not None else "   -  ")
    print("GAR %.1f "%a+" ".join(r))
t=D["MP_PALETTE"][1]; print("GAR dessus de la palette (repliee)")
for a in np.arange(-123.5,-118.9,.5):
    r=[]
    for x in X: q=t.ray_cast(Vector((x,-9.0,a)),Vector((0,-1,0)),3.); r.append("%6.2f"%q[0][1] if q[0] is not None else "   -  ")
    print("GAR %.1f "%a+" ".join(r))
