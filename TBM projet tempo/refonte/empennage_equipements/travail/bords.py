"""chaines d'aretes libres d'une piece :  bords.py <npz> <piece>"""
import sys, numpy as np
Z=np.load(sys.argv[1]); P,K=Z["P"].astype(float),Z["K"]; noms=[str(x).split("|")[0] for x in Z["noms"]]
for n in sys.argv[2:]:
    T=P[K==noms.index(n)]; q=np.round(T.reshape(-1,3)/1e-4).astype(np.int64); _,i0,u=np.unique(q,axis=0,return_index=True,return_inverse=True); X=T.reshape(-1,3)[i0]; f=u.reshape(-1,3); e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); s,inv,c=np.unique(np.sort(e,1),axis=0,return_inverse=True,return_counts=True); b=s[c==1]
    v={};
    for a,d in b: v.setdefault(a,[]).append(d); v.setdefault(d,[]).append(a)
    vu=set(); print(n)
    for a in v:
        if a in vu: continue
        pile=[a]; C=[]
        while pile:
            z=pile.pop()
            if z in vu: continue
            vu.add(z); C.append(z); pile+=v[z]
        Y=X[C]; print("   chaine %3d points  x %.2f..%.2f  y %.2f..%.2f  a %.2f..%.2f"%(len(C),*np.stack([Y.min(0),Y.max(0)],1).ravel()))
