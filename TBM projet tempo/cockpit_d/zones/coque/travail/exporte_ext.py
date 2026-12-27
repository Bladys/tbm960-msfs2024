import bpy, numpy as np, json
D="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/"
out={}; info={}
for o in bpy.data.objects:
    if o.type!="MESH" or not len(o.data.vertices): continue
    if o.name.startswith(("ETIQUETTE_","KARMAN","MOTEUR")): continue
    n=len(o.data.vertices); co=np.empty(n*3,np.float32); o.data.vertices.foreach_get("co",co); co=co.reshape(-1,3); M=np.array(o.matrix_world); w=co@M[:3,:3].T+M[:3,3]
    h=np.c_[w[:,0],w[:,2],-w[:,1]]/.0254
    if h[:,2].max()<-158 or h[:,2].min()>-94: continue
    o.data.calc_loop_triangles(); t=np.empty(len(o.data.loop_triangles)*3,np.int32); o.data.loop_triangles.foreach_get("vertices",t)
    out[o.name+"|v"]=h.astype(np.float32); out[o.name+"|t"]=t.reshape(-1,3); info[o.name]=dict(mat=[m.name if m else "" for m in o.data.materials],parent=o.parent.name if o.parent else "")
np.savez_compressed(D+"ext_mesh.npz",**out); json.dump(info,open(D+"ext_info.json","w")); print("OBJ",len(info))
