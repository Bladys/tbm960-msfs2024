import sys,time; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from apparie import *; from recale import recale; from avion import avion
W,H=1364,866
D=avion(vue.Decor(taille=4096,livree='texture.NOIR_INTEGRAL'),capot={'CAPOT_PORTE_G':3.333,'CAPOT_PORTE_D':0},portes={'PORTE_CABINE':6.667,'PORTE_PILOTE':5.333})
J=vue.lit('essai_2312/p2_groupe.png'); Jg=gris(J)
mp=np.ones((H,W),bool); mp[210:248,768:1306]=False; mp[388:420,170:202]=False
p=np.load('mesure_sol/p2_cam2.npy')
mob=('PROPELLER','PALE','HELICE','CABLE','FICHE','TRAIN_ROUE','ROUE_G','ROUE_D')
for tour,(R,h,s,tk) in enumerate(((5,12,.8,2.0),(3,12,.6,1.2),(3,12,.6,1.2))):
    t=time.time(); I,P,X,q,N=D.photo(p,W,H); m=(X[...,0]>=0); nm=D.noms(X); nomp=[t_[3] for t_ in D.T]; modp=[t_[2] for t_ in D.T]
    exclu=np.array([('HELICE' in M or 'CABLE' in n or 'FICHE' in n or M in('TBM960_TRAIN_GAUCHE','TBM960_TRAIN_DROIT','TBM960_TRAIN')) for M,n in zip(modp,nomp)]); m&=~exclu[np.maximum(nm,0)]
    A=flou(gris(I),s); B=flou(Jg,s*.6); r=apparie(A,B,m,h=h,R=R,pas=6,masque_photo=mp,seuil=.8)
    X3,uv,L=equations(r,P); ok=np.isfinite(X3).all(1); r,X3,uv,L=r[ok],X3[ok],uv[ok],L[ok]; mo=nm[r[:,1].astype(int),r[:,0].astype(int)]
    char=np.array([modp[k]=='TBM960_GROUPE_PARC' for k in mo])
    p,e,w,C,bon=recale(X3,uv,L,p,tukey=tk)
    print('tour',tour,'vignettes',len(r),'gardees',bon.sum(),'eqm %.3f px'%np.sqrt((e[bon]**2).mean()),np.round(p,4),'%.1fs'%(time.time()-t)); print('   sigma',np.round(np.sqrt(np.diag(C)),4))
    for nom,z in (('chariot',char),('avion',~char)): g=np.einsum('nij,nj->ni',L,cam.projette(p,X3)-uv)[z&bon]; print('   ',nom,'gardees %d / %d'%((z&bon).sum(),z.sum()),'eqm %.3f'%np.sqrt((g**2).sum(1).mean()),'ecart moyen',np.round((cam.projette(p,X3)-uv)[z&bon&(L[:,1]**2).sum(1).astype(bool)].mean(0),3))
np.save('mesure_sol/p2_cam3.npy',p); np.savez('mesure_sol/p2_vig3.npz',r=r,X=X3,uv=uv,L=L,w=w,e=e,char=char,mo=mo,C=C)
# controle croise : camera du chariot seul -> avion, et inversement ; demi-echantillons
pc,ec,_,Cc,bc=recale(X3[char],uv[char],L[char],p,tukey=1.2); E=cam.projette(pc,X3[~char])-uv[~char]; E=np.einsum('nij,nj->ni',L[~char],E); g=np.linalg.norm(E,axis=1); print('camera du chariot seul : sur le chariot eqm %.3f ; sur l avion (non utilise) mediane %.2f px, 90%% %.2f'%(np.sqrt((ec[bc]**2).mean()),np.median(g),np.percentile(g,90)),np.round(pc,3))
rng=np.random.default_rng(0); z=rng.random(len(X3))<.5; ph,eh,_,Ch,bh=recale(X3[z],uv[z],L[z],p,tukey=1.2); g=np.linalg.norm(np.einsum('nij,nj->ni',L[~z],cam.projette(ph,X3[~z])-uv[~z]),axis=1); g=g[g<1.2]; print('moitie des points : ajuste eqm %.3f, moitie non utilisee eqm %.3f (%d points, %d ecartes)'%(np.sqrt((eh[bh]**2).mean()),np.sqrt((g**2).mean()),len(g),(~z).sum()-len(g)))
pk,e2,w2,C2,b2=recale(X3,uv,L,np.r_[p,0.],tukey=1.2); print('avec k1',np.round(pk,4),'sigma k1 %.5f'%np.sqrt(C2[9,9]),'eqm %.3f'%np.sqrt((e2[b2]**2).mean()),b2.sum())
vue.sauve(I,'mesure_sol/crops/r2_3.png')
