import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src"); import numpy as np, json, peau as K
np.set_printoptions(suppress=True,linewidth=200,precision=2)
for s in ("_g","_d"):
    c=K.C("plafond"+s); pb=K.C("pare_brise"+s); l=np.arange(0,c.longueur_mm,2.); q=c.a(l); d=pb.proche(q)[1]
    print(s,"plafond",c.longueur_mm,c.q[0],c.q[-1]); i=np.flatnonzero(np.diff(np.sign(d))); print(" croise pare_brise en l",l[i],q[i],c.p(l[i])); print(" dessus(13.8,-122.3)",K.dessus((1 if s=="_g" else -1)*13.8,-122.3),c.proche(K.dessus((1 if s=="_g" else -1)*13.8,-122.3)[0])); print(d[::25])
Z=np.load(T+"refonte/porte6/essai_montage/c2/apres.npz"); P=Z["P"]/.0254; M=Z["M"]; m=json.loads(str(Z["meta"]))
def g(n): return np.concatenate([P[M==i] for i,x in enumerate(m) if x["noeud"]==n])
for n in ("PP6_MONTANT_G","PP6_PARE_BRISE_G","COQ_PLAFOND","PP6_JOINTS_G"):
    X=g(n).reshape(-1,3); k=(X[:,0]>12.6)&(X[:,0]<14.6)&(X[:,1]>24)&(X[:,2]>-133); Y=X[k]; q,e=K.vers_carte(Y) if len(Y) else (None,None)
    print(n,k.sum()); 
    if len(Y): o=np.argsort(Y[:,2])[::max(1,len(Y)//14)]; print(np.c_[Y[o],q[o],e[o]])
