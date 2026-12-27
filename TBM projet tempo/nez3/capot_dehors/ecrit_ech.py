# ecrit les tables ajustees dans pieces_capot.py et remesure les residus
import aj_g2 as A, numpy as np, re
from commun import *
import aj_d as D
r0,_,_=A.ecarts(A.p0); A.dit("gauche livre ",r0)
p=np.load(MOI+"/aj_g2.npy"); CU=A.ecrit(p)
AG=[tuple(round(float(v),2) for v in q) for q in PC.AXE_ECH[1]]; AG[0]=(9.42,16.71,-.55)
HG=([0,1,2.5,5,7.5,10,14,19,26],[4.45,4.38,3.75,3.62,3.49,3.32,3.22,3.26,3.44]); LG=([0,1,2.5,5,7.5,10,14,19,26],[4.45,4.38,3.75,3.78,4.02,4.17,4.15,4.10,4.05])
CG=[tuple(round(float(v),2) for v in q) for q in CU[:12]]+[(23.90,29.93),(23.72,30.05),(23.50,30.11),(22.83,30.26)]
D.ecrit(D.p0); e,_=D.ec(D.p0); print("droit livre rms %.2f moy %.2f max %.2f"%(np.sqrt((e**2).mean()),e.mean(),abs(e).max()))
q=np.load(MOI+"/aj_d.npy"); D.ecrit(q); AD=[tuple(round(float(v),2) for v in z) for z in PC.AXE_ECH[-1]]
HD=([0,1,2.5,5,7.5,10,14,19,26],[4.45,4.38,3.75,3.63,3.57,3.48,3.24,2.98,2.80]); LD=([0,1,2.5,5,7.5,10,14,19,26],[4.45,4.38,3.80,3.68,3.72,3.95,4.02,4.0,4.0])
PC.AXE_ECH={1:AG,-1:AD}; PC.HAUT_ECH={1:HG,-1:HD}; PC.LARG_ECH={1:LG,-1:LD}; PC.COUPE_ECH={1:CG,-1:PC.COUPE_ECH[-1]}
# residus avec les tables arrondies
A.ecrit=lambda p: np.array(PC.COUPE_ECH[1]); D.ecrit=lambda p: None
r,R,BO=A.ecarts(p); A.dit("gauche ecrit ",r); e,_=D.ec(q); print("droit ecrit rms %.2f moy %.2f max %.2f"%(np.sqrt((e**2).mean()),e.mean(),abs(e).max()))
f=MOI+"/src/pieces_capot.py"; t=open(f,encoding="utf-8",newline="").read(); L=t.split("\n"); nl="\r" if L[0].endswith("\r") else ""
fm=lambda T:"["+", ".join("("+", ".join(("%.2f"%v).rstrip("0").rstrip(".").replace("-0.","-.").replace("0.",".",1) if abs(v)<1 and v else "%g"%v for v in q)+")" for q in T)+"]"
fl=lambda T:"["+", ".join("%g"%v for v in T)+"]"
i=next(i for i,l in enumerate(L) if l.startswith("AXE_ECH = ")); c=L[i][L[i].index("]}")+2:].rstrip("\r")
L[i]="AXE_ECH = {1: %s, -1: %s}      # (x, s, y)"%(fm(AG),fm(AD))+nl
i=next(i for i,l in enumerate(L) if l.startswith("LARG_ECH, HAUT_ECH, EXPO_ECH")); X=HG[0]
L[i]="LARG_ECH, HAUT_ECH, EXPO_ECH = {1: (%s, %s), -1: (%s, %s)}, {1: (%s, %s), -1: (%s, %s)}, ([0, 11], [2, 2.10])      # longueur le long de l'axe : demi-largeur, demi-hauteur, exposant"%(fl(X),fl(LG[1]),fl(X),fl(LD[1]),fl(X),fl(HG[1]),fl(X),fl(HD[1]))+nl
i=next(i for i,l in enumerate(L) if l.startswith("COUPE_ECH = ")); L[i]="COUPE_ECH = {1: %s, -1: %s}      # (x, s) : coupe en creux, puis bout tronque"%(fm(CG),fm(PC.COUPE_ECH[-1]))+nl
i=next(i for i,l in enumerate(L) if l.startswith("# Tube droit : [M] ajuste sur N961PG"))
L.insert(i+1,"# [M] Reprise d'aout : coude aminci (demi-coupe 3,3 a 3,7 in au passage de la peau, 4,4 avant), qui laisse le jour noir devant et dessous. Gauche : silhouettes de JU-CO, 98wab3, N330KT et N960DH (0,1 a 0,2 in pres) et bord de sortie sur six images de la video"+nl)
L.insert(i+2,"# (1171,0 a 1174,0 s, 0,1 a 0,3 in pres) : le tube monte de 0,25 in vers s 18 et de 0,5 in au bout, sa bouche avance de 0,5 a 0,9 in. Droit : N961PG (0,1 in pres), hauteur et bouche inchangees."+nl)
open(f,"w",encoding="utf-8",newline="").write("\n".join(L))
