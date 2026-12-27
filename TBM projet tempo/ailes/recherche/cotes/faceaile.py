import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import numpy as np, io, contextlib
from facecam2 import *
import aile_off as A
from naca5 import naca430
with contextlib.redirect_stdout(io.StringIO()):
    from face960b import S as BORDS
YS=np.r_[.8,1.2,1.7,2.3,3.,3.7,4.4,5.1,5.6,6.08]; XN=(1-np.cos(np.linspace(0,np.pi,121)))/2
def aile(v,sg):
    """v: z0, diedre, fleche (m a 6.08, quadratique), facteur ep racine, facteur ep bout, calage"""
    z0,d,fl,er,eb,cal=v; out=[]
    for y in YS:
        c=float(A.c(y)); e=er*.16*A.c(.65)+(eb*.133*A.c(A.YB)-er*.16*A.c(.65))*(y-.65)/(A.YB-.65); xu,zu,xl,zl,_=naca430(e/c,XN); g=np.radians(cal); q0=z0+y*np.tan(np.radians(d))+fl*(y/6.0805)**2
        f=lambda X,Z:np.c_[A.Q+c*((X-.25)*np.cos(g)+Z*np.sin(g)),np.full(len(X),sg*y),q0+c*(-(X-.25)*np.sin(g)+Z*np.cos(g))]
        out.append((f(xu,zu),f(xl,zl)))
    return out
SEL={k:np.asarray(v)[::4,:2] for k,v in BORDS.items()}
def silh(cam,v,sg):
    a=aile(v,sg); U=[];T=[];B=[]
    for s,i in a:
        p=proj(cam,np.vstack([s,i])); k=p[:,1].argmin(); j=p[:,1].argmax(); T.append(p[k]); B.append(p[j])
    return np.array(T),np.array(B)
PRV=np.array([.97,6.5,0.,1.,1.,2.]); SGV=np.array([.2,.6,.03,.06,.08,.3])
def res3(x,tout=False):
    cam=x[:7]; v=x[7:13]; X=x[13:].reshape(-1,3); r=[((X-PR)/SG).ravel(),((proj(cam,X)-UV)/PS[:,None]).ravel(),[(x[2]-1.7)/3.,x[1]/3.],(v-PRV)/SGV]; e={}
    for sg,(ks,ki) in ((-1,('Gsup','Ginf')),(1,('Dsup','Dinf'))):
        T,B=silh(cam,v,sg)
        for k,L in ((ks,T),(ki,B)):
            o=np.argsort(L[:,0]); q=SEL[k]; d=q[:,1]-np.interp(q[:,0],L[o,0],L[o,1]); e[k]=d; r.append(np.clip(d,-6,6)/1.0/np.sqrt(len(d)/10))
    return e if tout else np.concatenate([np.ravel(q) for q in r])
if __name__=='__main__':
    c=np.load(OUT+'face_cam2.npy'); x0=np.r_[c[:7],PRV,c[7:]]; s=least_squares(res3,x0,x_scale=np.maximum(np.abs(x0),.02),loss='soft_l1',f_scale=2.,max_nfev=300); x=s.x; np.save(OUT+'face_aile.npy',x)
    sd=np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac))); print('cout %.2f'%s.cost,'camera',np.round(x[:3],2),'tangage %.2f f %.0f'%(np.degrees(x[4]),np.exp(x[6])))
    for n,a,b in zip(('z0','diedre','fleche bout','ep racine/16%','ep bout/13.3%','calage'),x[7:13],sd[7:13]): print('  %-14s %.4f +- %.4f'%(n,a,b))
    e=res3(x,True); print({k:(round(float(np.median(e[k])),2),round(float(e[k].std()),2)) for k in e})
    X=x[13:].reshape(-1,3)
    for k,q,a,b,g in zip(K,X,proj(x[:7],X),UV,sd[13:].reshape(-1,3)): print('  %-14s bras %.3f y %.3f z %.3f (+-%.3f)  px %.1f %.1f'%(k,*q,g[2],*(a-b)))
    zt=X[-2:,2].mean(); y=6.0805; print('sommet winglet moins z0 : %.4f'%(zt-x[7]),' z quart de corde en bout %.4f'%(x[7]+y*np.tan(np.radians(x[8]))+x[9]))
