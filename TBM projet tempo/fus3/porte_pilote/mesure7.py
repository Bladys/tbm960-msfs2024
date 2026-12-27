import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/src")
import numpy as np, file_attente
from pieces_fus_porte_pilote import *
np.set_printoptions(precision=2,suppress=True,linewidth=170)
for s in S_RECEPT:
    s=np.array([s]); PR=retour(habit(s),K.point(au(s)[0])[:,1])[0]; print("s",s,"section (e,d)",np.round(PR,2).tolist())
    H=np.array([[np.interp(RANG_BANDE,np.arange(len(PR)),PR[:,0]),np.interp(RANG_BANDE,np.arange(len(PR)),PR[:,1])]]+[p for i,p in enumerate(PR) if i>RANG_BANDE]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(H,axis=0),axis=1))]; print("  bande depuis",H[0].round(2),"longueurs cumulees",L.round(2).tolist(),"a (e,d)",H.round(2).tolist())
