import sys; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from apparie import *; from recale import recale
from avion import avion, noeud, trs
W,H=1085,1082; J=vue.lit('essai_2312/p3_cale.png'); Jg=gris(J)
mp=np.ones((H,W),bool); mp[:10,610:]=False; mp[243:281,275:813]=False; mp[580:606,134:160]=False
p=np.load('mesure_sol/p3_cam1.npy'); t=float(np.load('mesure_sol/p3_t.npy'))
D=avion(vue.Decor(taille=4096,livree='texture.NOIR_INTEGRAL'),train=t,chariot=False,moteur=False,cales=True,helice=False,ailes=False,principal=False,fuselage=False)
I,P,X,q,N=D.photo(p,W,H,fond=(.27,.3,.33)); nm=D.noms(X); nomp=np.array([z[3] for z in D.T]); m=(X[...,0]>=0)
r=apparie(flou(gris(I),.6),flou(Jg,.36),m,h=14,R=4,pas=5,masque_photo=mp,seuil=.7,couvre=.45,verbeux=False); X3,uv,L=equations(r,P); ok=np.isfinite(X3).all(1); r,X3,uv,L=r[ok],X3[ok],uv[ok],L[ok]; mo=nomp[nm[r[:,1].astype(int),r[:,0].astype(int)]]
cal=mo=='CALES_DE_ROUE_MESH'; roue=mo=='ROUE_DETAIL'; cou=mo=='TRAIN_COULISSANT_MESH'; fix=np.isin(mo,['TRAIN_TOURNANT_MESH','TRAIN_JAMBE_MESH','TRAIN_FIXE_MESH','TRAIN_AMORT_CORPS_MESH','TRAIN_AMORT_TIGE_MESH'])
print('vignettes : cales %d, pneu et jante %d, fourche %d, parties fixes %d'%(cal.sum(),roue.sum(),cou.sum(),fix.sum()))
def ecart(p,S): E=np.linalg.norm(np.einsum('nij,nj->ni',L[S],cam.projette(p,X3[S])-uv[S]),axis=1); return 'median %.2f px, 90 %% %.2f px'%(np.median(E),np.percentile(E,90))
lib=[0,1,2,3,4,5,7,8]
for nom,S in (('tout',cal|roue|cou|fix),('jambe seule (cales non utilisees)',roue|cou|fix),('cales seules (jambe non utilisee)',cal)):
    P1,e,w,C,bon=recale(X3[S],uv[S],L[S],p,libres=lib,tukey=1.5); print('camera',nom,': eqm %.3f px sur %d/%d ; ecart cales %s ; jambe %s'%(np.sqrt((e[bon]**2).mean()),bon.sum(),S.sum(),ecart(P1,cal),ecart(P1,roue|cou|fix)),'oeil',np.round(P1[:3],2))
    if nom.startswith('jambe'): pj=P1
np.save('mesure_sol/p3_cam_jambe.npy',pj)
# moitie / moitie
g=np.random.default_rng(3).random(len(X3))<.5; S=cal|roue|cou|fix; a,e,w,C,bon=recale(X3[S&g],uv[S&g],L[S&g],p,libres=lib,tukey=1.5); E=np.linalg.norm(np.einsum('nij,nj->ni',L[S&~g],cam.projette(a,X3[S&~g])-uv[S&~g]),axis=1); print('moitie ajustee : %.3f px ; moitie temoin : median %.3f, 90 %% %.2f (%d points)'%(np.sqrt((e[bon]**2).mean()),np.median(E),np.percentile(E,90),(S&~g).sum()))
# pose libre du bloc de cales, camera fixee par la jambe seule
M=noeud('TBM960_TRAIN','TRAIN_COULISSANT',{'TRAIN_AVANT':t})@trs((0,-.3820,.0648)); o=M[:3,3]/.0254; print('pose des cales selon l accrochage 0.5.0 : origine',np.round(o,3),'tangage %.2f deg'%np.degrees(np.arctan2(M[1,2],M[2,2])))
Xc=X3[cal]; y=np.zeros(6); wt=np.ones(cal.sum())
def f(y): R=cam.rodrigues(y[:3]); return np.einsum('nij,nj->ni',L[cal],cam.projette(pj,(Xc-o)@R.T+o+y[3:])-uv[cal])
for _ in range(25):
    e=f(y); Jc=np.stack([(f(y+d)-f(y-d))/(2*np.abs(d).max()) for d in np.eye(6)*np.r_[[1e-5]*3,[1e-4]*3][:,None]],-1); n=np.linalg.norm(e,axis=1); wt=(1-np.clip(n/1.5,0,1)**2)**2; A=np.einsum('n,nij,nik->jk',wt,Jc,Jc); b=np.einsum('n,nij,ni->j',wt,Jc,e); y=y-np.linalg.solve(A,b)
bon=wt>.05; s2=(wt[:,None]*e**2).sum()/(2*bon.sum()-6); Cv=np.sqrt(np.diag(np.linalg.inv(A))*s2)
print('pose mesuree des cales, camera donnee par la jambe seule : ecart a l accrochage prevu : translation (gauche, haut, avant) = %s +- %s in ; rotation (tangage, lacet, roulis) = %s +- %s deg'%(np.round(y[3:],3),np.round(Cv[3:],3),np.round(np.degrees(y[:3]),2),np.round(np.degrees(Cv[:3]),2)),'eqm %.2f px'%np.sqrt((e[bon]**2).mean()))
# si les cales etaient bien posees sous la roue, au contact : ou serait leur image ?
R=noeud('TBM960_TRAIN','TRAIN_ROUE',{'TRAIN_AVANT':t})[:3,3]/.0254; loc=(Xc-o)@(M[:3,:3]); bien=loc+np.array([0,R[1]-6.40,R[2]]); d=np.linalg.norm(cam.projette(pj,bien)-uv[cal],axis=1); print('essieu',np.round(R,3),'; cales bien posees (niveau, centrees) : elles seraient a %.0f px (median) de leur image reelle, minimum %.0f'%(np.median(d),d.min()),'; decalage de l origine vers l avant %.2f in, vers le haut %.2f in'%(o[2]-R[2],o[1]-(R[1]-6.40)))
