import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src"); import numpy as np, json, peau as K
np.set_printoptions(suppress=True,linewidth=200,precision=2)
Z=np.load(T+"refonte/porte6/essai_montage/c2/apres.npz"); P=Z["P"]/.0254; M=Z["M"]; m=json.loads(str(Z["meta"])); no=np.array([x["noeud"]+"|"+x["mat"] for x in m])
X=P[no[M]=="SUP_032_01|CKP_VERRE_PARE_SOLEIL"].reshape(-1,3); X=np.unique(X.round(3),axis=0); X=X[X[:,0]>12.5]; q,e=K.vers_carte(X); o=np.argsort(X[:,0]); print("verre visiere"); print(np.c_[X,q,e][o][::max(1,len(o)//30)])
k=(no[M]=="COCKPIT_COQUE|CKP_COQUE"); Y=P[k]; c=Y.mean(1); g=(abs(c[:,0])<16)&(c[:,1]>27)&(c[:,2]<-126)&(c[:,2]>-134)&(c[:,0]>8); Y=Y[g]; print("ancien fixe",len(Y),Y.reshape(-1,3).min(0),Y.reshape(-1,3).max(0)); y=np.unique(Y.reshape(-1,3).round(3),axis=0); q,e=K.vers_carte(y); o=np.argsort(-e); print(np.c_[y,q,e][o][::max(1,len(o)//30)])
