import sys, time, json; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
D={}
for f in ("l6","l7"):
    for v in json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue/%s.json"%f))["vues"]: D[v["nom"]]=v
t=time.time(); et={}; M=None
for n in sys.argv[1:]:
    if n=="u_oxy_ouvert": M=Modele().geo(etat={"TRAPPE_OXYGENE":1.0}); v=Vue(M,(-26,-20,-203),(-1,-.1,-.05),18,soleil=(-.75,.35,-.1),ss=2,largeur=1300); v.rend(n); print(n,round(time.time()-t,1),flush=True); M=None; continue
    if M is None: M=Modele().geo()
    q=D[n]; v=Vue(M,tuple(q["centre"]),tuple(q["dir"]),q["large"],soleil=tuple(q.get("soleil",(-.75,.6,.35))),ss=2 if q["large"]<24 else 1,largeur=1300); v.rend("u_"+n[4:]); print(n,round(time.time()-t,1),flush=True)
