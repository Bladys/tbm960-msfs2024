import sys; D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe"; sys.path.insert(0,D); sys.dont_write_bytecode=True
import numpy as np, yeux as Y
from yeux import *
R_=modele(REF); r=Scene(R_); N_=modele(os.path.join(A,"projet","model")); n=Scene(N_); m=absentes(r,n); aire=np.linalg.norm(r.N,axis=1)/2
def cherche(p,nn,node):
    a,b,c=n.X[:,0],n.X[:,1],n.X[:,2]; N=n.N/np.maximum(np.linalg.norm(n.N,axis=1),1e-12)[:,None]; d=((p-a)*N).sum(1); ok=(abs(d)<.004)&(N@nn>.8)
    i=np.nonzero(ok)[0]; q=p-d[i,None]*N[i]; e=np.stack([(np.cross(y[i]-x[i],q-x[i])*N[i]).sum(1)/np.maximum(np.linalg.norm(y[i]-x[i],axis=1),1e-9) for x,y in((a,b),(b,c),(c,a))],1).min(1); j=i[e>-.0005]
    return [(n.node[k],round(float(d[k])*1000,2)) for k in j[np.argsort(abs(d[j]))][:3]]
S,k,t=vues(R_,ETATS["ouvert"],m); i=np.nonzero(k>=5)[0]; i=i[np.argsort(-aire[i]*k[i])]; print(len(i),aire[i].sum()*1e4)
np.savez("q80.npz",i=i,k=k[i])
for x in i[:45]: print(r.node[x],r.X[x].mean(0).round(3).tolist(),"%.2f cm2"%(aire[x]*1e4),int(k[x]),"| dans le nouveau :",cherche(r.X[x].mean(0),r.N[x]/np.linalg.norm(r.N[x]),r.node[x]))
