import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from g import *
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/projet/"
g=G(SRC+"TBM960_Fuselage/model/TBM960_FUSELAGE_LOD0.gltf")
def prims(nom):
    i=g.nom[nom]; n=g.g['nodes'][i]; M=g.monde(i)
    for p in g.g['meshes'][n['mesh']]['primitives']:
        e=p.get('extras',{}).get('ASOBO_primitive',{}); bv=e.get('BaseVertexIndex',0); si=e.get('StartIndex',0); pc=e.get('PrimitiveCount')
        idx=g.acc(p['indices'],False).ravel().astype(int)
        if pc is not None: idx=idx[si:si+3*pc]
        P=g.acc(p['attributes']['POSITION'])[:,:3]; P=(M[:3,:3]@P.T).T+M[:3,3]
        ac=g.g['accessors'][p['attributes']['TEXCOORD_0']]
        UV=g.acc(p['attributes']['TEXCOORD_0'])
        yield g.g['materials'][p['material']]['name'],P/IN,UV,(idx+bv).reshape(-1,3),ac
def demi(ac):
    return ac['componentType']
for nom in('IMMAT_G','IMMAT_D'):
    for m,P,UV,T,ac in prims(nom):
        k=np.unique(T); p=P[k]; u=UV[k]
        print(nom,m,'type UV',ac['componentType'],ac.get('normalized'),'u',u[:,0].min(),u[:,0].max(),'v',u[:,1].min(),u[:,1].max())
        A=np.c_[u,np.ones(len(u))]
        for j,l in enumerate('x y a'.split()):
            c,_,_,_=np.linalg.lstsq(A,p[:,j],rcond=None); print('   d%s/dU=%.2f  d%s/dV=%.2f'%(l,c[0],l,c[1]))
        # normale
        n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); print('   normale moyenne',n.sum(0)/np.linalg.norm(n.sum(0)))
        # longueur reelle le long de U et de V
        print('   etendue a %.1f, hauteur developpee'%(p[:,2].max()-p[:,2].min()))
        o=np.argsort(p[:,2])
        # dev en V au milieu
        s=np.abs(u[:,0]-.5)<.02; q=p[s][np.argsort(u[s][:,1])]; print('   longueur suivant V a U=0.5 :',np.linalg.norm(np.diff(q,axis=0),axis=1).sum(), 'n',len(q))
# couleur derriere : point de la peau le plus proche -> UV -> texture
L=[x for x in prims('FUSELAGE_MESH')]
for m,P,UV,T,ac in L: print(m,len(T),'UV',ac['componentType'])
from scipy.spatial import cKDTree
for nom in('IMMAT_G','IMMAT_D'):
    m,P,UV,T,ac=next(prims(nom)); cen=P[T].mean(1); uc=UV[T].mean(1)
    best=None
    for m2,P2,UV2,T2,ac2 in L:
        if 'FUSELAGE' not in m2: continue
        c2=P2[T2].mean(1); s=(np.sign(c2[:,0])==np.sign(cen[0,0]))&(c2[:,2]<-240)&(c2[:,2]>-311)&(c2[:,1]>-4)&(c2[:,1]<17)
        if s.sum()<10: continue
        # echantillons denses de la peau
        rng=np.random.default_rng(0); t=T2[s]; r=rng.random((len(t),40,2)); f=r.sum(2)>1; r[f]=1-r[f]
        Q=(P2[t[:,0]][:,None]*(1-r.sum(2,keepdims=True))+P2[t[:,1]][:,None]*r[:,:,:1]+P2[t[:,2]][:,None]*r[:,:,1:]).reshape(-1,3)
        U=(UV2[t[:,0]][:,None]*(1-r.sum(2,keepdims=True))+UV2[t[:,1]][:,None]*r[:,:,:1]+UV2[t[:,2]][:,None]*r[:,:,1:]).reshape(-1,2)
        d,k=cKDTree(Q).query(cen); print(nom,'peau',m2,'distance mediane',np.median(d),'max',d.max())
        for liv in('texture','texture.BLANC_NEUTRE','texture.CONE_NOIR'):
            import glob
            c=[x for x in glob.glob(W+liv+'/'+m2+'*ALBD*')]
            if not c: print('   ',liv,'pas de fichier propre'); continue
            im=np.asarray(Image.open(c[0]).convert('RGB')); h,w=im.shape[:2]
            uv=U[k]%1; px=im[(uv[:,1]*h).astype(int)%h,(uv[:,0]*w).astype(int)%w]
            print('   ',liv,os.path.basename(c[0]),im.shape,'mediane',np.median(px,0),'min',px.min(0),'max',px.max(0),'luminance p5/p50/p95',np.percentile(px@[.2126,.7152,.0722],[5,50,95]).round(1))
            # carte 16x4
            for v0 in np.arange(0,1,.25):
                print('       V',v0,' '.join('%3d,%3d,%3d'%tuple(np.median(px[(uc[:,1]>=v0)&(uc[:,1]<v0+.25)&(uc[:,0]>=u0)&(uc[:,0]<u0+.125)],0)) if ((uc[:,1]>=v0)&(uc[:,1]<v0+.25)&(uc[:,0]>=u0)&(uc[:,0]<u0+.125)).any() else '   -   ' for u0 in np.arange(0,1,.125)))
