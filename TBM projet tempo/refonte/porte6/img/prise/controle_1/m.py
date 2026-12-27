import sys,pickle,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; D=T+"refonte/porte6/img/prise/controle_1/"
a,b=pickle.load(open(D+"dump.pkl","rb"))
def H(V): return np.stack([V[:,0],V[:,2],-V[:,1]],1)/.0254   # inches x,y,a
def mm(V): return H(V)*25.4
def weld(V,F,tol=0.02):
    P=mm(V); key=np.round(P/tol).astype(np.int64)
    _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
    return P[first],[[int(inv[i]) for i in f] for f in F]
def edges(F):
    E={}
    for fi,f in enumerate(F):
        for k in range(len(f)):
            u,v=f[k],f[(k+1)%len(f)]
            if u!=v: E.setdefault((min(u,v),max(u,v)),[]).append((fi,u<v))
    return E
def comps(F,n):
    p=list(range(n))
    def f(x):
        while p[x]!=x: p[x]=p[p[x]]; x=p[x]
        return x
    for q in F:
        r=f(q[0])
        for v in q[1:]: p[f(v)]=r
    return np.array([f(q[0]) for q in F])
def fn(P,F):
    N=[];A=[];C=[]
    for q in F:
        X=P[q]; c=X.mean(0); n=sum(np.cross(X[k]-c,X[(k+1)%len(q)]-c) for k in range(len(q)))/2
        l=np.linalg.norm(n); N.append(n/max(l,1e-12)); A.append(l); C.append(c)
    return np.array(N),np.array(A),np.array(C)
