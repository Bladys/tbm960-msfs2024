# profondeur des faces vues de l'interieur, sous la peau exterieure, pour chaque porte (pouces) : quantiles sur des rayons horizontaux tires de la peau vers l'axe
import sys
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/collisions","H:/TBM 980/TBM 960/TBM projet tempo/collisions/travail"]
import numpy as np, volumes as v
F="TBM960_FUSELAGE"; v.volumes(F); m=v.lu(F)
for por,me in (("PORTE_SOUTE","PORTE_SOUTE_MESH"),("PORTE_CABINE","PORTE_CABINE_MESH"),("PORTE_PILOTE","PORTE_PILOTE_MESH"),("ISSUE","ISSUE_MESH")):
    T=np.concatenate([X[I]/v.PO for n,c,ma,X,I in m.morceaux(None) if n==me]); V,Fa=v.PANNEAUX[por]; c=T.reshape(-1,3); lo,hi=c.min(0),c.max(0); s=np.sign(c[:,0].mean())
    # grille (y, a) : premier et dernier x de la porte le long de x
    ny,na=60,60; yy=np.linspace(lo[1]+.5,hi[1]-.5,ny); aa=np.linspace(lo[2]+.5,hi[2]-.5,na); Y,A=np.meshgrid(yy,aa,indexing="ij"); out=np.full(Y.shape,-np.inf); inn=np.full(Y.shape,np.inf)
    P=T[:,:,[1,2]]; d=(P[:,1,0]-P[:,0,0])*(P[:,2,1]-P[:,0,1])-(P[:,2,0]-P[:,0,0])*(P[:,1,1]-P[:,0,1]); k=np.abs(d)>1e-9; T2,P2,d2=T[k],P[k],d[k]
    iy0=np.searchsorted(yy,P2[...,0].min(1)); iy1=np.searchsorted(yy,P2[...,0].max(1)); ia0=np.searchsorted(aa,P2[...,1].min(1)); ia1=np.searchsorted(aa,P2[...,1].max(1))
    for t in np.flatnonzero((iy1>iy0)&(ia1>ia0)):
        y,a=np.meshgrid(yy[iy0[t]:iy1[t]],aa[ia0[t]:ia1[t]],indexing="ij"); p=P2[t]; w1=((y-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(a-p[0,1]))/d2[t]; w2=((p[1,0]-p[0,0])*(a-p[0,1])-(y-p[0,0])*(p[1,1]-p[0,1]))/d2[t]; ok=(w1>=0)&(w2>=0)&(w1+w2<=1); x=s*(T2[t,0,0]+w1*(T2[t,1,0]-T2[t,0,0])+w2*(T2[t,2,0]-T2[t,0,0])); sl=(slice(iy0[t],iy1[t]),slice(ia0[t],ia1[t])); out[sl]=np.where(ok,np.maximum(out[sl],x),out[sl]); inn[sl]=np.where(ok,np.minimum(inn[sl],x),inn[sl])
    e=(out-inn)[np.isfinite(out)]; print(por,"epaisseur horizontale vue (po) quantiles 2,5,10,25,50,75,90 %:",np.percentile(e,[2,5,10,25,50,75,90]).round(2))
    # carte par bandes de y
    for i in range(0,ny,10): z=(out-inn)[i:i+10]; z=z[np.isfinite(z)]; print("   y %5.1f : %s"%(yy[i+4],np.percentile(z,[5,25,50,75]).round(2)))
