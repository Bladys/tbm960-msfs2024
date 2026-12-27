# distance de chaque sommet de DIR_BIELLE (et voisins) a la peau du capot, selon l'angle de braquage
import sys, os, math
sys.dont_write_bytecode = True; S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0, S+"/nez3/haut2/src")
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import cotes_train as K
A = sys.argv[sys.argv.index("--")+1:]; IN=.0254; ob={}
def charge(f, noms):
    bpy.ops.wm.open_mainfile(filepath=f)
    for o in bpy.data.objects:
        if o.type=="MESH" and any(o.name.startswith(n) for n in noms):
            me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN
            me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); ob[o.name]=(c,t.reshape(-1,3),o.get("os","FIXE"))
charge(A[0], ("DIR_BIELLE","DIR_LEVIER_GALET_D","DIR_VISSERIE_D","TRAPPE_POUTRE_D","DIR_"))
charge(A[1], ("CAPOT_INF",))
print("objets", [n for n in ob if "CAPOT" in n])
capot=[n for n in ob if n.startswith("CAPOT_INF")]
for n in capot:
    c,t,_=ob[n]; tr=BVHTree.FromPolygons(c.tolist(), t.tolist())
    for nom in ("DIR_BIELLE",):
        v,_,os_=ob[nom]
        for br in (0,15,18,20,21,22,23,24,25,26,27,28,-28):
            for comp in (None,0,K.ECRASEMENT):
                M=K.etat(1,comp,br,0)[os_]; w=v@M[:3,:3].T+M[:3,3]; L=[]
                for i,p in enumerate(w):
                    r=tr.find_nearest(Vector(p), 1.2)
                    if r[0] is None: continue
                    s=(Vector(p)-r[0]).dot(r[1]); L.append((r[3], s, i, r[0], r[1]))
                if not L: print(n,nom,br,"loin"); continue
                L.sort(key=lambda x:x[0]); q=L[0]; print(n,nom,br,"min %.3f signe %.3f"%(q[0],q[1]),"point",np.round(w[q[2]],2),"local",np.round(v[q[2]],2),"normale",np.round(q[4],2),"| profondeurs (signe<0)",sum(1 for x in L if x[1]<0))
