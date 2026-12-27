import sys,time; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from apparie import *
from mesures import *
W,H=1645,721; J=vue.lit('essai_2312/p1_cable.png'); Jg=gris(J); p=np.load('mesure_sol/p1_cam1.npy'); mp=np.ones((H,W),bool)
def rend(t):
    D=vue.Decor(taille=4096,livree='texture.NOIR_INTEGRAL'); D.ajoute('TBM960_TRAIN_GAUCHE',0,{'TRAIN_PRINCIPAL_G':0,'AMORTISSEUR_PRINCIPAL_G':t}); D.ajoute('TBM960_AILE_GAUCHE',0); return D
t=0.8
for k in range(6):
    D=rend(t); I,P,X,q,N=D.photo(p,W,H,fond=(.45,.52,.58)); nm=D.noms(X); nomp=[z[3] for z in D.T]; A=flou(gris(I),.6); B=flou(Jg,.4)
    out={}
    for nom,cles in (('fixe',('JAMBE_G_MESH','PORTE_JAMBE_G_MESH','COMPAS_H_G_MESH')),('mobile',('COULISSE_G_MESH','ROUE_G_MESH'))):
        ok=np.array([any(c==n for c in cles) for n in nomp]); m=(nm>=0)&ok[np.maximum(nm,0)]; r=apparie(A,B,m,h=8,R=(12 if k==0 else 6),pas=3,masque_photo=mp,seuil=.7,couvre=.5,verbeux=False); out[nom]=r
    for nom,r in out.items():
        if len(r): g=r[(r[:,6]*12>r[:,5])]; print('t=%.4f'%t,nom,len(r),'coins',len(g),'dx %.2f dy %.2f (ecart type %.2f %.2f) ncc %.2f'%(np.median(g[:,2]),np.median(g[:,3]),g[:,2].std(),g[:,3].std(),np.median(g[:,4])))
    g=out['mobile']; g=g[g[:,6]*12>g[:,5]]; dy=np.median(g[:,3]); 
    # px par pouce a la distance de la roue
    a=cam.projette(p,[[76.26,-48,-158]])[0]; b=cam.projette(p,[[76.26,-47,-158]])[0]; pp=a[1]-b[1]; print('   px par pouce %.3f ; correction %.3f in'%(pp,dy/pp)); dt=-dy/pp/3.9; t=np.clip(t+dt,0,1.667)
    if abs(dt)<.002: break
W_=None
from gltf_np import Modele
m=Modele(vue.MODELES+'/TBM960_TRAIN_GAUCHE_LOD0.gltf'); i=[k for k,n in enumerate(m.N) if n['name']=='ROUE_G'][0]; c=m.mondes({'TRAIN_PRINCIPAL_G':0,'AMORTISSEUR_PRINCIPAL_G':t})[i][:3,3]/.0254
print('amortisseur principal gauche t=%.4f : enfoncement %.3f in (detendu 0, pose prevu 5.20, butee 6.50) ; essieu y=%.3f ; bas du pneu libre %.3f, contact charge (7.50) %.3f'%(t,t*3.9,c[1],c[1]-8.8,c[1]-7.5))
vue.sauve(I,'mesure_sol/crops/r1_principal.png'); np.save('mesure_sol/p1_amort_g.npy',t)
