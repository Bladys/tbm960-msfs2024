import bpy,numpy as np
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/montage/"; bpy.ops.wm.open_mainfile(filepath=D+"fus/fus1.blend"); O={}
c=np.array([.362,.745,-5.017])/.0254
for o in bpy.data.objects:
    if o.type!="MESH" or not len(o.data.polygons): continue
    me=o.data; v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get("co",v); M=np.array(o.matrix_world); w=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; h=np.c_[w[:,0],w[:,2],-w[:,1]]/.0254
    if (h.min(0)>c+6).any() or (h.max(0)<c-6).any(): continue
    me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3); T=h[t]; g=(np.abs(T.mean(1)-c)<6).all(1)|(((T.min(1)<c+3)&(T.max(1)>c-3)).all(1))
    if g.any(): O[o.name]=T[g]; print(o.name,"atlas",o.get("atlas"),"os",o.get("os"),"piece",o.get("piece"),int(g.sum()),h.min(0).round(1),h.max(0).round(1))
np.savez(D+"../img/c6b/coin_pieces.npz",**O)
