import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
import bord as B, numpy as np
k=(np.abs(B.c[:,0])<8)&(B.c[:,2]<-340)&(B.c[:,2]>-385); B.F=B.F[k]; B.P=B.P[k]; B.c=B.c[k]
for a in (-358.0,-360.6,-363.0):
    y=np.arange(25.6,27.6,.05); x,q=B.touche(y,np.full(len(y),a),1); print("a",a,[(round(float(u),2),round(float(w),2)) for u,w in zip(y,x)])
