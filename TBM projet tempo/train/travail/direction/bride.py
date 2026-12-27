# Centre de la bride de l'amortisseur de shimmy, relu avec la camera calee par l'auteur du corps (vue de dessus de la fonderie)
import json, numpy as np
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/ref/cams_fonderie.json"
J=json.load(open(S)); f=J["f"]; R=np.array(J["cams"]["T"]["R"]); C=np.array(J["cams"]["T"]["C"]); print({k:v for k,v in J.items() if k not in("cams","pts")}); print({k:np.round(v,3).tolist() for k,v in J["pts"].items() if k[0]=="F"})
def inv(u,v,Y=29.15):
    d=R.T@np.array([(u-640)/f,(v-480)/f,1.0]); t=(Y-C[1])/d[1]; p=C+t*d; return p[[0,2]]
def proj(P):
    q=(np.array(P)-C)@R.T; return 640+f*q[0]/q[2],480+f*q[1]/q[2]
for n,(u,v) in dict(F1=(843,499),F2=(723.5,593),F3=(866,643),F0=(808.5,578)).items(): print(n,np.round(inv(u,v),3))
# cercle exterieur de la tete : points du bord releves sur la photo
B=[(465.5,362),(840,365),(655,549),(650,175),(520,230),(787,232),(522,497),(790,492)]
Q=np.array([inv(u,v) for u,v in B]); print("bord tete",np.round(Q,3).tolist())
A=np.c_[2*Q,np.ones(len(Q))]; b=(Q**2).sum(1); s=np.linalg.lstsq(A,b,rcond=None)[0]; r=np.sqrt(s[2]+s[0]**2+s[1]**2); print("centre tete",np.round(s[:2],3),"rayon",round(r,3),"residus",np.round(np.linalg.norm(Q-s[:2],axis=1)-r,3))
F0=inv(808.5,578); d=F0-s[:2]; print("axe amortisseur / centre de la tete",np.round(d,3),"r",round(float(np.hypot(*d)),3),"angle depuis X",round(float(np.degrees(np.arctan2(d[1],d[0]))),2))
