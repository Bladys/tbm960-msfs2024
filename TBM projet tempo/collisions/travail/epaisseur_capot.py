# epaisseur vue des portes du capot moteur, mesuree le long de la normale exterieure : rayon tire de la peau exterieure vers l'interieur
import sys
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/collisions","H:/TBM 980/TBM 960/TBM projet tempo/collisions/travail"]
import numpy as np, volumes as v, couvert as c
m=v.lu("TBM960_CAPOT"); g=np.random.default_rng(2)
for me in ("PORTE_G_MESH","PORTE_D_MESH"):
    T=np.concatenate([X[I]/v.PO for n,q,ma,X,I in m.morceaux(None) if n==me]); N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(N,axis=1)/2; N/=2*a[:,None]+1e-12; ce=T.mean(1); e=ce.copy(); e[:,2]=0; e/=np.linalg.norm(e,axis=1,keepdims=True); cs=(N*e).sum(1); print(me,"triangles",len(T),"aire dehors",a[cs>.6].sum().round(),"dedans",a[cs<-.6].sum().round())
    z=np.flatnonzero(cs>.6); k=g.choice(z,3000,p=a[z]/a[z].sum()); r=np.sqrt(g.random(3000)); q=g.random(3000); w=np.c_[1-r,r*(1-q),r*q]; O=np.einsum("ij,ijk->ik",w,T[k]); D=N[k]
    # points vus du dehors : aucun triangle de la porte plus loin vers l'exterieur
    t,_=c.tire(O,D,T,3.); O,D=O[~t],D[~t]; out,l=c.tire(O,-D,T[cs<-.3],3.); print("   points de peau exterieure",len(O),"; face interieure trouvee",out.mean().round(3),"; epaisseur (po), quantiles 2,5,25,50,75,95 :",np.percentile(l[out],[2,5,25,50,75,95]).round(3))
    for y0,y1 in ((-8,-2),(-2,4),(4,9),(9,13),(13,17)):
        s=(O[:,1]>y0)&(O[:,1]<y1)&out; print("      y %d a %d : %d points"%(y0,y1,s.sum()), np.percentile(l[s],[5,25,50,75]).round(2) if s.any() else "")
