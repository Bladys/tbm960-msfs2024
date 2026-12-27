"""geom.py -- fichier.blend sortie.npz x0 x1 y0 y1 a0 a1 : triangles (repere H) des pieces qui touchent la boite"""
import sys, bpy, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; IN=.0254; bpy.ops.wm.open_mainfile(filepath=A[0]); q=list(map(float,A[2:8])); lo=np.array(q[0::2]); hi=np.array(q[1::2]); O={}
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE"): continue
    me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3); B=np.array(o.matrix_world); v=(v@B[:3,:3].T+B[:3,3])/IN; v=np.stack([v[:,0],v[:,2],-v[:,1]],1); me.calc_loop_triangles(); t=np.empty(3*len(me.loop_triangles),int); me.loop_triangles.foreach_get("vertices",t); T=v[t.reshape(-1,3)]
    m=((T.max(1)>=lo)&(T.min(1)<=hi)).all(1)
    if m.any(): O[o.name]=T[m]
np.savez_compressed(A[1],**O); print("GEOM",{k:len(x) for k,x in O.items()})
