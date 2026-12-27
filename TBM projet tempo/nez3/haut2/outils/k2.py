# course, rapport, pente et bras de levier du verin selon la place de l'oeil arriere
import sys, numpy as np
sys.dont_write_bytecode=True; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/src")
import cotes_train as K
A1=np.array(K.AXE_VERIN,float); print("oeil de tige sorti",np.round(A1,3))
M={s:K.etat(s,None,0,0) for s in (0,.02,.05,.1,.2,.3,.5,.7,.9,1)}
def pt(s): m=M[s]["TRAIN_JAMBE" if "TRAIN_JAMBE" in M[s] else [k for k in M[s] if "JAMBE" in k][0]]; return m[:3,:3]@A1+m[:3,3]
print([k for k in M[0]][:12])
for y,a in ((-19.5,-79.4),(-18.3,-79.0),(-17.8,-78.7),(-17.4,-78.45),(-17.0,-78.2),(-16.7,-78.0),(-16.3,-77.8)):
    o=np.array([-4.3,y,a]); L=[np.linalg.norm(pt(s)-o) for s in sorted(M)]; print((y,a),"rentre %.2f sorti %.2f course %.2f rapport %.3f pente %.1f"%(L[0],L[-1],L[-1]-L[0],L[-1]/L[0],np.degrees(np.arcsin((o[1]-A1[1])/L[-1]))),"monotone",all(np.diff(L)>0))
