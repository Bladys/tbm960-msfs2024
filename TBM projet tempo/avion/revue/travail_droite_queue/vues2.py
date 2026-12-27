import sys, time; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
M=Modele().geo(); t=time.time()
S=dict(ss=1,largeur=1400)
def f(nom,c,d,l,sol,**k):
    q=k.pop("quoi",None); v=Vue(M,c,d,l,soleil=sol,**{**S,**k}); v.rend(nom); print(nom,round(time.time()-t,1),flush=True)
    if q: v.quoi(q)
A={
"m_haut_d":((-2,98,-376),(-1,.1,-.1),30,(-.75,.5,-.2)),
"m_corne_prof_g":((94,29,-364),(.3,.5,.75),18,(.5,.7,.6)),
"m_cone_dessous":((0,14,-385),(.15,-1,-.15),50,(.3,-.8,-.3)),
"m_quille_d":((-8,-2,-345),(-1,.05,.25),60,(-.75,.4,.3)),
"m_quille_ar_g":((8,0,-345),(1,-.1,-.6),60,(.75,.4,-.5)),
"m_grille_d":((-12,12,-300),(-1,.05,0),40,(-.75,.5,.3)),
"m_karman_ar_d":((-22,-20,-215),(-.8,-.2,-.6),34,(-.6,.5,-.5)),
"m_karman_ar_g":((22,-20,-215),(.8,-.2,-.6),34,(.6,.5,-.5)),
}
for n in sys.argv[1:]: f(n,*A[n])
