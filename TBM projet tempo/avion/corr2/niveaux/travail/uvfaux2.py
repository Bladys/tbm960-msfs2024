# triangles des niveaux 1 a 4 dont la couleur lue differe de celle du niveau 0 au meme endroit
import sys
import gl; gl.M = sys.argv[3] + '/'
from faces import *
from scipy.spatial import cKDTree
IN=.0254
from PIL import Image
TX={}
def T(m):
    if m not in TX: TX[m]=np.asarray(Image.open(TEX+m.replace('CONE_OMBRE','CONE').replace('HELICE_ROTATION','HELICE')+'_ALBD.png').convert('RGB').resize((1024,1024),Image.BOX)).astype(float)
    return TX[m]
def ech(p,n,rng):
    P=p['P'];I=p['I'];a=P[I[:,0]];b=P[I[:,1]];c=P[I[:,2]];ar=.5*np.linalg.norm(np.cross(b-a,c-a),axis=1)
    k=np.maximum(1,np.ceil(ar/n).astype(int));t=np.repeat(np.arange(len(I)),k);r1=np.sqrt(rng.random(len(t)));r2=rng.random(len(t));w=np.stack([1-r1,r1*(1-r2),r1*r2],1)
    pt=(P[I[t]]*w[:,:,None]).sum(1);uv=(p['uv'][I[t]]*w[:,:,None]).sum(1);im=T(p['mat']);S=im.shape[0];col=im[np.clip((uv[:,1]%1*S).astype(int),0,S-1),np.clip((uv[:,0]%1*S).astype(int),0,S-1)]
    fn=np.cross(b-a,c-a);fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-15)
    return pt,col,fn[t],t,ar/k,k
rng=np.random.default_rng(0)
noms=sys.argv[1].split(',')
VIT=('TBM960_HUBLOTS','TBM960_PARE_BRISE','TBM960_GLACE_FEUX','TBM960_GLACE_PHARE','TBM960_ETIQUETTES','Registration_Number','LIGHTS','TBM960_COLLISION','TBM960_TAMIS')
for nom in noms:
    base=[p for p in G(nom,0).prims(F0) if p['mat'] not in VIT]
    pt=[];co=[];no=[]
    for p in base:
        a,c,n,_,_,_=ech(p,(.35*IN)**2,rng);pt.append(a);co.append(c);no.append(n)
    pt=np.concatenate(pt);co=np.concatenate(co);no=np.concatenate(no);tr=cKDTree(pt)
    print(nom,'points niveau 0 :',len(pt),flush=True)
    for l in [int(x) for x in sys.argv[2]]:
        tot=0;faux=0;L=[]
        for p in G(nom,l).prims(F0):
            if p['mat'] in VIT: continue
            q,c,n,t,ar,k=ech(p,(1.2*IN)**2,rng);d,j=tr.query(q,k=24,distance_upper_bound=2.5*IN)
            ok=np.isfinite(d);jj=np.where(ok,j,0);same=ok&((no[jj]*n[:,None,:]).sum(2)>.5)
            e=np.where(same,np.abs(co[jj]-c[:,None,:]).max(2),np.inf).min(1)      # meilleure couleur voisine
            seen=same.any(1);mauv=seen&(e>45)
            s=ar[t];tot+=s.sum();faux+=s[mauv].sum()
            for g in np.unique(t[mauv]):
                m=(t==g)&mauv;sa=s[m].sum()/IN**2
                if sa>6: L.append((sa,p['noeud'],p['mat'],np.round(q[m].mean(0)/IN,1),np.round(c[m].mean(0)).astype(int),np.round(co[jj[m][:,0]].mean(0)).astype(int),int(g)))
        L.sort(key=lambda x:-x[0]);print('%s LOD%d : surface de couleur fausse %.0f po2 sur %.0f'%(nom,l,faux/IN**2,tot/IN**2),flush=True)
        for x in L[:12]: print('   %6.1f po2 %s [%s] vers %s lu %s attendu %s tri %d'%(x[0],x[1],x[2],x[3],x[4],x[5],x[6]))
