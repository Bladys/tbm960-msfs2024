from gl import *
from scipy.spatial import cKDTree
for n in ('IMMAT_G','IMMAT_D'):
    p0=[p for p in G('FUSELAGE',0).prims({}) if p['noeud']==n]
    if not p0: print(n,'absent LOD0');continue
    p0=p0[0];print(n,'LOD0 tri',len(p0['I']),'uv',np.round(p0['uv'].min(0),3),np.round(p0['uv'].max(0),3),'z po',np.round([p0['P'][:,2].min()*39.37,p0['P'][:,2].max()*39.37],1),'y',np.round([p0['P'][:,1].min()*39.37,p0['P'][:,1].max()*39.37],1))
    rs=np.random.RandomState(1)
    def ech(p,k):
        P,I,U=p['P'].astype(float),p['I'],p['uv'].astype(float);a=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1);t=rs.choice(len(I),k,p=a/a.sum());q=rs.rand(k,2);s=np.sqrt(q[:,0]);w=np.stack([1-s,s*(1-q[:,1]),s*q[:,1]],1);return np.einsum('kj,kjd->kd',w,P[I[t]]),np.einsum('kj,kjd->kd',w,U[I[t]])
    A,UA=ech(p0,200000);T=cKDTree(A)
    M=np.linalg.lstsq(np.c_[A*39.37,np.ones(len(A))],UA,rcond=None)[0];print('   1 po le long z = %.4f en u, %.4f en v ; 1 po en y = %.4f u, %.4f v'%(M[2,0],M[2,1],M[1,0],M[1,1]))
    for l in (1,2,3,4):
        q=[p for p in G('FUSELAGE',l).prims({}) if p['noeud']==n]
        if not q: print('   LOD',l,'absent');continue
        q=q[0];B,UB=ech(q,40000);d,i=T.query(B);e=UB-UA[i];print('   LOD',l,'tri',len(q['I']),'uv',np.round(q['uv'].min(0),3),np.round(q['uv'].max(0),3),'erreur u med %.4f p95 %.4f max %.4f ; v med %.4f p95 %.4f max %.4f ; ecart de position max mm %.1f'%(*np.percentile(abs(e[:,0]),(50,95,100)),*np.percentile(abs(e[:,1]),(50,95,100)),d.max()*1000))
