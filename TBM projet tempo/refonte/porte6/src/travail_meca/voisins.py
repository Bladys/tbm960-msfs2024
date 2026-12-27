import bpy,sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; bpy.ops.wm.open_mainfile(filepath=T+"refonte/assemblage/fus/fus1.blend"); R={}
for o in bpy.data.objects:
    if o.type!="MESH": continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3)
    if not len(c): continue
    m=c[t].mean(1); g=(m[:,0]>8)&(m[:,2]>-158)&(m[:,2]<-104)&(m[:,1]>-20)
    if g.sum()==0: continue
    a,b=c.min(0),c.max(0); print(o.name,o.get("os"),o.get("module"),len(t),a.round(1),b.round(1)); R[o.name+"|"+str(o.get("os"))+"|"+str(o.get("module"))]=c[t[g]].astype(np.float32)
np.savez_compressed(T+"refonte/porte6/src/travail_meca/voisins.npz",**R)
