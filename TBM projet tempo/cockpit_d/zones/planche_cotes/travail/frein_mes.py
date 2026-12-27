# frein_mes.py : cotes de la poignee PARK BRAKE lues sur la photo E (poignee sur OFF, lame verticale)
import sys; sys.path.insert(0,"."); 
import ortho as O, numpy as np
from scipy.optimize import least_squares
q=O.proj(O.C["E"],O.Pinv(O.H_de("bas",np.array([-330,-255,-255,-330.]),np.array([-75,-75,5,5.]),0.0))); x0,y0=q.min(0); e=1500/(q.max(0)[0]-x0)
P0=O.H_de("bas",np.array([-319.3]),np.array([-41.5]),0.0)[0]
def px(p): p=np.atleast_2d(np.array(p,float)); X=P0+np.c_[-p[:,0],p[:,1],-p[:,2]]/25.4; return (O.proj(O.C["E"],O.Pinv(X))-(x0,y0))*e
J=px([(0,0,0),(1,0,0),(0,1,0),(0,0,1),(0,0,20),(0,0,30)]); print("origine",J[0].round(1),"d/x'",(J[1]-J[0]).round(2),"d/y'",(J[2]-J[0]).round(2),"d/z'",(J[3]-J[0]).round(2)); 
t=np.linspace(0,2*np.pi,181)
def cercle(xc,yc,r,z): return px(np.c_[xc+r*np.cos(t),yc+r*np.sin(t),np.full(181,z)])

for xc in (-1.0,0.0,1.0):
    def res(p):
        yc,rb,z1,z0=p; F=cercle(xc,yc,rb,z1); A=cercle(xc,yc,rb,z0); return [F[:,0].min()-485,F[:,1].min()-722,F[:,1].max()-1138,A[:,0].min()-340]
    s=least_squares(res,[0,11,16,5]); yc=s.x[0]
    def lame(p):
        tt,zb,zf,L=p; a=px([(xc-tt/2,yc-L,zb),(xc-tt/2,yc,zf),(xc+tt/2,yc,zf)]); return [a[0,0]-643,a[0,1]-1266,a[1,0]-797,a[2,0]-863]
    r=least_squares(lame,[8,18,30,15]); print("xc %.1f | cylindre yc %.2f r %.2f face z %.2f creux z %.2f ecarts %s | lame e %.2f dos %.2f avant %.2f bas %.2f ecarts %s"%(xc,*s.x,np.round(s.fun,1),*r.x,np.round(r.fun,1)))
    zf=r.x[2]; tt=r.x[0]
    for y,xl,xr in ((740,800,857),(900,798,863),(1060,794,855),(1150,790,843),(1210,785,830)):
        # largeur de la face avant a plusieurs hauteurs : x' des deux bords, a z' = avant
        f=lambda q,X: least_squares(lambda w:(px([(w[0],w[1],zf)])[0]-(X,y)),[0,0]).x
        a,b=f(0,xl),f(0,xr); print("     hauteur y' %.1f : bords x' %.2f a %.2f, largeur %.2f"%(a[1]-yc,a[0],b[0],b[0]-a[0]))
