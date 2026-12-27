"""prof.py : bout de la feuille du pare-soleil gauche contre pb_M : recul utile vers l'interieur le long de la feuille"""
import numpy as np, croise
g={}; exec(open("croise.py",encoding="utf8").read().split('if __name__')[0],g); from scipy.spatial import cKDTree
K=g["coque"]("b"); c=K[("COQ_PLAFOND","pb_M")]; F={k:t for k,t in K.items() if k[0]=="SUP_032_01" and k[1].startswith("feuille")}
A=np.concatenate([t.reshape(-1,3) for t in F.values()]); m=A.mean(0); w=np.linalg.svd(A-m,full_matrices=False)[2]; ax=w[0]*np.sign(w[0][0]); s=(A-m)@ax; print("axe",ax.round(3),"longueur %.2f po"%np.ptp(s),"bout",A[s.argmax()].round(2),"dims",[np.ptp((A-m)@v).round(2) for v in w])
def pts(T,n=8): i,j=np.meshgrid(np.arange(n+1),np.arange(n+1)); q=i+j<=n; a,b=i[q]/n,j[q]/n; return (T[:,None,0]+a[None,:,None]*(T[:,1]-T[:,0])[:,None]+b[None,:,None]*(T[:,2]-T[:,0])[:,None]).reshape(-1,3)
sel=c[np.linalg.norm(c.mean(1)-[15.6,27.9,-128.8],axis=1)<3]; d=cKDTree(pts(sel,14)); smax,smin=s.max(),s.min(); L=smax-smin
for mm in (0,3,5,7,9,12,15):
    r=mm/25.4; N={}
    for k,t in F.items(): u=((t-m)@ax-smin)/L; N["/".join(k)]=t-ax*(r*np.clip((u-.75)/.25,0,1))[...,None]
    print(mm,"mm : ecart %.2f mm"%(min(d.query(pts(t))[0].min() for t in N.values())*25.4)); g["rapport"]({(k,""):t for k,t in N.items()},{"pb_M":c},"recul %d"%mm)
