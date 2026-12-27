# extraction des bords du rendu Daher (roue, jante, montants) ; sort un npz de points
import sys, numpy as np
from PIL import Image
im=np.array(Image.open(sys.argv[1]).convert('RGB')).astype(float); g=im.mean(2)
H,W=g.shape
def samp(x,y):
    x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=x-x0; fy=y-y0
    return (g[y0,x0]*(1-fx)*(1-fy)+g[y0,x0+1]*fx*(1-fy)+g[y0+1,x0]*(1-fx)*fy+g[y0+1,x0+1]*fx*fy)
def ell(P):
    x,y=P[:,0],P[:,1]; mx,my=x.mean(),y.mean(); s=max(x.std(),y.std()); X=(x-mx)/s; Y=(y-my)/s
    A=np.c_[X*X,X*Y,Y*Y,X,Y,np.ones_like(X)]; _,_,V=np.linalg.svd(A); a,b,c,d,e,f=V[-1]
    M=np.array([[a,b/2],[b/2,c]]); cen=np.linalg.solve(-2*M,[d,e]); k=cen@M@cen-f
    w,U=np.linalg.eigh(M/k); ax=1/np.sqrt(w)*s; return cen*s+[mx,my],ax,U
# jante : clair -> noir
c=np.array([1409.,816.]); R=[]
for t in np.radians(np.arange(0,360,2)):
    r=np.arange(60,150,.25); v=samp(c[0]+r*np.cos(t),c[1]+r*np.sin(t))
    # dernier passage au dessus de 100
    k=np.where(v>100)[0]
    if len(k)==0: continue
    # premier passage sous 80 apres r>80
    kk=[i for i in range(len(r)-1) if r[i]>80 and v[i]>=100 and v[i+1]<100]
    if kk: 
        i=kk[0]; rr=r[i]+(v[i]-100)/(v[i]-v[i+1])*.25; R.append((c[0]+rr*np.cos(t),c[1]+rr*np.sin(t),np.degrees(t)))
R=np.array(R); cen,ax,U=ell(R[:,:2]); 
def resid(P,cen,ax,U):
    q=(P-cen)@U; return (np.sqrt((q/ax)**2@np.ones(2))-1)*ax.mean()
e=resid(R[:,:2],cen,ax,U); m=np.abs(e)<1.2
for _ in range(4):
    cen,ax,U=ell(R[m,:2]); e=resid(R[:,:2],cen,ax,U); m=np.abs(e)<.8
print('jante: centre',cen,'demi-axes',ax,'axes',U.ravel(),'n',m.sum(),'rms',e[m].std())
rim=R[m,:2]
# pneu : partie haute (fond clair -> noir), en venant de l'exterieur
T=[]
c2=np.array([1452.,816.])
for t in np.radians(np.arange(-178,60,2)):
    r=np.arange(230,120,-.25); x=c2[0]+r*np.cos(t); y=c2[1]+r*np.sin(t); v=samp(x,y)
    kk=[i for i in range(len(r)-1) if v[i]>=60 and v[i+1]<60 and v[min(i+24,len(v)-1)]<25 and v[min(i+12,len(v)-1)]<25]
    if kk:
        i=kk[-1] if False else kk[0]; T.append((x[i],y[i],np.degrees(t),r[i]))
T=np.array(T); np.set_printoptions(suppress=True,precision=2,linewidth=160)
print(T[:, [2,3,0,1]])
np.savez(sys.argv[2],rim=rim,tire=T)
