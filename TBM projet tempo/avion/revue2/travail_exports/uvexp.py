# erreur de texture des niveaux exportes contre le niveau 0 : la position (u,v) au meme point de la peau, a normale egale
from gl import *
from scipy.spatial import cKDTree
rs=np.random.RandomState(4)
def ech(p,n,uvk):
    P,I,U=p['P'].astype(float),p['I'],p[uvk].astype(float);c=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);a=np.linalg.norm(c,axis=1)/2
    if a.sum()<=0: return None
    k=rs.choice(len(I),n,p=a/a.sum());q=rs.rand(n,2);s=np.sqrt(q[:,0]);w=np.stack([1-s,s*(1-q[:,1]),s*q[:,1]],1)
    return np.einsum('kj,kjd->kd',w,P[I[k]]),np.einsum('kj,kjd->kd',w,U[I[k]]),c[k]/(2*a[k][:,None]),a.sum()
def regroupe(m,l):
    R={}
    for p in G(m,l).prims({}):
        import re
        k=(re.sub(r'_L\d$','',re.sub(r'_\d$','',re.sub(r'_L\d$','',p['noeud']))),p['mat']);R.setdefault(k,[]).append(p)
    return R
p=G('TRAIN',4).prims({})[0];uvk=[k for k in p if k.lower().startswith('uv') or 'TEX' in k.upper()][0];print('cles',list(p),uvk)
for m,L in (('FUSELAGE',(1,2)),('CAPOT',(1,2)),('TRAIN',(1,2)),('HELICE',(1,2))):
    R0=regroupe(m,0)
    for l in L:
        for k,ps in regroupe(m,l).items():
            if k not in R0: continue
            A=[ech(q,int(400+3e4*min(1,1)),uvk) for q in R0[k]];A=[x for x in A if x];S=sum(x[3] for x in A)
            if S<.02: continue
            A=[ech(q,max(300,int(9e5*x[3]/max(S,1))) if S>1 else int(3e5*x[3]/S)+300,uvk) for q,x in zip(R0[k],A)]
            P0,U0,N0=[np.concatenate([x[i] for x in A]) for i in range(3)];T=cKDTree(np.c_[P0,N0*.03])
            B=[ech(q,6000,uvk) for q in ps];B=[x for x in B if x]
            for x in B[:]:
                d,i=T.query(np.c_[x[0],x[2]*.03],k=6);e=np.linalg.norm(U0[i]-x[1][:,None],axis=2).min(1);ok=d[:,0]<.02
                bad=ok&(e>.012)
                if bad.mean()*x[3]>.004: c=x[0][bad]*39.37;print(m,l,k,'surface %.2f m2, texture prise a plus de .012 de sa place : %.0f cm2 (>.03 : %.0f cm2), centre %s etendue %s'%(x[3],bad.mean()*x[3]*1e4,(ok&(e>.03)).mean()*x[3]*1e4,np.round(np.median(c,0)),np.round(np.percentile(c,95,0)-np.percentile(c,5,0))),flush=True)
print('fin')
