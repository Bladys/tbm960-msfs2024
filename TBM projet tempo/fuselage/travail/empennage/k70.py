# k70.py : même ajustement, contour lu au bord extérieur du liseré blanc (reflet rasant) : bosse sans marche, sommet au joint du bout
import numpy as np, sys
from k66 import cam,contour,E,S,lisse,ray,SRC,J,Image,ImageDraw
from k59 import B as JB
from scipy.optimize import least_squares
CD=np.array([(3749,1866.5),(3760,1846.9),(3772.6,1829.6),(3790,1803.7),(3805.0,1786.0),(3817.0,1776.0),(3829.0,1764.1),(3834.6,1757.2),(3840.3,1752.0),(3846.1,1748.0),(3851.9,1744.5),(3857.6,1741.0),(3863.4,1737.6),(3869.2,1733.9),(3874.9,1730.3),(3880.7,1726.6),(3884.7,1722.6),(3886.2,1718.0),(3887.9,1712.9),(3888.8,1706.1),(3889.6,1699.3),(3892.6,1695.0),(3895.0,1691.6),(3910.6,1677.7),(3925.0,1661.5)])
P,c=cam("bl"); th=np.radians(np.arange(-181,-95,1.5)); a=np.arange(-399,-352,.5); JP=np.array(JB)
def nb(a,p): n1,a0,b0,n0=p[:4]; base=np.interp(-a,[363.6,371.5,384,396,404],[2.5,n0,n0,2.2,2.0]); k=np.where(a>-386,np.clip((a0-a)/(a0+386),0,1),np.clip((a-b0)/(-386-b0),0,1)); return base+(n1-base)*k*k*(1.6-.6*k)
def coque_p(T,A,p):
    c_,s=np.cos(T),np.sin(T); n=np.where(c_>0,E._CN(np.maximum(A,E.A_CUL)),nb(A,p)); yc,yt=E._CY(A),E._CT(A); k=np.clip((-388-A)/12,0,1); k=k*k*(3-2*k); y=np.where(c_>0,yc+(yt+.38*k-yc)*np.abs(c_)**(2/n),yc-(yc-E._CB(A))*np.abs(c_)**(2/n)); r=np.maximum(.25*k,1e-9); y=np.where(y>yt-r,yt-r*np.exp(-np.maximum(y-yt+r,0)/r),y)
    kk=np.where(A>-386,np.clip((p[1]-A)/(p[1]+386),0,1),np.clip((A-p[2])/(-386-p[2]),0,1)); kk=kk*kk*(1.6-.6*kk); w=E._CW(A)+p[4]*kk*np.where(c_<0,np.abs(c_)**.5,0); q=np.stack([w*np.sign(s)*np.abs(s)**(2/n),y,A],-1); k=np.clip((E.A_CONE-A)/7.0,0,1); k=(k*k*(3-2*k))[...,None]; return np.where(k<=0,S.point(T,np.minimum(A,-0.0)),np.where(k<1,(1-k)*S.point(T,A)+k*q,q))
X0=np.array([5.0,-377.0,-392.0,2.2,.1,3.5,-3.2]); SC=np.array([1,1,1,.3,.1,1.5,1.5])
def res(p,plein=False):
    f=lambda T,A:coque_p(T,A,p); s=p[5:7]; C=contour("bl",f,a,th)[:,2:]+s; e1=[]
    o=np.argsort(C[:,0]); 
    for q in CD: k=np.argmin(np.hypot(*(C-q).T)); d=np.hypot(*(C-q).T); i=np.argsort(d)[:2]; A_,B_=C[i[0]],C[i[1]]; v=B_-A_; L=np.hypot(*v); e1.append(d[i[0]] if L<1e-6 or L>12 else abs(v[0]*(q-A_)[1]-v[1]*(q-A_)[0])/L)
    t=np.radians(np.arange(92,268,1.0)); q=f(t,np.full(len(t),-386.05)); q=f(t,-386.05-.12*(18-q[:,1])); u=P(q)+s; e2=[]
    for z in JP: A_,B_=u[:-1],u[1:]; k=np.clip(((z-A_)*(B_-A_)).sum(1)/((B_-A_)**2).sum(1),0,1); e2.append(np.hypot(*(z-A_-k[:,None]*(B_-A_)).T).min())
    return (np.array(e1),np.array(e2)) if plein else np.r_[e1,e2,.5*(p-X0)/SC]
if __name__=="__main__":
    e=res(X0,True); print("depart",e[0].round(1).tolist(),e[1].round(1).tolist()); r=least_squares(res,X0,x_scale=SC,diff_step=2e-3,max_nfev=20); e=res(r.x,True); print("ajuste",r.x.round(2).tolist()); print(e[0].round(1).tolist(),e[1].round(1).tolist())
