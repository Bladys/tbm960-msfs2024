import sys; W=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode=True; sys.path[:0]=[W+"/commun",W+"/aile"]
import bpy, numpy as np, cotes_aile as G
np.set_printoptions(suppress=True,precision=3,linewidth=220)
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def lit(n):
    o=bpy.data.objects[n]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; return np.stack([c[:,0],c[:,2],-c[:,1]],1)/.0254, me
for n in ("AILE_EXTRADOS","AILE_DOUBLURE_HAUTE"):
    P,me=lit(n); m=(P[:,0]>199)&(P[:,0]<239)&(np.abs(P[:,2]-G.AILERON_H(P[:,0]))<.12); Q=P[m]; Q=Q[np.argsort(Q[:,0])]; print(n,len(Q))
    for q in Q[:40]: print("  x %.2f y-skin %+.3f a-AILERON_H %+.4f"%(q[0], q[1]-float(G.y_haut(q[0],q[2])), q[2]-float(G.AILERON_H(q[0]))))
