# par ou l'oeil passe-t-il de l'allee a un point donne ? python chemin.py marge x,y,z ...
import sys, numpy as np
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe","H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/controle"]
from yeux import *; ICI_=os.getcwd(); os.chdir(sys.path[1]); import libre as L; os.chdir(ICI_)
m=int(sys.argv[1]); s=Scene(modele(REF),ETATS["ferme"]); B,C=decor(); s.X=np.concatenate([s.X,B,C]); occ=L.grille(s)
for _ in range(m):
    g=occ.copy()
    for ax in range(3):
        for d in (1,-1): g|=np.roll(occ,d,ax)
    occ=g
occ[0]=occ[-1]=True; occ[:,0]=occ[:,-1]=True; occ[:,:,0]=occ[:,:,-1]=True
D=np.full(occ.size,65535,np.uint16); o=occ.ravel(); n=occ.shape; pas=(n[1]*n[2],n[2],1)
i0=[int(np.ravel_multi_index(tuple(np.floor((np.array(p)-L.LO)/L.PAS).astype(int)),n)) for p in [(-1.5,1.9,-1.0),(1.85,-1.5,-10.9)]]; f=np.array([i for i in i0 if not o[i]]); D[f]=0; k=0
while len(f):
    k+=1; N=[]
    for st in pas:
        for d in (st,-st):
            q=f+d; q=q[~o[q]&(D[q]==65535)]; q=np.unique(q); D[q]=k; N.append(q)
    f=np.concatenate(N)
V=(D<65535).reshape(n); print("volume relie a l'allee %.2f m3"%(V.sum()*L.PAS**3)); np.save("dehors_%d.npy"%m,np.packbits(V))
for t in sys.argv[2:]:
    p=np.array([float(x) for x in t.split(",")]); c=np.argwhere(V[tuple(slice(*(np.floor((p-L.LO)/L.PAS).astype(int)+[[-8],[9]])[:,j]) for j in range(3))])
    if not len(c): print(t,"non relie"); continue
    q=int(np.ravel_multi_index(tuple(np.floor((p-L.LO)/L.PAS).astype(int)-8+c[len(c)//2]),n)); P=[q]
    while D[q]:
        q=next(q+d for st in pas for d in (st,-st) if D[q+d]==D[q]-1); P.append(q)
    Q=np.stack(np.unravel_index(P[::-1],n),1)*L.PAS+L.LO; print(t,"chemin de",len(P),"pas :",Q[::max(1,len(Q)//40)].round(2).tolist())
