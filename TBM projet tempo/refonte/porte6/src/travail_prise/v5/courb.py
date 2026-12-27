# rayon de courbure le plus serre (mm) aux deux bouts du bossage, creux (pli) et bosse
import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.dont_write_bytecode=True; sys.path.insert(0,T+"refonte/porte6/src"); import numpy as np
import pieces6_prise_v3 as P3, pieces6_prise as PR
def f(P,nom):
    x=np.arange(292,536,1.5); c=P.coupe(); sc=np.linspace(.5,sum(c["L"])-.5,140); b=c.get("ks") or [0,sc[-1]*0+np.interp(2,c["v"],np.r_[0,np.cumsum(np.repeat(np.array(c["L"])/600,600))]),np.interp(3,c["v"],np.r_[0,np.cumsum(np.repeat(np.array(c["L"])/600,600))]),sum(c["L"])]
    v=np.interp(sc,b,[1,2,3,4]); X,V=np.meshgrid(x,v,indexing="ij"); S=P.surface(X,V).reshape(*X.shape,3)*25.4; e=P._forme(x)
    Su,Sv=np.gradient(S,axis=0),np.gradient(S,axis=1); N=np.cross(Su,Sv); N/=np.linalg.norm(N,axis=2)[...,None]; w=P._repere(P._lit(np.array([387.])))[1][0]; N*=np.sign((N@w).mean()); Nu,Nv=np.gradient(N,axis=0),np.gradient(N,axis=1)
    E,F,G=(Su*Su).sum(2),(Su*Sv).sum(2),(Sv*Sv).sum(2); L,M,Q=-(Su*Nu).sum(2),-(Su*Nv).sum(2),-(Sv*Nv).sum(2); D=E*G-F*F; H=(E*Q-2*F*M+G*L)/2/D; Kk=(L*Q-M*M)/D; r=np.sqrt(np.maximum(H*H-Kk,0)); k1,k2=H+r,H-r
    o=[]
    for a,b_ in ((.02,.15),(.15,.35),(.35,.6),(.6,.85)):
        for bas in (1,0):
            g=(e>a)&(e<b_)&((x<390) if bas else (x>390)); g[:3]=g[-3:]=False; o.append("%s e %.2f-%.2f pli %.0f bosse %.0f"%("bas" if bas else "haut",a,b_,1/max(k1[g][:,2:-2].max(),1e-4),1/max(-k2[g][:,2:-2].min(),1e-4)))
    print(nom,"\n   "+"\n   ".join(o))

f(P3,"v3"); f(PR,"v4")
