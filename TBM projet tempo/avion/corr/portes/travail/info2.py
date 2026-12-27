import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/portes/src/fuselage")
import numpy as np, math
import cotes_fuselage as F
import pieces_fus_porte_cabine as PC, mouv_fus_porte_cabine as MV
print("Y_PL",PC.Y_PL,"XPL",PC.XPL(np.array([-230.,-236.4,-238,-239,-240.15,-241])))
for a in (-236.4,-237.5,-238.5,-239.45,-240.15):
    E,t,n,l=MV.seuil(np.array([a])); print("seuil",a,np.round(E[0],3),np.round(t[0],3),np.round(n[0],3),np.round(l,3))
c,w,s=PC._trajet(PC.S_BAS_AR,PC.S_TAB_AR,[])
for v in s[:22]:
    p=[PC.pts(np.array([v]),e,d)[0] for e,d in ((.13,-2.92),(.13,-2.67),(-.05,-2.42),(-.05,-1.43),(1.15,-2.75))]; print("s %.2f"%v, " fb %.2f fr %.2f"%(PC._sur(PC.f_ba,np.array([v]))[0],PC._sur(PC.f_ar,np.array([v]))[0]), *[np.round(q,2) for q in p])
