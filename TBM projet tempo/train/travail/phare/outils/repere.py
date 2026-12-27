# repere propre du phare (lacet et tangage lus) : L = origine G, colonnes x, y, n. Toutes les images redressees partent de la.
from redresse import *
from PIL import ImageDraw,ImageFont
A0=(.113,.015); C0=(-.030,.084); ROULIS=-2.04
def base(a=A0[0],b=A0[1],roulis=ROULIS):
    n=np.array([-a,-b,1.0]); n/=np.linalg.norm(n); x=np.array([1.0,0,0]); x=x-(x@n)*n; x/=np.linalg.norm(x); y=np.cross(n,x); c,s=math.cos(math.radians(roulis)),math.sin(math.radians(roulis)); return np.stack([c*x+s*y,-s*x+c*y,n],1)
B=base(); U3=np.stack([XL,YL,ZL],1)                  # u,v,w -> T
G0=O+U3@np.array([*C0,0.0]); BT=U3@B                  # origine et base du phare dans T
def L2T(P): return G0+np.atleast_2d(np.asarray(P,float))@BT.T
def T2L(P): return (np.atleast_2d(np.asarray(P,float))-G0)@BT
def pxL(P): return px(L2T(P))
def dans_L(q,z=0.0): return T2L(sur_plan(q,G0+z*BT[:,2],BT[:,2]))[:,:2]
def echant(P,sources=("06","07","7b","28","3l")):
    q=pxL(P); out=np.zeros((len(q),3)); fait=np.zeros(len(q),bool)
    for k in sources:
        im,x0,y0,e,b=capture(k); x,y=(q[:,0]-x0)/e,(q[:,1]-y0)/e; m=~fait&(x>b[0]+1)&(x<b[2]-2)&(y>b[1]+1)&(y<b[3]-2)
        if m.any(): out[m]=lit(im,x[m],y[m]); fait|=m
    return np.clip(out,0,255)
def plan(u0,v0,u1,v1,ppp=300,z=0.0,**k):
    W_,H_=int(round((u1-u0)*ppp)),int(round((v1-v0)*ppp)); U,V=np.meshgrid(u0+(np.arange(W_)+.5)/ppp,v1-(np.arange(H_)+.5)/ppp); return echant(np.stack([U.ravel(),V.ravel(),np.full(U.size,z)],1),**k).reshape(H_,W_,3)
def polaire(r0,r1,ppr=1100,na=1440,z=0.0,**k):
    A=np.radians(np.arange(na)*360/na); r=r0+(np.arange(int((r1-r0)*ppr))+.5)/ppr; RR,AA=np.meshgrid(r,A); return echant(np.stack([(RR*np.cos(AA)).ravel(),(RR*np.sin(AA)).ravel(),np.full(RR.size,z)],1),**k).reshape(na,-1,3)
if __name__=="__main__":
    from polaire2 import image
    S=TR+"/travail/phare/ref/"; print("G0 dans T",np.round(G0,3),"normale T",np.round(BT[:,2],4),"H",np.round(K.dt(*BT[:,2]),4))
    P=polaire(1.70,2.50,1100); np.save(S+"pol3.npy",P); Q=np.clip((P-P.min(1,keepdims=True))*1.0,0,255); image(P,1.70,1100,S+"polaire3.png")
    im=plan(-2.7,-2.7,2.7,2.7,300); Image.fromarray(im.astype(np.uint8)).save(S+"faceL_300.png"); grille(im,-2.7,2.7,300).save(S+"faceL_300g.png")
