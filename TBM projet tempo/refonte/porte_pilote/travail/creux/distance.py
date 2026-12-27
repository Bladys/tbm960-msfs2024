# distance reelle (pouces) entre des couples porte / fixe, sur toute l'ouverture, et profondeur du seul croisement garniture / habillage
import bpy,sys,os,numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"src","fuselage"))
import mouvement_fus as K
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); T={}
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE_"): continue
    M=np.array(o.matrix_world); V=np.array([v.co for v in o.data.vertices]); V=V@M[:3,:3].T+M[:3,3]; o.data.calc_loop_triangles(); t=[tuple(x.vertices) for x in o.data.loop_triangles]
    if t:
        V=np.stack([V[:,0],V[:,2],-V[:,1]],1)/.0254; A=V[np.array(t)]; T[o.name]=(o.get("os","FUSELAGE"),V,t,np.concatenate([V,A.mean(1),(A[:,0]+A[:,1])/2,(A[:,1]+A[:,2])/2,(A[:,2]+A[:,0])/2]))
from collections import Counter
def ouvert(t): c=Counter(tuple(sorted((x[i],x[(i+1)%3]))) for x in t for i in range(3)); return sum(v==1 for v in c.values()),len(c)
for n in T:
    if n.startswith("VITRE_PB"): print("D bord libre",n,"%d aretes sur %d"%ouvert(T[n][2]),"os",T[n][0])
for n in ("PP_GARNITURE_HAUT","PP_BORDS_EMBRASURE","PP_CAISSON","PP_JOINT_TUBE","PP_PEAU"):
    for m in [k for k in T if k.startswith("VITRE_PB") and k.split("_")[2] in ("MASTIC","JOINT","VIS")]+(["PP_HABILLAGE_CLAIR"] if n=="PP_GARNITURE_HAUT" else []):
        b=BVHTree.FromPolygons(T[m][1].tolist(),T[m][2]); lo,hi=T[m][1].min(0)-1,T[m][1].max(0)+1; best=(9,)
        for a in (0,.12,.15,.18,.2,.22,.25,.3,.4,.6,1):
            E=K.etat(pilote=a)[T[n][0]]; W=T[n][3]@E[:3,:3].T+E[:3,3]; W=W[((W>lo)&(W<hi)).all(1)]
            for p in W[::max(1,len(W)//6000)]:
                r=b.find_nearest(p.tolist(),1.0)
                if r[0] is not None and r[3]<best[0]: best=(r[3],a,p.round(1))
        print("D",n,m,"distance mini %s"%("> 1" if best[0]==9 else "%.3f a %.2f en %s"%best))
