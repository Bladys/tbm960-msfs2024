import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/src")
import numpy as np, file_attente
from pieces_fus_porte_pilote import *
for pas,tol,fin in ((3.2,.018,.55),(3.6,.022,.6),(4.0,.025,.6),(4.0,.03,.6),(3.4,.02,.55),(3.0,.016,.55)): print(pas,tol,fin,len(pas_s(pas=pas,tol=tol,fin=fin)))
