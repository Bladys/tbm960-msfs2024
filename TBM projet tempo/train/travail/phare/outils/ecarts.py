# decalage residuel photo / rendu, zone par zone : maximum de correlation des gradients orientes, au centieme de pouce
from compare import *
from scipy.ndimage import gaussian_filter, sobel, shift as decale
def grad(im,s): g=gaussian_filter(im.mean(2) if im.ndim==3 else im,s); return sobel(g,1),sobel(g,0)
def ecart(a,b,ppp,maxi=.09,s=2.0):
    """decalage (dx,dy) en pouces a appliquer au rendu b pour tomber sur la photo a ; et valeur de la correlation. Le signe du contraste est ignore (angles doubles)."""
    ax,ay=grad(a,s); bx,by=grad(b,s); f=lambda x,y:((x+1j*y)**2/np.maximum(np.hypot(x,y),1e-6)); A,B=f(ax,ay),f(bx,by); m=int(maxi*ppp); best=(-9,0,0); H={}
    A_=A[m:-m,m:-m]; na=np.sqrt((abs(A_)**2).sum())
    for dy in range(-m,m+1):
        for dx in range(-m,m+1):
            B_=B[m-dy:B.shape[0]-m-dy,m-dx:B.shape[1]-m-dx]; c=float((A_*B_.conj()).real.sum()/(na*np.sqrt((abs(B_)**2).sum())+1e-9)); H[dx,dy]=c
            if c>best[0]: best=(c,dx,dy)
    c,dx,dy=best; p=lambda l,o,r: 0 if abs(l-2*o+r)<1e-9 else .5*(l-r)/(l-2*o+r)
    fx=p(H.get((dx-1,dy),c),c,H.get((dx+1,dy),c)); fy=p(H.get((dx,dy-1),c),c,H.get((dx,dy+1),c)); return (dx+fx)/ppp,-(dy+fy)/ppp,c
def zone_L(nom,u0,v0,u1,v1,ppp=160):
    P,W_,H_=grille_L(u0,v0,u1,v1,ppp); return ecart(echant(P).reshape(H_,W_,3),rendu(P,nom).reshape(H_,W_,3),ppp)
if __name__=="__main__":
    PAS_X,PAS_Y,CX,CY=.9396,.8175,-.005,.023; OPT=[(CX+PAS_X*i,CY+PAS_Y*j) for i,j in ((-1,1),(0,1),(1,1),(-1.5,0),(1.5,0),(-1,-1),(0,-1),(1,-1))]; Z={}
    for k,(x,y) in enumerate(OPT): Z["optique %d"%(k+1)]=(x-.62,y-.68,x+.62,y+.68)
    Z["WAT"]=(-.85,-.35,.75,.38); Z["FLYWAT.COM"]=(-.75,-1.92,.75,-1.40)
    for n,(x,y) in zip(("puits haut droit","puits haut gauche","puits bas droit","puits bas gauche"),((-.49,1.38),(.472,1.38),(-.473,-1.40),(.45,-1.40))): Z[n]=(x-.36,y-.36,x+.36,y+.36)
    for n,(x,y) in (("collier haut",(0,2.33)),("collier gauche image",(-2.33,0)),("collier droit image",(2.33,0)),("collier bas gauche",(-1.45,-1.80)),("collier bas droit",(1.45,-1.80)),("joint, tour complet",(0,0))):
        r=.40 if n[0]=="c" else 2.55; Z[n]=(x-r,y-r,x+r,y+r)
    L=[]
    for n,z in Z.items():
        e=zone_L("face",*z,ppp=90 if n[:5]=="joint" else 160); L.append(e); print("ECART %-22s dx %+.3f  dy %+.3f in  (correlation %.2f)"%(n,*e))
    e=np.array(L); print("ECART moyenne dx %+.3f dy %+.3f ; quadratique %.3f in ; maximum %.3f in"%(e[:,0].mean(),e[:,1].mean(),np.sqrt((e[:,:2]**2).sum(1).mean()),np.hypot(e[:,0],e[:,1]).max()))
