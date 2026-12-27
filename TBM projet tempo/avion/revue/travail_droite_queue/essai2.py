import sys, time; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
M=Modele().geo()
t=time.time(); v=Vue(M,(3,30.5,-340),(1,.05,.15),11,soleil=(.75,.3,.6),ss=1,largeur=1300); v.rend("m_pied2"); print(round(time.time()-t,1)); v.quoi([(300,300),(500,500),(300,600),(700,300),(900,600)])
v=Vue(M,(3,30.5,-340),(1,.05,.15),11,ss=1,largeur=1300); v.rend("m_pied2_plat",plat=True); print(round(time.time()-t,1))
