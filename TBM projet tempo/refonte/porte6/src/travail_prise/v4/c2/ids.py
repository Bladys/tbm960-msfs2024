import pickle,numpy as np
D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v4/"
A=pickle.load(open(D+"c2/neuf.pkl","rb"))["PP_GARNITURE_HAUT"]; C=pickle.load(open(D+"c2/topo.pkl","rb"))["C"]; P=np.load(D+"ctl/pocket_v.npy"); v=np.stack([A["v"][:,0],A["v"][:,2],-A["v"][:,1]],1)/.0254; r=[]
for i in np.unique(C):
    p=v[A["t"][C==i]].reshape(-1,3); q=p[::max(1,len(p)//60)]; d=np.linalg.norm(q[:,None]-P[None],axis=2).min(1).max()*25.4
    r.append((d,(C==i).sum(),i,np.linalg.norm(p-P.mean(0),axis=1).min()))
c=sorted([x for x in r if x[0]<.05],key=lambda x:-x[1]); print("creux",c); s=min([x for x in r if x[0]>=.05 and x[1]>3000],key=lambda x:x[3]); print("surface",s); assert len(c)==2
pickle.dump((int(c[0][2]),int(c[1][2]),int(s[2])),open(D+"c2/ids.pkl","wb"))
