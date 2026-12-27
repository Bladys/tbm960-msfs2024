# jeu vertical entre la bielle de direction et la peau interieure du capot, par angle
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/outils"); sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/haut2/src")
from coupe import *
import cotes_train as K
L=charge(W+"t/%s.npz"%(sys.argv[1] if len(sys.argv)>1 else "train_c")); N=charge(W+"t/nez.npz")
def hauteur(c,t):
    # peau vue de dessus : pour un point (x,a), y des triangles traverses
    A,B,C=c[t[:,0]],c[t[:,1]],c[t[:,2]]
    def f(x,a):
        d=(B[:,0]-A[:,0])*(C[:,2]-A[:,2])-(C[:,0]-A[:,0])*(B[:,2]-A[:,2]); ok=abs(d)>1e-9; dd=np.where(ok,d,1)
        u=((x-A[:,0])*(C[:,2]-A[:,2])-(C[:,0]-A[:,0])*(a-A[:,2]))/dd; v=((B[:,0]-A[:,0])*(a-A[:,2])-(x-A[:,0])*(B[:,2]-A[:,2]))/dd
        k=ok&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6); return A[k,1]+u[k]*(B[k,1]-A[k,1])+v[k]*(C[k,1]-A[k,1])
    return f
c1,t1=N["CAPOT_INF_INT"][:2]; zone=lambda c,t: t[((c[t][:,:,0].min(1)<-5)&(c[t][:,:,0].max(1)>-14)&(c[t][:,:,2].min(1)<-50)&(c[t][:,:,2].max(1)>-72)&(c[t][:,:,1].max(1)<-20))]
f1=hauteur(c1,zone(c1,t1)); c0,t0=N["CAPOT_INF"][:2]; f0=hauteur(c0,zone(c0,t0))
v,_,os_=L["DIR_BIELLE"][:3]; bas=v[(v[:,1]<np.percentile(v[:,1],60))]
def mesure(v,nom):
    for br in (0,14,16,18,20,21,22,23,24,25,26,27,28):
        M=K.etat(1,None,br,0)[os_]; w=v@M[:3,:3].T+M[:3,3]; m=(1e9,None)
        for i in np.argsort(w[:,1])[:900]:
            y=np.r_[f1(w[i,0],w[i,2]),f0(w[i,0],w[i,2])]; y=y[(y<-21)]
            if len(y): g=w[i,1]-y.max(); m=min(m,(g,tuple(np.round(w[i],2)),tuple(np.round(v[i],2))),key=lambda q:q[0])
        print(nom,br,"jeu %.3f"%m[0],m[1],"local",m[2])
if __name__=="__main__": mesure(v,"bielle")
