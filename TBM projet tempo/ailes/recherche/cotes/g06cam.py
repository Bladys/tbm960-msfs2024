import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import json, io, contextlib, importlib.util, numpy as np
from scipy.optimize import least_squares
import aile_off as A
E="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/recherche/empennage/"
src=open(E+'ba_g06.py').read().split('best = None')[0]; exec(src)       # Q, rot, proj, keys, P, S, U, T
L=json.load(open('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/g06_lignes.json'))
c900=dict(zip(('LE','BOOT','FLAP','TEf','TEa','AIL','TAB','SPav','SPar'),np.load('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/lignes900.npy')))
ZQ=1.05     # hauteur approx. du quart de corde a l'axe (sol du plan) -> ajustee
def zext(arm,y,z0,fl):
    """hauteur de l'extrados au bras donne ; fl : fleche en bout (m), forme quadratique"""
    (au,zu),_=A.section(min(max(y,.3),6.08),6.5,2.0,z0); return np.interp(arm,au,zu)+fl*(y/6.0805)**2
MOB=['BOOT','FLAP','AIL','SPar']
def lignes(v):
    """v : z0, flecheG, flecheD puis (A,B) des lignes libres"""
    d=dict(zip(MOB,np.array(v[3:3+2*len(MOB)]).reshape(-1,2))); return d
COR=dict(D_BOOT=('BOOT',1,1.0,5.9),D_TE_v=('TE',1,1.0,5.0),D_TE_a=('TE',1,5.2,6.05),D_FLAP=('FLAP',1,2.5,3.6),D_FLAP2=('FLAP',1,4.0,5.05),D_AIL=('AIL',1,5.15,6.05),D_SPO=('SPar',1,3.85,4.95),G_BOOT=('BOOT',-1,4.8,5.9),G_TE_v=('TE',-1,1.0,5.0),G_TE_a=('TE',-1,5.2,6.05),G_SPO=('SPar',-1,3.85,4.95),G_AIL=('AIL',-1,5.15,6.05))
def res(x,tout=False):
    cam=x[:9]; v=x[9:9+3+2*len(MOB)]; X=x[9+3+2*len(MOB):].reshape(-1,3); r=[((X-P)/S).ravel(),((proj(cam,X)-U)/T[:,None]).ravel(),x[7:9]/300.]; d=lignes(v); e={}
    for k,(n,sg,y0,y1) in COR.items():
        Y=np.linspace(y0,y1,2); ar=A.TE(Y) if n=='TE' else d[n][0]+d[n][1]*Y; z=[zext(a,y,v[0],v[1] if sg<0 else v[2]) for a,y in zip(ar,Y)]
        q=proj(cam,np.c_[ar,sg*Y,z]); t=q[1]-q[0]; t/=np.linalg.norm(t); nn=np.array([-t[1],t[0]]); m=(np.array(L[k])-q[0])@nn; e[k]=m; r.append(m/.5/np.sqrt(len(m)/6))
    for i,n in enumerate(MOB): r+= [[(d[n][0]-c900[n][0])/.05,(d[n][1]-c900[n][1])/.015]]
    r.append([(v[0]-1.0)/.08,(v[1]-.05)/.10,(v[2]-.05)/.10]); 
    return e if tout else np.concatenate([np.ravel(q) for q in r])
if __name__=='__main__':
    s=importlib.util.spec_from_file_location('ba_g06',E+'ba_g06.py'); b=importlib.util.module_from_spec(s)
    with contextlib.redirect_stdout(io.StringIO()): s.loader.exec_module(b)
    v0=[1.0,.05,.05]+[q for n in MOB for q in c900[n]]; x0=np.r_[b.cam,v0,b.X.ravel()]
    q=least_squares(res,x0,x_scale=np.maximum(np.abs(x0),.05),loss='soft_l1',f_scale=2.,max_nfev=600); x=q.x; np.save('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/g06_cam.npy',x)
    sd=np.sqrt(np.diag(np.linalg.pinv(q.jac.T@q.jac)))
    print('cout',q.cost,'cam',np.round(x[:9],3),' f',np.exp(x[6])); v=x[9:9+3+2*len(MOB)]; print('z0 %.3f fleches G %.3f D %.3f (sd %s)'%(*v[:3],np.round(sd[9:12],3)))
    for i,n in enumerate(MOB):
        a,bb=v[3+2*i:5+2*i]; y=np.array([c for k,(m,_,*c) in COR.items() if m==n]).mean(0); f=[(a+bb*t-A.LE(t))/A.c(t) for t in y]; g=[(c900[n][0]+c900[n][1]*t-A.LE(t))/A.c(t) for t in y]
        print('%-5s photo : %.4f %+.4f y (sd %.3f %.3f) ; dessin 900 : %.4f %+.4f ; ecart photo-dessin aux bornes y %s : %s mm ; fractions photo %s dessin %s'%(n,a,bb,sd[12+2*i],sd[13+2*i],*c900[n],np.round(y,2),np.round([1000*((a+bb*t)-(c900[n][0]+c900[n][1]*t)) for t in y],0),np.round(f,3),np.round(g,3)))
    e=res(x,True)
    for k in e: print('  ',k,'moy %.2f sd %.2f px'%(e[k].mean(),e[k].std()))
    X=x[9+3+2*len(MOB):].reshape(-1,3); print('fuselage px :',np.round(proj(x[:9],X)-U,1).tolist())
