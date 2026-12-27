import sys, time; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
M=Modele().geo(); t=time.time()
S=dict(ss=2,largeur=1300)
def f(nom,c,d,l,sol,**k):
    q=k.pop("quoi",None); sa=k.pop("sans",()); v=Vue(M,c,d,l,soleil=sol,**{**S,**k}); v.rend(nom,sans=sa); print(nom,round(time.time()-t,1),flush=True)
    if q: v.quoi(q)
A={
"n_encoche_d":((-3,95.5,-384),(-1,-.03,.15),10,(-.75,.5,.2)),
"n_encoche_g":((3,95.5,-384),(1,-.03,.15),10,(.75,.5,.2)),
"n_givre":((-3,90.2,-364.6),(-1,.1,.2),12,(-.75,.5,.3)),
"n_boudin_bord":((3,58,-324),(1,.1,.1),9,(.75,.5,.3)),
"n_tablier_ar":((3,28,-366),(1,.35,-.5),14,(.75,.6,-.3)),
"n_cone_dessous":((0,12,-386),(.05,-1,-.1),34,(.3,-.8,-.3)),
"n_cone_g":((6,14,-385),(1,-.25,-.1),40,(.7,.3,-.2)),
"n_filets_d":((-22,2,-262),(-1,.05,0),24,(-.75,.5,.3)),
"n_plan_bout_g":((90.3,29,-367),(-.25,.5,.8),9,(.5,.7,.6)),
"n_racine_plan":((9,20,-372),(.6,.5,.5),30,(.6,.7,.4)),
"n_oxy":((-26,-20,-203),(-1,-.1,-.1),16,(-.75,.3,-.3)),
"n_avant_d":((-22,2,-88),(-1,.05,.1),44,(-.75,.5,.3)),
}
for n in sys.argv[1:]: f(n,*A[n][:4])
