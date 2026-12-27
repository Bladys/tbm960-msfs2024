# garde des etiquettes du module au-dessus de leur support : -- blend ; echantillonne chaque face, rayon vers le support suivant la normale
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); IN=.0254
def geo(o): me=o.data; co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T+np.array(o.matrix_world)[:3,3]; return co/IN,[tuple(p.vertices) for p in me.polygons]
sup=[o for o in bpy.data.objects if o.type=="MESH" and not o.name.startswith("ETIQUETTE_")]; G=[geo(o) for o in sup]; T=[(o.name,BVHTree.FromPolygons(c.tolist(),f)) for o,(c,f) in zip(sup,G)]
for o in sorted((o for o in bpy.data.objects if o.name.startswith("ETIQUETTE_")),key=lambda o:o.name):
    c,F=geo(o); D=[]; 
    for f in F:
        P=c[list(f)]; n=np.cross(P[1]-P[0],P[2]-P[0]); n/=np.linalg.norm(n)
        for a in np.linspace(.04,.96,7):
            for b in np.linspace(.04,.96,7):
                if len(f)==3 and a+b>1: continue
                q=(P[0]+a*(P[1]-P[0])+b*(P[2]-P[0])) if len(f)==3 else (1-a)*(1-b)*P[0]+a*(1-b)*P[1]+a*b*P[2]+(1-a)*b*P[3]
                m=9
                for nm,t in T:
                    r=t.ray_cast(Vector(q+.3*n),Vector(-n),1.0)
                    if r[0] is not None: m=min(m,r[3]-.3)
                D.append(m)
    D=np.array(D); print("GARDE %-34s min %+.4f  mediane %+.4f  max %+.4f  dessous %d/%d"%(o.name,D.min(),np.median(D),D.max(),(D<.001).sum(),len(D)))
