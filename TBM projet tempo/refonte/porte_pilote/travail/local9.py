import sansbl, sys, numpy as np
import pieces_fus_porte_pilote as M
for j in range(5):
    C=[(j,0.),(j,.5),(j,1.),(j,1.5),(j,2.)]; print(j,[np.round(M.K.point(M.bord5([c],np.array([-.35]),np.array([-.35]),0.),np.array([-.35]))[0],1).tolist() for c in C])
