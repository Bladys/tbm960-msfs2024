# hauteur du film d'immatriculation au-dessus de la peau du meme niveau (mm ; negatif = cache dessous)
from gl import *
rs=np.random.RandomState(3)
for n in ('IMMAT_G','IMMAT_D'):
    for l in (0,1,2):
        g=G('FUSELAGE',l).prims({});f=[p for p in g if p['noeud']==n][0];T=[]
        for p in g:
            if p['mat'] in ('Registration_Number','TBM960_ETIQUETTES') or 'VITRE' in p['noeud'] or 'CABINE' in p['noeud']: continue
            P,I=p['P'].astype(float),p['I'];t=P[I];m=(t[:,:,2].min(1)<-6.1)&(t[:,:,2].max(1)>-7.9)&(t[:,:,1].max(1)>-.1)&(t[:,:,1].min(1)<.45)&((t[:,:,0].mean(1)>0) if n[-1]=='G' else (t[:,:,0].mean(1)<0));T.append(t[m])
        T=np.concatenate(T);P,I=f['P'].astype(float),f['I'];c=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);a=np.linalg.norm(c,axis=1);N=2500;k=rs.choice(len(I),N,p=a/a.sum());q=rs.rand(N,2);s=np.sqrt(q[:,0]);w=np.stack([1-s,s*(1-q[:,1]),s*q[:,1]],1);X=np.einsum('kj,kjd->kd',w,P[I[k]]);D=c[k]/a[k][:,None]
        e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0];h=np.full(N,np.nan)
        for j in range(N):
            d=-D[j];o=X[j]+D[j]*.06;pv=np.cross(d,e2);det=(e1*pv).sum(1);ok=abs(det)>1e-14;inv=np.where(ok,1/np.where(ok,det,1),0);tv=o-T[:,0];u=(tv*pv).sum(1)*inv;qv=np.cross(tv,e1);v=(qv@d)*inv;t=(e2*qv).sum(1)*inv;m=ok&(u>=0)&(v>=0)&(u+v<=1)&(t>0)&(t<.2)&(det>0)
            if m.any(): h[j]=(t[m].min()-.06)*1000
        z=h[~np.isnan(h)];print(n,'LOD',l,'peau trouvee %.0f %%'%(100*len(z)/N),'hauteur mm : min %.2f p5 %.2f med %.2f p95 %.2f max %.2f'%(z.min(),*np.percentile(z,(5,50,95)),z.max()),'; part cachee (<0) %.1f %%, (< -1 mm) %.1f %%'%(100*(z<0).mean(),100*(z<-1).mean()),flush=True)
