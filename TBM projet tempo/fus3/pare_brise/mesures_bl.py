"""blender --background --python mesures_bl.py -- <src> <fichier.blend> : pieces de vitrage contre leurs voisines (fermees), vis contre la tole, normales au pied du montant"""
import sys, os
A=sys.argv[sys.argv.index("--")+1:]; sys.dont_write_bytecode=True; sys.path.insert(0,A[0])
import file_attente, bpy, numpy as np
import surface_fuselage as S, cotes_fuselage as F, tolerie as T
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=A[1]); np.set_printoptions(precision=3,suppress=True,linewidth=200)
def pts(o): me=o.data; v=np.empty(3*len(me.vertices)); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/F.IN; return np.stack([v[:,0],v[:,2],-v[:,1]],1)
def arbre(o): V=pts(o); me=o.data; me.calc_loop_triangles(); t=np.empty(3*len(me.loop_triangles),int); me.loop_triangles.foreach_get("vertices",t); return BVHTree.FromPolygons(V.tolist(),t.reshape(-1,3).tolist()),V,t.reshape(-1,3)
O={o.name:o for o in bpy.data.objects if o.type=="MESH"}
M=[n for n in O if n.startswith(("VITRE_PB","VITRE_DROITE","VITRE_PILOTE"))]; B={}
box=lambda o:(pts(o).min(0)-.05,pts(o).max(0)+.05); BX={n:box(o) for n,o in O.items() if len(o.data.vertices)}
print("== recouvrements (paires de triangles) vitrage / autres modules, tout ferme")
for n in sorted(M):
    a=BX[n]
    for q in sorted(O):
        if q in M or q not in BX or (BX[q][0]>a[1]).any() or (BX[q][1]<a[0]).any(): continue
        if q.startswith(("FUS_PEAU","PEAU")) and n.endswith(("VIS","MASTIC","JOINT")): continue
        for k in (n,q):
            if k not in B: B[k]=arbre(O[k])
        r=B[n][0].overlap(B[q][0])
        if r:
            c=np.array([B[n][1][B[n][2][i]].mean(0) for i,_ in r]); print("  %-26s %-30s %4d  x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f"%(n,q,len(r),c[:,0].min(),c[:,0].max(),c[:,1].min(),c[:,1].max(),c[:,2].min(),c[:,2].max()))
print("== entre pieces du vitrage")
for i,n in enumerate(sorted(M)):
    for q in sorted(M)[i+1:]:
        if (BX[q][0]>BX[n][1]).any() or (BX[q][1]<BX[n][0]).any(): continue
        for k in (n,q):
            if k not in B: B[k]=arbre(O[k])
        r=B[n][0].overlap(B[q][0])
        if r: c=np.array([B[n][1][B[n][2][j]].mean(0) for j,_ in r]); print("  %-26s %-26s %4d  x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f"%(n,q,len(r),c[:,0].min(),c[:,0].max(),c[:,1].min(),c[:,1].max(),c[:,2].min(),c[:,2].max()))
print("== vis : angle entre la tete et la surface exacte, et depassement")
for n in ("VITRE_PB_VIS","VITRE_DROITE_VIS","VITRE_PILOTE_VIS"):
    o=O[n]; V=pts(o); me=o.data; C,N=[],[]
    for p in me.polygons:
        if me.materials[p.material_index].name.split(".")[0]=="vis_peinte" and len(p.vertices)>=8: q=V[list(p.vertices)]; C.append(q.mean(0)); k=np.cross(q[len(q)//3]-q[0],q[2*len(q)//3]-q[0]); N.append(k/np.linalg.norm(k))
    if not C: continue
    C,N=np.array(C),np.array(N); th=np.arctan2(C[:,0],C[:,1]-S.Y0); E=np.array(S.normale(th,C[:,2])); E=E if E.shape==C.shape else E.reshape(C.shape); g=np.degrees(np.arccos(np.clip(np.abs((N*E).sum(1)),-1,1))); i=np.argsort(-g)[:6]; print("  ",n,len(C),"tetes ; angle max %.1f, moyen %.1f"%(g.max(),g.mean()),[(np.round(C[j],1).tolist(),round(float(g[j]),1)) for j in i])
print("== normales de la tole au pied du montant (|x| < 1.2, a -92.8..-97)")
for n in sorted(O):
    if "PEAU" in n and BX[n][1][2]>-95 and BX[n][0][2]<-95:
        o=O[n]; V=pts(o); me=o.data; ln=np.empty(3*len(me.loops)); me.corner_normals.foreach_get("vector",ln); ln=ln.reshape(-1,3); ln=np.stack([ln[:,0],ln[:,2],-ln[:,1]],1); vi=np.empty(len(me.loops),int); me.loops.foreach_get("vertex_index",vi); W=V[vi]; g=(np.abs(W[:,0])<1.2)&(W[:,2]<-92.8)&(W[:,2]>-97)&(ln[:,1]>.2)
        if g.sum()==0: continue
        P,N=W[g],ln[g]; ac=S.a_couture(np.arctan2(P[:,0],P[:,1]-S.Y0)); da=np.where(P[:,2]>ac,.02,-.02); da=np.where(np.abs(P[:,2]-ac)<.03,np.nan,0)
        E=np.array(S.normale(np.arctan2(P[:,0],P[:,1]-S.Y0),P[:,2])).reshape(-1,3); a=np.degrees(np.arccos(np.clip((N*E).sum(1),-1,1))); print("  ",n,int(g.sum()),"coins ; hors couture : ecart max %.1f deg"%np.nanmax(np.where(np.isnan(da),np.nan,a))); i=np.argsort(-np.nan_to_num(np.where(np.isnan(da),np.nan,a)))[:6]; print("      ",[(np.round(P[j],2).tolist(),round(float(a[j]),1)) for j in i])
