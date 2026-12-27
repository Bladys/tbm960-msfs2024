"""blender -- <src> <blend> : hauteur de la levre des joints au-dessus de la tole reelle, aux points et entre eux"""
import sys
A=sys.argv[sys.argv.index("--")+1:]; sys.dont_write_bytecode=True; sys.path.insert(0,A[0])
import file_attente, bpy, numpy as np
import surface_fuselage as S, cotes_fuselage as F, tolerie as T
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=A[1]); np.set_printoptions(precision=3,suppress=True,linewidth=220)
def pts(o): me=o.data; v=np.empty(3*len(me.vertices)); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/F.IN; return np.stack([v[:,0],v[:,2],-v[:,1]],1)
def arbre(L):
    V,Q,n=[],[],0
    for o in L: v=pts(o); V.append(v); Q+=[tuple(i+n for i in p.vertices) for p in o.data.polygons]; n+=len(v)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(),Q)
O={o.name:o for o in bpy.data.objects if o.type=="MESH"}; peau=arbre([O[n] for n in O if n.startswith("PEAU_AV")]); porte=arbre([O[n] for n in O if n.startswith("PP_PEAU")])
def h(B,P,N,l=.8):
    z=np.full(len(P),np.nan)
    for i,(p,n) in enumerate(zip(P,N)):
        q=B.ray_cast((p+n*l).tolist(),(-n).tolist(),2*l)
        if q[0] is not None: z[i]=l-q[3]
    return z
import pieces_fus_vitrage as V
for nom,quoi,B in (("vitre_droite","peau",peau),("pare_brise_g","peau",peau),("vitre_pilote","porte",porte)):
    k,c=F.contour(nom); C=V.courbe(c)[::3]; W=T._dehors(C)
    for e in (.02,.045,.055,.08,.15):
        Q=C+e*W; P,N=k.point(Q),k.normale(Q); z=h(B,P,N); z2=V.hauteur(quoi,P,N); print(nom,"e=%.3f"%e,"tole finale : hauteur min %.3f max %.3f, sans tole %d/%d | tole d'essai min %.3f max %.3f, ecart max %.3f"%(np.nanmin(z),np.nanmax(z),np.isnan(z).sum(),len(z),z2.min(),z2.max(),np.nanmax(np.abs(np.nan_to_num(z)-z2))))
for nom,B in (("VITRE_DROITE_JOINT",peau),("VITRE_PB_JOINT",peau),("VITRE_PILOTE_JOINT",porte)):
    o=O[nom]; X=pts(o); th=np.arctan2(X[:,0],X[:,1]-S.Y0); q=len(X)//4; X=X.reshape(-1,4,3)[:,1]; n=len(X); L=[]
    for i in range(n):
        a,b=X[i],X[(i+1)%n]
        if np.linalg.norm(a-b)>6: continue
        for t in np.linspace(0,1,9)[:-1]: L.append(a+(b-a)*t)
    L=np.array(L); N=np.array(S.normale(np.arctan2(L[:,0],L[:,1]-S.Y0),L[:,2])).reshape(-1,3); z=h(B,L,N); print(nom,n,"stations ; levre au-dessus de la tole : min %.3f, max %.3f, sous la tole %d/%d, hors tole %d"%(-np.nanmax(z),-np.nanmin(z),(z>0).sum(),len(z),np.isnan(z).sum())); j=np.argsort(-np.nan_to_num(z,nan=-9))[:8]; print("   pires",[(np.round(L[i],2).tolist(),round(float(z[i]),3)) for i in j])
