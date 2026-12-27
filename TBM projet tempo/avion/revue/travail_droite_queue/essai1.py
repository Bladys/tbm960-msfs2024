import sys, time; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
t=time.time(); M=Modele(); print([ (a["name"]) for a in M.g["animations"]]); M.geo(); print(len(M.F), M.V.min(0), M.V.max(0), round(time.time()-t,1)); t=time.time()
v=Vue(M,(0,29,-352),(1,-.06,.15),26,soleil=(.75,.5,.3)); v.rend("m_pied_dir"); print(round(time.time()-t,1)); v.quoi([(231,560),(400,566),(635,577),(800,585),(1096,600),(300,540),(500,572),(900,592)])
