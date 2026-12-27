import sys; sys.dont_write_bytecode=True
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.path[:0]=[W+"/commun",W+"/aile",W+"/travail/aile/integration/volets/outils"]
import numpy as np, cotes_aile as G
from jeu_karman import rayon
R=G.RAIL_I; print("O",R.O,"x",R.x)
def surf(s,t,face="h"):
    h=400.0
    for _ in range(12):
        P=R.pt(s,h,t); h+= (float((G.y_haut if face=="h" else G.y_bas)(float(P[0]),float(P[2])))-float(P[1]))/G.H_VOLET[1]*25.4
    return R.pt(s,h,t),h
print("s : t du karman (gap 0) au dessus -1mm, -4mm, -10mm, et h de la peau")
for s in list(range(120,430,15)):
    L=[]
    for d in (1,4,8,14):
        t=-60.0
        for _ in range(12):
            P,h=surf(s,t); Q=R.pt(s,h-d,t); k,n=rayon(float(Q[1]),float(Q[2]))
            if k is None: break
            t-= (float(Q[0])-k)*25.4/G.U_VOLET[0]*.9
            if abs(t)>200: break
        L.append("%7.1f %s"%(t,(n or "").replace("CTX_KARMAN_","")[:14]) if k is not None else "rien")
    P,h=surf(s,-60); B,hb=surf(s,-60,"b"); print(s,"a %.2f x %.2f y %.2f h %.1f hb %.1f"%(P[2],P[0],P[1],h,hb),L)
