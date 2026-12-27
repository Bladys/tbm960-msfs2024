# toutes les pieces de la porte contre le poste detaille (cockpit_d, lu seulement), 60 ouvertures.  poste.py <fus1.blend>
import bpy,sys,os,numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"src","fuselage"))
import mouvement_fus as K
def geo_(o):
    M=np.array(o.matrix_world); V=np.array([v.co for v in o.data.vertices]); 
    if len(V)<3: return None
    V=V@M[:3,:3].T+M[:3,3]; o.data.calc_loop_triangles(); t=[tuple(x.vertices) for x in o.data.loop_triangles]; return (np.stack([V[:,0],V[:,2],-V[:,1]],1)/.0254,t) if t else None
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); PO=[]
for o in bpy.data.objects:
    if o.type=="MESH" and o.name.startswith("PP_") and o.get("os","FUSELAGE") in K.GROUPES and o.get("os")!="FUSELAGE":
        g=geo_(o); g and PO.append((o.name,o["os"],*g))
D_="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/"; FX=[]
for z in ("coque","planche_cotes","planche_centre","console","volants","plafond","sieges"):
    f=D_+"zones/%s/sortie/%s_bas.blend"%(z,z); av=set(bpy.data.objects)
    with bpy.data.libraries.load(f,link=False) as (s,d): d.objects=s.objects
    n=[o for o in d.objects if o is not None and o.type=="MESH"]
    for o in n:
        if o.name not in bpy.context.scene.collection.all_objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in n:
        g=geo_(o)
        if g and not o.name.startswith(("POR_013","GAU_034")) and g[0][:,0].max()>14 and g[0][:,2].max()>-150: FX.append((z+":"+o.name,g[0].min(0),g[0].max(0),BVHTree.FromPolygons(g[0].tolist(),g[1])))
print("Z porte",len(PO),"poste",len(FX)); R={}
for a in np.r_[0,np.arange(.16,.4,.01),np.arange(.4,1.01,.03)]:
    E=K.etat(pilote=float(a))
    for n,g,V,t in PO:
        W=V@E[g][:3,:3].T+E[g][:3,3]; lo,hi=W.min(0),W.max(0); b=None
        for m,l2,h2,bb in FX:
            if (lo>h2).any() or (hi<l2).any(): continue
            b=b or BVHTree.FromPolygons(W.tolist(),t); q=b.overlap(bb)
            if q: c=W[[t[i][0] for i,_ in q]].mean(0); R.setdefault((n,m),[]).append((round(float(a),2),len(q),c.round(1)))
for k,l in sorted(R.items()): m=max(l,key=lambda z:z[1]); print("Z",*k,"max %d triangles a %.2f en %s ; de %.2f a %.2f (%d etats)"%(m[1],m[0],m[2],l[0][0],l[-1][0],len(l)))
print("Z FINI",len(R))
