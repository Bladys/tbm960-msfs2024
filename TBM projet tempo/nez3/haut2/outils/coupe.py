# coupes a a = constante : segments des maillages, dessin et bornes
import sys, numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/"
def charge(f):
    z=np.load(f); L={}
    for n in z["noms"]: nom,os_,mod,mat=str(n).split("|"); L[nom]=(z["c_"+nom].astype(float),z["t_"+nom],os_,mod,z["m_"+nom],mat.split(","))
    return L
def coupe(c,t,axe,val):
    d=c[:,axe]-val; T=d[t]; s=(T>0).sum(1); k=np.where((s>0)&(s<3))[0]; S=[]
    for i in k:
        p=[]; q=t[i]
        for a,b in ((0,1),(1,2),(2,0)):
            u,v=T[i,a],T[i,b]
            if (u>0)!=(v>0): w=u/(u-v); p.append(c[q[a]]*(1-w)+c[q[b]]*w)
        if len(p)==2: S.append(p)
    return np.array(S).reshape(-1,2,3)
