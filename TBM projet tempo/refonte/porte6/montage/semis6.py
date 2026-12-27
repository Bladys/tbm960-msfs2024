# inventaire des pieces de l'interieur (pouces H) tire de fus1.blend : remplace zones/coque/travail/ext_mesh.npz dans integration/outils/cabine.py
import bpy, numpy as np, json, sys
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/montage/"; bpy.ops.wm.open_mainfile(filepath=D+"fus/fus1.blend"); O={}; I={}
for o in bpy.data.objects:
    if o.type!="MESH" or not len(o.data.polygons) or o.get("atlas") in ("A","B","F","Q","D"): continue
    me=o.data; n=len(me.vertices); c=np.empty(n*3,np.float32); me.vertices.foreach_get("co",c); c=c.reshape(-1,3); M=np.array(o.matrix_world); w=c@M[:3,:3].T+M[:3,3]; h=np.c_[w[:,0],w[:,2],-w[:,1]]/.0254
    me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get("vertices",t)
    I[o.name]=dict(atlas=o.get("atlas"),os=o.get("os"),amax=float(h[:,2].max()),amin=float(h[:,2].min()),ymax=float(h[:,1].max()),ymin=float(h[:,1].min()),n=len(me.loop_triangles))
    if o.get("os")=="FUSELAGE": O[o.name+"|v"]=h.astype(np.float32); O[o.name+"|t"]=t.reshape(-1,3)
np.savez_compressed(D+"semis6.npz",**O); json.dump(I,open(D+"semis6.json","w"),indent=0)
for n,x in sorted(I.items(),key=lambda k:-k[1]["amax"]):
    if x["os"]=="FUSELAGE" and x["amax"]>-170 and x["atlas"]!="K": print("PIECE",x["atlas"],n,"a %.1f a %.1f  y %.1f a %.1f"%(x["amin"],x["amax"],x["ymin"],x["ymax"]),x["n"])
