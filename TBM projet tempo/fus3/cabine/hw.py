import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/cabine/src")
import file_attente
import numpy as np
import pieces_fus_cabine as K
S=K.S
for y in (17.1,10.1,3.1,-3.9):
    a=-245.9; print(y, "paroi soute x", round(float(np.asarray(S.flanc(np.array([y]),np.array([a]),1,float(K.d_soute(y,a)))).ravel()[0]),2), "retenu", min(abs(float(np.asarray(S.flanc(np.array([y]),np.array([a]),1,float(K.d_soute(y,a)))).ravel()[0]))+.05,19.6))
