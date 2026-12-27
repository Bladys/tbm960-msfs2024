import sys
A=sys.argv[sys.argv.index("--")+1:]; sys.dont_write_bytecode=True; sys.path.insert(0,A[0])
import file_attente, bpy, numpy as np
import surface_fuselage as S, cotes_fuselage as F
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=A[1]); np.set_printoptions(precision=3,suppress=True,linewidth=220)
def pts(o): me=o.data; v=np.empty(3*len(me.vertices)); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/F.IN; return np.stack([v[:,0],v[:,2],-v[:,1]],1)
def arbre(L):
    V,Q,n=[],[],0
    for o in L: v=pts(o); V.append(v); Q+=[tuple(i+n for i in p.vertices) for p in o.data.polygons]; n+=len(v)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(),Q)
O={o.name:o for o in bpy.data.objects if o.type=="MESH"}; T_=dict(VITRE_PB_VIS=arbre([O[n] for n in O if n.startswith("PEAU_AV") or n=="VITRE_PB_COUVRE_JOINT"]),VITRE_DROITE_VIS=arbre([O[n] for n in O if n.startswith("PEAU_AV")]),VITRE_PILOTE_VIS=arbre([O[n] for n in O if n.startswith("PP_PEAU")]))
for n,B in T_.items():
    o=O[n]; V=pts(o); me=o.data; L=[]
    for p in me.polygons:
        if len(p.vertices)<8: continue
        q=V[list(p.vertices)]; th=np.arctan2(q[:,0],q[:,1]-S.Y0); N=np.array(S.normale(th,q[:,2])).reshape(-1,3); h=[]
        for a,b in zip(q,N):
            r=B.ray_cast((a+b*.8).tolist(),(-b).tolist(),1.6); h.append(.8-r[3] if r[0] is not None else np.nan)
        h=np.array(h); L.append((np.nanmax(h),np.nanmin(h),int(np.isnan(h).sum()),np.round(q.mean(0),2).tolist(),me.materials[p.material_index].name.split(".")[0],len(p.vertices)))
    mx=np.array([l[0] for l in L]); mi=np.array([l[1] for l in L]); print("VIS",n,len(L),"disques ; tole au-dessus d'un point du bord : max %.3f (enfoncement), %d disques touches de plus de .002 ; point le plus haut au-dessus de la tole %.3f"%(np.nanmax(mx),(mx>.002).sum(),-np.nanmin(mi)))
    for l in sorted(L,key=lambda l:-l[0])[:4]+sorted(L,key=lambda l:l[1])[:6]: print("     ",[round(float(v),3) if isinstance(v,(float,np.floating)) else v for v in l])
