import sys,time; sys.path.insert(0,'mesure_sol')
import numpy as np, vue, cam
from apparie import *; from recale import recale
from avion import avion, noeud, trs
W,H=1085,1082; J=vue.lit('essai_2312/p3_cale.png'); Jg=gris(J); F=1706.05
mp=np.ones((H,W),bool); mp[:10,610:]=False; mp[243:281,275:813]=False; mp[580:606,134:160]=False
MOB=('TRAIN_COULISSANT_MESH','CALES_DE_ROUE_MESH','ROUE_DETAIL'); FIX=('TRAIN_TOURNANT_MESH','TRAIN_JAMBE_MESH','TRAIN_FIXE_MESH','TRAIN_AMORT_CORPS_MESH','TRAIN_AMORT_TIGE_MESH'); COM=('TRAIN_COMPAS_BAS_MESH','TRAIN_COMPAS_HAUT_MESH')
def dec(t): return avion(vue.Decor(taille=4096,livree='texture.NOIR_INTEGRAL'),train=t,chariot=False,moteur=False,cales=True,helice=False,ailes=False,principal=False,fuselage=False)
def Mi(t): M=noeud('TBM960_TRAIN','TRAIN_COULISSANT',{'TRAIN_AVANT':t})@trs((0,-.3820,.0648)); M=M.copy(); M[:3,3]/=.0254; return M
def monde(pc,t): M=Mi(t); p=pc.copy(); p[:3]=M[:3,:3]@pc[:3]+M[:3,3]; p[3:6]=cam.vers_w(cam.rodrigues(pc[3:6])@M[:3,:3].T); return p
def local(p,t): M=Mi(t); pc=p.copy(); pc[:3]=M[:3,:3].T@(p[:3]-M[:3,3]); pc[3:6]=cam.vers_w(cam.rodrigues(p[3:6])@M[:3,:3]); return pc
pc=np.load('mesure_sol/p3c_cam1.npy'); pc[6]=F; t=11.24; f_libre=len(sys.argv)>1
for tour,(R,h,s,tk) in enumerate(((10,16,1.2,4.0),(6,14,.8,2.0),(4,14,.6,1.5),(3,14,.6,1.2),(3,14,.6,1.2),(3,14,.6,1.2))):
    D=dec(t); p=monde(pc,t); I,P,X,q,N=D.photo(p,W,H,fond=(.27,.3,.33)); nm=D.noms(X); nomp=[z[3] for z in D.T]; m=(X[...,0]>=0); A=flou(gris(I),s); B=flou(Jg,s*.6)
    r=apparie(A,B,m,h=h,R=R,pas=6,masque_photo=mp,seuil=.7,couvre=.45,verbeux=False); X3,uv,L=equations(r,P); ok=np.isfinite(X3).all(1); r,X3,uv,L=r[ok],X3[ok],uv[ok],L[ok]; mo=nm[r[:,1].astype(int),r[:,0].astype(int)]
    g=lambda S: np.array([nomp[k] in S for k in mo]); mob,fix,com=g(MOB),g(FIX),g(COM); cal=g(('CALES_DE_ROUE_MESH',)); roue=g(('ROUE_DETAIL',)); fou=g(('TRAIN_COULISSANT_MESH',))
    lib=range(9) if f_libre else [0,1,2,3,4,5,7,8]; p,e,w,C,bon=recale(X3[mob],uv[mob],L[mob],p,libres=lib,tukey=tk); 
    E=np.einsum('nij,nj->ni',L,cam.projette(p,X3)-uv); en=np.linalg.norm(E,axis=1)
    # la partie fixe se deplace le long de l'axe de la jambe : inconnue dt
    M0,M1=Mi(t),Mi(t+.1); axe=(M1[:3,3]-M0[:3,3])/.1     # deplacement du coulissant par seconde ; si la camera suit le coulissant, la partie fixe bouge de -axe par seconde
    if fix.sum()>20:
        Jd=np.einsum('nij,nj->ni',L[fix],(cam.projette(p,X3[fix]-axe*.05)-cam.projette(p,X3[fix]+axe*.05))/.1); Y=-E[fix]; dt=0; ww=np.ones(fix.sum())
        for _ in range(15): dt=(ww[:,None]*Jd*Y).sum()/(ww[:,None]*Jd*Jd).sum(); z=np.linalg.norm(Y-Jd*dt,axis=1); ww=(1-np.clip(z/tk,0,1)**2)**2
        bf=ww>.05; sd=np.sqrt((ww[:,None]*(Y-Jd*dt)**2).sum()/max(1,2*bf.sum()-1)/(ww[:,None]*Jd*Jd).sum())
    print('tour',tour,'t=%.3f'%t,'mobiles',mob.sum(),'gardes',bon.sum(),'eqm %.3f'%np.sqrt((e[bon]**2).mean()),'| cales eqm %.3f (%d) fourche %.3f (%d) pneu/jante %.3f (%d)'%tuple(v for S in (cal,fou,roue) for v in (np.sqrt((en[S&(en<tk)]**2).mean()) if (S&(en<tk)).any() else np.nan,(S&(en<tk)).sum())),'| fixes %d gardes %d dt=%+.4f +- %.4f s, reste %.3f'%(fix.sum(),bf.sum(),dt,sd,np.sqrt((z[bf]**2).mean())),'camera',np.round(p,3))
    pc=local(p,t); t=t+dt
D=dec(t); p=monde(pc,t); np.save('mesure_sol/p3_cam1.npy',p); np.save('mesure_sol/p3_t.npy',t); print('sigma camera',np.round(np.sqrt(np.diag(C)),3))
R=noeud('TBM960_TRAIN','TRAIN_ROUE',{'TRAIN_AVANT':t})[:3,3]/.0254; R0=noeud('TBM960_TRAIN','TRAIN_ROUE',{'TRAIN_AVANT':6.67})[:3,3]/.0254; print('t=%.3f s : essieu avant'%t,np.round(R,3),'enfoncement vertical %.3f in, le long de la jambe %.3f in (prevu 4.84 / 5.00 a 11.24, butee 7.06 / 7.30)'%(R[1]-R0[1],np.linalg.norm(R-R0)))
I,P,X,q,N=D.photo(p,W,H,fond=(.27,.3,.33)); m=(X[...,0]>=0); M=J.copy(); M[m]=.5*J[m]+.5*I[m]; vue.sauve(M,'mesure_sol/crops/r3_mix.png'); vue.sauve(I,'mesure_sol/crops/r3.png')
