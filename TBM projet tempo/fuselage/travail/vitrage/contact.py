"""contact.py -- fichier.blend etat objetA objetB : boite et coordonnees (carte) des points de A dans B, dans le repere du groupe de B"""
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; sys.path[:0]=[W+"src"]; IN=.0254
import mouvement_fus as K, cotes_fuselage as F, tolerie as T
bpy.ops.wm.open_mainfile(filepath=A[0])
def H(o):
    me=o.data; v=np.empty(3*len(me.vertices)); me.vertices.foreach_get("co",v); B=np.array(o.matrix_world); v=v.reshape(-1,3)@B[:3,:3].T+B[:3,3]; me.calc_loop_triangles(); t=np.empty(3*len(me.loop_triangles),int); me.loop_triangles.foreach_get("vertices",t); return np.stack([v[:,0],v[:,2],-v[:,1]],1)/IN,t.reshape(-1,3),o["os"]
for q in A[1:]:
    et,na,nb=q.split("|"); M=K.etat(**({et.split(":")[0]:float(et.split(":")[1])} if et else {})); va,ta,ga=H(bpy.data.objects[na]); vb,tb,gb=H(bpy.data.objects[nb]); R=np.linalg.inv(M[gb])@M[ga]; w=va@R[:3,:3].T+R[:3,3]; b=BVHTree.FromPolygons(vb.tolist(),tb.tolist()); r=[]
    ba=BVHTree.FromPolygons(w.tolist(),ta.tolist()); ov=ba.overlap(b); ia=sorted({i for i,_ in ov}); ib=sorted({j for _,j in ov}); k=T.Carte(-75 if w[:,0].mean()<0 else 75)
    print("==",q,"groupes",ga,gb,"triangles croises",len(ov))
    if ov:
        P=w[ta[ia]].reshape(-1,3); Q_=vb[tb[ib]].reshape(-1,3); print("   A boite",P.min(0).round(2),P.max(0).round(2)); print("   B boite",Q_.min(0).round(2),Q_.max(0).round(2))
    for v in w:
        n=b.find_nearest(Vector(v),1.0)
        if n[0] is None: continue
        d=(Vector(v)-n[0]).dot(n[1])
        if d<-.015: r.append((d,*v))
    r=np.array(sorted(r)[:400]); 
    if len(r): print("   points de A derriere une face de B :",len(r),"pire",r[0].round(2),"boite",r[:,1:].min(0).round(2),r[:,1:].max(0).round(2)); print("   ",[tuple(x.round(2)) for x in r[:6]])
