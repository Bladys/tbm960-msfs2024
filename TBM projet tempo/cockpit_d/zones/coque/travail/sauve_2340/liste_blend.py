import bpy, sys, json, numpy as np
R=[]
for o in bpy.data.objects:
    if o.type!="MESH": 
        R.append(dict(nom=o.name,type=o.type,parent=o.parent.name if o.parent else None)); continue
    n=len(o.data.vertices)
    if not n: continue
    co=np.empty(n*3,np.float32); o.data.vertices.foreach_get("co",co); co=co.reshape(-1,3); M=np.array(o.matrix_world); w=co@M[:3,:3].T+M[:3,3]
    h=np.c_[w[:,0],w[:,2],-w[:,1]]/.0254
    R.append(dict(nom=o.name,type="MESH",tri=sum(len(p.vertices)-2 for p in o.data.polygons),mats=[m.name if m else None for m in o.data.materials],mn=h.min(0).round(2).tolist(),mx=h.max(0).round(2).tolist(),parent=o.parent.name if o.parent else None,col=[c.name for c in o.users_collection],cache=o.hide_render))
json.dump(R,open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/objets_blend.json","w"),indent=0)
print("OBJETS",len(R))
