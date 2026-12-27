# ellipse floue ajustee au disque sombre (centre, demi-axes, angle, flou, fond plan) ; puis distance au joint en rayons du disque
import sys; sys.path.insert(0,"."); from mesure import *; from scipy.optimize import least_squares; from scipy.ndimage import gaussian_filter
import importlib.util
exec(open("red/raml.py").read().split("for ph,d in D.items()")[0])
def ellipse(im,b,c0,ax0,ang0,ss=4,flou0=1.0):
    I=im[b[1]:b[3],b[0]:b[2]].astype(float); H,W=I.shape; yy,xx=np.mgrid[0:H*ss,0:W*ss]; X,Y=(xx+.5)/ss+b[0],(yy+.5)/ss+b[1]; gx,gy=np.meshgrid(np.arange(W)+.5-W/2,np.arange(H)+.5-H/2)
    def mod(p):
        cx,cy,A,B,t,s=p[:6]; c,k=np.cos(t),np.sin(t); u=(X-cx)*c+(Y-cy)*k; v=-(X-cx)*k+(Y-cy)*c; r=np.sqrt((u/A)**2+(v/B)**2); m=np.clip((1-r)*min(A,B)*ss+.5,0,1); m=gaussian_filter(m,abs(s)*ss).reshape(H,ss,W,ss).mean((1,3)); G=np.stack([np.ones(H*W),gx.ravel(),gy.ravel(),(gx*gy).ravel(),(gx**2).ravel(),(gy**2).ravel(),m.ravel(),(m*gx).ravel(),(m*gy).ravel()],1); q,*_=np.linalg.lstsq(G,I.ravel(),rcond=None); return G@q-I.ravel(),q
    r=least_squares(lambda p: mod(p)[0],[*c0,*ax0,ang0,flou0],x_scale=[1,1,1,1,.1,.5]); return r.x,mod(r.x)[1],np.sqrt((r.fun**2).mean())
if __name__=="__main__":
    for ph,b,c0,ax,an in (("a960",(2062,1779,2106,1800),(2084.3,1789),(14,4.5),.2),("a980",(2508,1094,2546,1120),(2527.6,1106.9),(11.5,5),-.2)):
        for nom,im in (("gris",image(ph).mean(2)),("vert",image(ph)[...,1])):
            p,q,e=ellipse(im,b,c0,ax,an); print(ph,nom,"centre %.2f %.2f demi-axes %.2f %.2f angle %.1f flou %.2f  fond %.0f contraste %.0f reste %.1f"%(p[0],p[1],p[2],p[3],np.degrees(p[4]),p[5],q[0],q[6],e))
        x,a=peau(ph,p[:2]); Ja=(cam(ph,S.toit(np.array([x]),np.array([a+.5]))[0])[0]-cam(ph,S.toit(np.array([x]),np.array([a-.5]))[0])[0]); Jx=(cam(ph,S.toit(np.array([x+.5]),np.array([a]))[0])[0]-cam(ph,S.toit(np.array([x-.5]),np.array([a]))[0])[0])
        # demi-corde de l'ellipse le long de Ja, distance du centre au joint le long de Ja
        t=Ja/np.linalg.norm(Ja); c,k=np.cos(p[4]),np.sin(p[4]); u,v=t[0]*c+t[1]*k,-t[0]*k+t[1]*c; h=1/np.sqrt((u/p[2])**2+(v/p[3])**2); L=np.array(D[ph]["joint"],float); best=None
        for i in range(len(L)-1):
            A,B=L[i],L[i+1]; M=np.stack([t,-(B-A)],1); s=np.linalg.solve(M,A-p[:2]);
            if -.001<=s[1]<=1.001: best=s[0]
        print("   place camera x %.2f a %.2f ; |Ja| %.2f px/po, |Jx| %.2f ; demi-corde %.2f px ; joint a %.2f px ; rapport %.2f rayons -> %.2f po (R 1.2) ; camera %.2f po ; R vu par la camera %.2f"%(x,a,np.linalg.norm(Ja),np.linalg.norm(Jx),h,best,abs(best)/h,1.2*abs(best)/h,abs(best)/np.linalg.norm(Ja),h/np.linalg.norm(Ja)))
        t=Jx/np.linalg.norm(Jx); u,v=t[0]*c+t[1]*k,-t[0]*k+t[1]*c; h=1/np.sqrt((u/p[2])**2+(v/p[3])**2); print("   le long de x : demi-corde %.2f px -> R vu %.2f po"%(h,h/np.linalg.norm(Jx)))
