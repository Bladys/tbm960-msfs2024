# maillages de la prise de parc trappe ouverte -> npz, puis pose sur la photo 651
import sys, numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
sys.path[:0]=[W+"fus3/coffre", W+"fus3/coffre/src"]
from coupe import charge
import mouvement_fus as MV
D=charge("fus_n.npz"); M=MV.etat(gpu=1.0); OS={"GPU_TRAPPE_PEAU":"GPU_TRAPPE","GPU_TRAPPE_CADRE":"GPU_TRAPPE","GPU_LOQUET_LEVIER":"GPU_LOQUET","GPU_LOQUET_GACHETTE":"GPU_GACHETTE"}; z=np.load("fus_n.npz"); S={}
for k in z.files: S[k]=z[k]
print([k for k in z.files if "GPU" in k][:8])
for o,g in OS.items():
    for k in z.files:
        if k.startswith(o) and z[k].dtype.kind=="f" and z[k].ndim==2 and z[k].shape[1]==3: v=z[k]; m=M[g]; S[k]=v@m[:3,:3].T+m[:3,3]
np.savez("fus_gpu_ouvert.npz",**{k:v for k,v in S.items() if "GPU" in k})
