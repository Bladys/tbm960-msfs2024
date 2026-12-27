import sys,time; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from apparie import *; from recale import recale; from avion import avion
W,H=1645,721
D=avion(vue.Decor(taille=4096,livree='texture.NOIR_INTEGRAL'),portes={'TRAPPE_GPU':2.0})
J=vue.lit('essai_2312/p1_cable.png'); Jg=gris(J)
mp=np.ones((H,W),bool); mp[402:434,1256:1284]=False
p=np.load('mesure_sol/p1_init.npy')
for tour,(R,h,s,tk) in enumerate(((16,14,1.5,5.0),(7,12,.9,2.5),(4,11,.6,1.5),(3,11,.6,1.2),(3,11,.6,1.2))):
    t=time.time(); I,P,X,q,N=D.photo(p,W,H); m=(X[...,0]>=0); nm=D.noms(X); nomp=[t_[3] for t_ in D.T]; modp=[t_[2] for t_ in D.T]
    exclu=np.array([('HELICE' in M or M in('TBM960_TRAIN_GAUCHE','TBM960_TRAIN_DROIT','TBM960_TRAIN')) for M,n in zip(modp,nomp)]); m&=~exclu[np.maximum(nm,0)]
    A=flou(gris(I),s); B=flou(Jg,s*.6); r=apparie(A,B,m,h=h,R=R,pas=6,masque_photo=mp,seuil=.75)
    X3,uv,L=equations(r,P); ok=np.isfinite(X3).all(1); r,X3,uv,L=r[ok],X3[ok],uv[ok],L[ok]; mo=nm[r[:,1].astype(int),r[:,0].astype(int)]
    char=np.array([modp[k]=='TBM960_GROUPE_PARC' and 'CABLE' not in nomp[k] and 'FICHE' not in nomp[k] for k in mo]); cab=np.array([('CABLE' in nomp[k] or 'FICHE' in nomp[k]) and modp[k]=='TBM960_GROUPE_PARC' for k in mo]); av=~char&~cab
    n0=np.array([max(1,(z).sum()) for z in (char,cab,av)]); w0=np.where(char,1.,np.where(cab,1.,1.))
    p,e,w,C,bon=recale(X3,uv,L,p,tukey=tk,w0=w0)
    print('tour',tour,'vignettes',len(r),'gardees',bon.sum(),'eqm %.3f px'%np.sqrt((e[bon]**2).mean()),np.round(p,4),'%.1fs'%(time.time()-t)); print('   sigma',np.round(np.sqrt(np.diag(C)),4))
    for nom,z in (('chariot',char),('cable',cab),('avion',av)):
        if (z&bon).sum(): g=np.einsum('nij,nj->ni',L,cam.projette(p,X3)-uv)[z&bon]; print('   ',nom,'gardees %d / %d'%((z&bon).sum(),z.sum()),'eqm %.3f'%np.sqrt((g**2).sum(1).mean()),'ecart moyen',np.round((cam.projette(p,X3)-uv)[z&bon&(L[:,1]**2).sum(1).astype(bool)].mean(0),3))
np.save('mesure_sol/p1_cam1.npy',p); np.savez('mesure_sol/p1_vig1.npz',r=r,X=X3,uv=uv,L=L,w=w,e=e,char=char,cab=cab,av=av,mo=mo,C=C)
E=lambda pc,z: np.linalg.norm(np.einsum('nij,nj->ni',L[z],cam.projette(pc,X3[z])-uv[z]),axis=1)
for nom,z in (('chariot seul',char),('cable + avion',cab|av),('chariot + avion',char|av)):
    pc,ec,_,Cc,bc=recale(X3[z],uv[z],L[z],p,tukey=1.2); g=E(pc,~z); print('ajuste sur',nom,'eqm %.3f ; sur le reste (non utilise) mediane %.2f 90%% %.2f'%(np.sqrt((ec[bc]**2).mean()),np.median(g),np.percentile(g,90)),np.round(pc,3))
rng=np.random.default_rng(0); z=rng.random(len(X3))<.5; ph,eh,_,Ch,bh=recale(X3[z],uv[z],L[z],p,tukey=1.2); g=E(ph,~z); k=g<1.2; print('moitie : ajuste %.3f, non utilisee %.3f (%d points, %d ecartes)'%(np.sqrt((eh[bh]**2).mean()),np.sqrt((g[k]**2).mean()),k.sum(),(~k).sum()))
pk,e2,w2,C2,b2=recale(X3,uv,L,np.r_[p,0.],tukey=1.2); print('avec k1',np.round(pk,4),'sigma k1 %.5f'%np.sqrt(C2[9,9]),'eqm %.3f'%np.sqrt((e2[b2]**2).mean()),b2.sum())
vue.sauve(I,'mesure_sol/crops/r1_1.png'); m=X[...,0]>=0; M=J.copy(); M[m]=.5*J[m]+.5*I[m]; vue.sauve(M,'mesure_sol/crops/r1_mix.png')
