import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src")
import file_attente
import numpy as np
import pieces_fus_cabine as K
T=K.T; k=T.Carte(-60); q=K.ouverture(k,"vitre_droite"); P=k.point(q); print("carte",np.round(q[:4],2).tolist()); print("y",P[:,1].min(),P[:,1].max(),"a",P[:,2].min(),P[:,2].max()); i=int(np.argmax(P[:,1]))
for d in ((.7,0),(0,.7),(-.7,0),(0,-.7)): print(d,np.round(k.point(q[i:i+1]+d)[0]-P[i],2))
