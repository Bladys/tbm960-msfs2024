# lancer de rayon porte fermee : quel objet voit-on de dehors, a quelle profondeur sous la peau theorique ; rayons.py -- <blend> [pas=.12] [marge=1.6]
import sys, os
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"fus3/porte_pilote/src")
import file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; opt=dict(a.split("=",1) for a in A[1:]); pas=float(opt.get("pas",.12)); mg=float(opt.get("marge",1.6))
bpy.ops.wm.open_mainfile(filepath=A[0]); SC=bpy.context.scene; SC.frame_set(0)
import cotes_fuselage as F, tolerie as T, trous_fus_porte_pilote as TR
k,C=F.trou("pilote"); C=T.serre(C,.1,.1); K=T.Carte(85) if not hasattr(k,"point") else k
lo,hi=C.min(0)-mg,C.max(0)+mg; U,V=np.meshgrid(np.arange(lo[0],hi[0],pas),np.arange(lo[1],hi[1],pas),indexing="ij"); Q=np.c_[U.ravel(),V.ravel()]
dg=bpy.context.evaluated_depsgraph_get(); S=1/.0254; VV,FF,OO,NN=[],[],[],[]; b=0
for o in bpy.data.objects:
    if o.type!="MESH": continue
    e=o.evaluated_get(dg); m=e.to_mesh(); n=len(m.vertices)
    if not n: continue
    X=np.empty(n*3); m.vertices.foreach_get("co",X); X=X.reshape(-1,3); M=np.array(e.matrix_world); X=X@M[:3,:3].T+M[:3,3]; X=np.c_[X[:,0],X[:,2],-X[:,1]]*S          # repere H
    if X[:,0].max()<8 or X[:,2].max()<-160 or X[:,2].min()>-105: e.to_mesh_clear(); continue
    m.calc_loop_triangles(); t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3)
    VV.append(X); FF.append(t+b); OO.append(np.full(len(t),len(NN))); NN.append(o.name); b+=n; e.to_mesh_clear()
VV=np.concatenate(VV); FF=np.concatenate(FF); OO=np.concatenate(OO); B=BVHTree.FromPolygons([tuple(v) for v in VV],[tuple(int(i) for i in f) for f in FF],all_triangles=True)
P0=K.point(Q,np.full(len(Q),.6)); P1=K.point(Q,np.full(len(Q),-.6)); D=P1-P0; L=np.linalg.norm(D,axis=1,keepdims=True); D=D/L
from collections import defaultdict
R=defaultdict(list)
for i in range(len(Q)):
    h=B.ray_cast(Vector(P0[i]),Vector(D[i]),1.6)
    if h[0] is None: R["(rien)"].append((0,i)); continue
    R[NN[OO[h[2]]]].append((.6-h[3]*1.2/L[i,0] if False else .6-h[3],i))
print("rayons",len(Q),"objets",len(NN),"triangles",len(FF))
for n,v in sorted(R.items(),key=lambda x:-len(x[1])):
    d=np.array([x[0] for x in v]); i=[x[1] for x in v]; j=int(np.argmax(d)); p=K.point(Q[i[j]][None],np.zeros(1))[0]; print("%-26s %6d rayons  d %.3f a %.3f  le plus haut vers (%.1f ; %.1f ; %.1f)  dessus de -.02 : %d"%(n,len(v),d.min(),d.max(),p[0],p[1],p[2],int((d>-.02).sum())))
np.savez(W+"fus3/porte_pilote/ray_"+os.path.basename(os.path.dirname(os.path.dirname(A[0])))+".npz",Q=Q,n=np.array([0]),noms=np.array(list(R.keys())),idx=np.concatenate([[k]*len(v) for k,v in enumerate(R.values())]),ray=np.concatenate([[x[1] for x in v] for v in R.values()]),d=np.concatenate([[x[0] for x in v] for v in R.values()]))
