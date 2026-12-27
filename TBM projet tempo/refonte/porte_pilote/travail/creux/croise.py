# croisements reels de triangles entre la porte et le fixe, sur toute l'ouverture. croise.py <fus1.blend>  (lecture seule)
import bpy,sys,os,numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"src","fuselage"))
import mouvement_fus as K
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); IN=.0254; T=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE_"): continue
    M=np.array(o.matrix_world); V=np.array([v.co for v in o.data.vertices]); V=V@M[:3,:3].T+M[:3,3]; o.data.calc_loop_triangles(); t=[tuple(x.vertices) for x in o.data.loop_triangles]
    if t: T.append((o.name,o.get("os","FUSELAGE"),np.stack([V[:,0],V[:,2],-V[:,1]],1)/IN,t))
porte=[x for x in T if x[1]!="FUSELAGE" and x[0].startswith("PP_")]; fixe=[(x,BVHTree.FromPolygons(x[2].tolist(),x[3])) for x in T if x[1]=="FUSELAGE"]; print("porte",len(porte),"fixe",len(fixe)); R={}
for a in list(np.arange(0,.1,.01))+list(np.arange(.1,1.01,.05)):
    E=K.etat(pilote=float(a))
    for n,g,V,t in porte:
        if g not in E: continue
        W=V@E[g][:3,:3].T+E[g][:3,3]; b=BVHTree.FromPolygons(W.tolist(),t)
        for x,bb in fixe:
            q=b.overlap(bb)
            if q: c=W[[t[i][0] for i,_ in q]]; R.setdefault((n,x[0]),[]).append((float(a),len(q),c.mean(0).round(1)))
for k,l in sorted(R.items()): m=max(l,key=lambda z:z[1]); print("croise",*k,"max",m[1],"triangles a %.2f"%m[0],"en",m[2],"etats %.2f-%.2f (%d)"%(l[0][0],l[-1][0],len(l)))
print("FINI",len(R),"couples")
