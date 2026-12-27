import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
M=Modele().geo(); C=M.V[M.F].mean(1); co=tex("TBM960_EMPENNAGE","COMP"); al=tex("TBM960_EMPENNAGE","ALBD")
def pres(p,n=3):
    d=np.linalg.norm(C-np.array(p,float),axis=1); k=np.argsort(d)[:n]
    for i in k: uv=M.UV[M.F[i]].mean(0)[None]; print("  ",M.nds[M.nd[i]],M.mats[M.ma[i]][7:],np.round(C[i],2),"d %.2f"%d[i],"AO/rug/met",np.round(lire(co,uv)[0,:3],2),"couleur",np.round(lire(al,uv)[0,:3]*255).astype(int))
import importlib.util
for nom,p in (("piece de collage",(1.95,47.6,-312.65)),("zone gonflable",(2.2,55,-320.5)),("marge arriere",(2.6,55,-324.0)),("zone gonflable bas",(2.0,50,-315.6)),("embase givre",(-3.0,90.2,-365.2))): print(nom); pres(p)
