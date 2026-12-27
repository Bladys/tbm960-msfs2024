# objets proches des ecopes : profondeur minimale sous la peau, par tranche de s
from commun import *
M=np.load(MOI+"/t/m.npz")
def prof(P):      # profondeur sous la peau (distance au contour de la section)
    s=-3.85-P[:,2]; out=np.zeros(len(P)); 
    for k in np.unique(np.round(s*2)/2):
        i=np.abs(s-k)<=.251; d=PC.demi(round(float(np.clip(k,.3,73)),3)); q=np.c_[np.abs(P[i,0]),P[i,1]]; out[i]=dpoly(q,d,False)
    return out
sauf=("CAPOT","PORTE","BANDE","VIROLE")
for c,(a,b) in ((1,(12,29)),(-1,(18,35))):
    print("cote",c)
    for k in M.files:
        if not k.startswith("v:") or k[2:].startswith(sauf): continue
        V=M[k]; T=M["t:"+k[2:]]; 
        if len(T)==0: continue
        W_=np.vstack([V,V[T].mean(1)]); s=-3.85-W_[:,2]; i=(W_[:,0]*c>4)&(W_[:,1]>-12.3)&(W_[:,1]<-2.6)&(s>a)&(s<b)
        if not i.any(): continue
        P=W_[i]; d=prof(P); s=s[i]
        if d.min()>5: continue
        L=[]
        for s0 in range(a,b,2):
            j=(s>=s0)&(s<s0+2)
            if j.any() and d[j].min()<5: h=np.argmin(np.where(j,d,99)); L.append("s%d:%.2f(y%.1f)"%(s0,d[h],P[h,1]))
        print("  %-28s"%k[2:]," ".join(L))
