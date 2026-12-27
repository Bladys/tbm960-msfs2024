import sys, time; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
M=Modele().geo(); t=time.time()
A={"t_grille_d":((-13,-2,-285),(-1,-.15,.1),18,(-.7,.55,.4)),
"t_fente_rouge":((2,28.5,-309),(1,.35,.1),9,(.75,.6,.3)),
"t_ruban_tablier":((3,26.5,-352),(.5,1,.1),14,(.6,.8,.3)),
"t_poignee_issue":((-24,13,-158),(-1,.15,.05),16,(-.75,.55,.3)),
}
for n in sys.argv[1:]:
    c,d,l,s=A[n]; v=Vue(M,c,d,l,soleil=s,ss=2,largeur=1300); v.rend(n); print(n,round(time.time()-t,1),flush=True)
