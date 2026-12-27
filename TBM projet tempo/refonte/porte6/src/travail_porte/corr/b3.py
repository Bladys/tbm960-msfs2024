from com import *
P,N,m,o=npz("casq")["COQ_CASQUETTE"]; P0=npz("voisins")["COQ_CASQUETTE"][0]
for nm,Q in (("avant",P0),("apres",P)):
    X=Q.reshape(-1,3); X=X[(X[:,0]>20)&(X[:,2]<-108)]; q,e=K.vers_carte(X); d=K.C("porte_pilote").proche(q)[1]
    for y in np.arange(11,18,.5):
        k=(X[:,1]>=y)&(X[:,1]<y+.5)&(d>4)&(d<60)
        if k.any(): print(nm,y,k.sum(),"a",X[k,2].min().round(1),X[k,2].max().round(1),"e",e[k].min().round(1),e[k].max().round(1),"d",d[k].min().round(1),d[k].max().round(1))
Dn=pickle.load(open(C+"mailles.pkl","rb"))["PP_PLACARD"]; Do=pickle.load(open(T+"refonte/porte6/src/travail_porte/mailles.pkl","rb"))["PP_PLACARD"]
for D in (Do,Dn): X=D[0]; print(len(X),X.min(0).round(2),X.max(0).round(2)); k=X[X[:,2]<X[:,2].min()+.35]; print(k[np.argsort(k[:,1])][::max(1,len(k)//14)].round(2).tolist())
