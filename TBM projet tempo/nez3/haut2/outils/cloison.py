import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/outils"); sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/src")
from coupe import *
import cotes_train as K
L=charge(W+"t/train_fin.npz"); N=charge(W+"t/moteur.npz"); print([n for n in N if "CLOISON" in n])
c,t=N["CLOISON_PAREFEU"][:2]; S=coupe(c,t,2,-74.88); q=S.reshape(-1,3); k=(q[:,0]<-4)&(q[:,0]>-8)&(q[:,1]<-12)&(q[:,1]>-24); print("bord de l'ouverture de la cloison a droite :",sorted(set(map(tuple,np.round(q[k][:,:2],2))))[:20])
E=[1e9,-1e9,1e9,-1e9]; pire={}
for s in (1,.9,.75,.6,.5,.4,.3,.22,.15,.11,.08,.06,.04,.02,0):
    M=K.etat(s,None,0,0)
    for n,(c,t,os_,mod,m,mat) in L.items():
        if not n.startswith("VERIN_"): continue
        w=c@M[os_][:3,:3].T+M[os_][:3,3]; S=coupe(w,t,2,-74.88)
        if len(S):
            p=S.reshape(-1,3); a=pire.setdefault(n,[1e9,-1e9,1e9,-1e9]); a[0]=min(a[0],p[:,0].min()); a[1]=max(a[1],p[:,0].max()); a[2]=min(a[2],p[:,1].min()); a[3]=max(a[3],p[:,1].max())
for n,a in pire.items(): print(n,"x %.2f..%.2f y %.2f..%.2f"%tuple(a))
