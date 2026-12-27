import sys; A=sys.argv[sys.argv.index("--")+1:]
import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
o=bpy.data.objects["SAUMON_WINGLET"]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; c=np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3)
np.savez(A[1],c=c,t=t); print("RES dump",len(c),len(t))
