import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src")
import file_attente, bpy
import numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def pts(n):
    o=bpy.data.objects[n]; me=o.data; P=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",P); P=P.reshape(-1,3); M=np.array(o.matrix_world); return (P@M[:3,:3].T+M[:3,3])/.0254
P=pts("ISSUE_REBORD"); print("REB",P.min(0).round(2),P.max(0).round(2))
for n in ("CABINE_SIEGES_PASSAGERS","CABINE_SURPIQURES_PASSAGERS"):
    Q=pts(n); print(n,Q.min(0).round(2),Q.max(0).round(2))
    for ax in range(3): pass
    np.save(A[1]+n+".npy",Q)
np.save(A[1]+"REB.npy",P)
