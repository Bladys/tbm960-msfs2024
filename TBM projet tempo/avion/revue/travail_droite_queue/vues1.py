import sys, time; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
M=Modele().geo(); t=time.time()
S=dict(ss=1,largeur=1400)
def f(nom,c,d,l,sol,**k):
    q=k.pop("quoi",None); v=Vue(M,c,d,l,soleil=sol,**{**S,**k}); v.rend(nom); print(nom,round(time.time()-t,1),flush=True)
    if q: v.quoi(q)
f("m_boudin_bas_g",(3,46,-312),(1,.1,.15),18,(.75,.5,.4),quoi=[(300,300),(700,500),(900,400),(1000,600)])
f("m_boudin_bas_d",(-3,46,-312),(-1,.1,.15),18,(-.75,.5,.4))
f("m_haut_g",(2,98,-376),(1,.1,-.1),30,(.75,.5,-.2))
f("m_haut_d",(-2,98,-376),(-1,.1,-.1),30,(-.75,.5,-.2))
f("m_corne_prof_g",(94,29,-364),(.3,.5,.75),18,(.5,.7,.6))
f("m_cone_dessous",(0,14,-385),(.15,-1,-.15),50,(.3,-.8,-.3))
