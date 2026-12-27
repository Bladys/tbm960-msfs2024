# le dos d'un carenage perce-t-il sa face vue ? epaisseur minimale mesuree par lancer de rayons
import sys, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--")+1]); I=.0254
for o in sorted(bpy.data.objects, key=lambda o:o.name):
    if o.type!="MESH" or not (o.name.startswith("KARMAN_CARENAGE") or o.name.startswith("KARMAN_COIN_CAR") or o.name.startswith("KARMAN_PORTE_OXY_PAN")) or "RAID" in o.name or "NERV" in o.name: continue
    me=o.data; me.calc_loop_triangles(); V=[v.co.copy()/I for v in me.vertices]; T=[tuple(t.vertices) for t in me.loop_triangles]; b=BVHTree.FromPolygons(V,T); mat=[m.name for m in me.materials]; ext={i for i,m in enumerate(mat) if m.startswith("fuselage_ext") or m.startswith("ventre")}
    mini=9; per=[]; n=0; ep=[]
    for t in me.loop_triangles:
        A,B,C=(V[i] for i in t.vertices); nn=(B-A).cross(C-A); ar=nn.length/2
        if ar<.01: continue
        nn.normalize(); dedans=me.materials and t.material_index not in ext
        if dedans: continue
        k=max(3,min(14,int(ar**.5*4)))
        for i in range(k):
            for j in range(k-i):
                u,v=(i+.33)/k,(j+.33)/k; P=A*(1-u-v)+B*u+C*v; n+=1
                h=b.ray_cast(P+nn*.05,-nn,.3); 
                if h[0] is None: continue
                d1=h[3]-.05
                if h[2]!=t.index and d1<-.002 and h[1].dot(nn)<0: per.append((d1,tuple(round(x,2) for x in P)))
                else:
                    h2=b.ray_cast(P-nn*1e-4,-nn,.3)
                    if h2[0] is not None and h2[1].dot(nn)<-.3 and ar>.05: mini=min(mini,h2[3]); ep.append((h2[3],tuple(round(x,2) for x in P)))
    print("PERCE %-28s points %6d epaisseur mini %.3f  perces %d %s"%(o.name,n,mini,len(per),sorted(per)[:4]),sorted(ep)[:3])
