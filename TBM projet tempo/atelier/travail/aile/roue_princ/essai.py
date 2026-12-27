import sys
sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun')
import chemin, file_attente
import numpy as np, pieces_aile_roue_princ as R, geo
p=R.jante_ext(); v=np.round(p.v,6); r=np.hypot(v[:,0],v[:,1]); a=np.degrees(np.arctan2(v[:,1],v[:,0]))
for z,rr,aa in ((2.04,4.84,45.1),(2.3,4.65,-149.9),(.671,3.56,150.1)):
    k=np.nonzero((abs(v[:,2]-z)<1e-3)&(abs(r-rr)<1e-3)&(abs(a-aa)<.02))[0]
    for i in k: print(i,repr(p.v[i]),v[i], v[i].dtype)
    q=p.T(np.eye(4)); q.v=v; h=q.T(R.JANTE).v[k]; print(np.array(h)); print(np.float32(h*.0254).tolist())
print(p.v.dtype, p.v.shape)
