import sys, time; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
M=Modele().geo(); t=time.time()
A={
"o_quille_pied_d":((-7,-9,-300),(-1,-.1,.1),12,(-.75,.5,.3)),
"o_quille_pied_g":((7,-9,-300),(1,-.1,.1),12,(.75,.5,.3)),
"o_conge_dessus":((9,22,-355),(.15,1,.1),22,(.5,.8,.4)),
"o_vis_tablier":((2,27,-360.5),(1,.2,-.2),5,(.75,.6,-.2)),
"o_bande_cone_g":((6,20,-362),(1,.4,-.2),24,(.75,.6,-.2)),
"o_dorsale":((2,38,-285),(1,.25,.1),50,(.75,.6,.3)),
"o_pied_deriv_d":((-3,30.5,-340),(-1,.05,.15),11,(-.75,.3,.6)),
}
for n in sys.argv[1:]:
    c,d,l,s=A[n]; v=Vue(M,c,d,l,soleil=s,ss=2 if l<30 else 1,largeur=1300); v.rend(n); print(n,round(time.time()-t,1),flush=True)
    if n.startswith("o_quille"): v.quoi([(200,300),(400,300),(600,300),(800,300),(1000,300),(300,450),(650,450),(1000,450),(300,600),(650,600),(1000,600)])
