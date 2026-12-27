# Estimation du calage des pales par la theorie element de pale + quantite de mouvement. Geometrie : modele glTF. Estime [E], pas une donnee constructeur.
import numpy as np
from scipy.optimize import brentq
IN=0.0254
st=np.array([12,15,18,21,24,27,30,33,36,39,42,44,45.5]); ch=np.array([162.9,206.6,230.9,249.1,260.6,265.8,264.5,255.6,238.3,211.9,177.8,152.4,60.])/1000
tw=np.array([51.96,44.60,41.28,38.28,35.42,32.66,30.02,27.54,25.11,22.77,20.37,18.83,17.3])-30.0
RR=45.5*IN; B=5
r=np.linspace(13,45.2,34)*IN; c=np.interp(r/IN,st,ch); t=np.interp(r/IN,st,tw); dr=r[1]-r[0]
A0=np.radians(-2.5); CD0=0.011; CN90=1.75
def pol(a):
    a=(a+np.pi)%(2*np.pi)-np.pi
    al=a-A0
    # lineaire puis decrochage progressif vers plaque plane
    cl1=5.9*al; cd1=CD0+0.02*al*al*10
    s=np.sin(a); cn=CN90*np.sign(s)*np.abs(s)/(0.56+0.44*np.abs(s)); cl2=cn*np.cos(a); cd2=0.02+cn*s
    k=1/(1+np.exp((np.abs(np.degrees(al))-15)/1.5))
    return k*cl1+(1-k)*cl2, k*cd1+(1-k)*cd2
def perf(beta30,rpm,V,rho):
    om=rpm*2*np.pi/60; Q=T=0
    for ri,ci,ti in zip(r,c,t):
        th=np.radians(beta30+ti); sig=B*ci/(2*np.pi*ri); Ut=om*ri
        def res(vi):
            W=V+vi; ph=np.arctan2(W,Ut); cl,cd=pol(th-ph); q=0.5*rho*(W*W+Ut*Ut)
            dT=q*B*ci*(cl*np.cos(ph)-cd*np.sin(ph))
            sp=max(abs(np.sin(ph)),0.02); F=2/np.pi*np.arccos(min(1,np.exp(-B/2*(RR-ri)/(ri*sp)))) if ri<RR else 0.02; F=max(F,0.05)
            mom=4*np.pi*ri*rho*F*abs(V+vi)*vi if V>0 or True else 0
            return dT-mom
        g=np.linspace(-0.45*Ut-0.5*V-1,0.6*Ut+5,81); f=[res(x) for x in g]; root=None
        for i in range(80):
            if f[i]==0 or f[i]*f[i+1]<0:
                x=brentq(res,g[i],g[i+1],xtol=1e-3)
                if root is None or abs(x)<abs(root): root=x
        vi=root if root is not None else 0.0
        W=V+vi; ph=np.arctan2(W,Ut); cl,cd=pol(th-ph); q=0.5*rho*(W*W+Ut*Ut)
        T+=q*B*ci*(cl*np.cos(ph)-cd*np.sin(ph))*dr; Q+=q*B*ci*(cl*np.sin(ph)+cd*np.cos(ph))*ri*dr
    return Q,T
def beta_pour(Qv,rpm,V,rho,lo,hi,n=60):
    g=np.linspace(lo,hi,n); q=np.array([perf(b,rpm,V,rho)[0] for b in g]); s=[]
    for i in range(n-1):
        if (q[i]-Qv)*(q[i+1]-Qv)<=0: s.append(g[i]+(Qv-q[i])*(g[i+1]-g[i])/(q[i+1]-q[i]))
    return s,q.min(),q.max()
if __name__=='__main__':
    Q100=3311.; rho=1.25
    print('Couple statique en % a 400 et 1100 tr/min selon beta 30 pouces')
    for b in [-9.3,-5,-2,0,2,4,6,8,10,12,15,19.5,25,30,40,50,60,70,80,86.1]:
        q4,t4=perf(b,400,0.0,rho); q11,t11=perf(b,1100,0.0,rho); n=400/60; cp=2*np.pi*q4/(rho*n*n*(2*RR)**5)
        print('%6.1f  Q400 %6.1f %%  Cp %6.3f   Q1100 %7.1f %%  poussee1100 %7.0f N' % (b,100*q4/Q100,cp,100*q11/Q100,t11))
