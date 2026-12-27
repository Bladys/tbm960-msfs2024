# maillages d'un .blend -> npz (repere H, pouces)
import sys, bpy, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); D={}; N=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE_"): continue
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254
    me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); m=np.zeros(len(me.loop_triangles),int); me.loop_triangles.foreach_get("material_index",m)
    D["c_"+o.name]=c.astype("f4"); D["t_"+o.name]=t.reshape(-1,3).astype("i4"); D["m_"+o.name]=m.astype("i2"); N.append("%s|%s|%s|%s"%(o.name,o.get("os","FIXE"),o.get("module",""),",".join(x.name if x else "" for x in me.materials)))
np.savez(A[1],noms=np.array(N),**D); print("VIDE",len(N))
