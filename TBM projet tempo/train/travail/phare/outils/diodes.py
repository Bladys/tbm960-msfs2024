# centres des huit diodes (tache jaune) en pixels d'origine, puis pose de la grille : pas, roulis, profondeur
from bords import *
A0=(.113,.015); C0=(-.030,.084)                     # lacet et tangage lus sur les deux cercles, centre dans le plan z = 0
APPROX=[(-.95,.92),(-.015,.92),(.94,.93),(-1.43,.10),(1.375,.11),(-1.0,-.72),(-.065,-.715),(.865,-.715)]
def diodes(k="06"):
    im,x0,y0,e,b=capture(k); q=px(de_glace(np.array(APPROX))); out=[]
    for x,y in q:
        cx,cy=(x-x0)/e,(y-y0)/e; r=int(14/e); j0,i0=int(cx)-r,int(cy)-r; m=im[i0:i0+2*r+1,j0:j0+2*r+1]; w=np.clip((m[...,0]+m[...,1])/2-m[...,2]-60,0,None); I,J=np.mgrid[i0:i0+2*r+1,j0:j0+2*r+1]
        for _ in range(4):
            sx,sy=(w*J).sum()/w.sum(),(w*I).sum()/w.sum(); w=w*(np.hypot(J-sx,I-sy)<8/e)
        out.append((x0+e*(sx+.0),y0+e*(sy+.0)))
    return np.array(out)
def repere_glace(a,b,roulis):
    n=np.array([-a,-b,1.0]); n/=np.linalg.norm(n); x=np.array([1.0,0,0]); x=x-(x@n)*n; x/=np.linalg.norm(x); y=np.cross(n,x); c,s=math.cos(math.radians(roulis)),math.sin(math.radians(roulis)); return np.stack([c*x+s*y,-s*x+c*y,n],1)      # colonnes : x, y, n dans (u,v,w)
GR=np.array([(-1,1),(0,1),(1,1),(-1.5,0),(1.5,0),(-1,-1),(0,-1),(1,-1)],float)
def pix_L(P):                                          # points du repere (u,v,w) -> pixels
    P=np.atleast_2d(P); return px(O+P[:,:1]*XL+P[:,1:2]*YL+P[:,2:3]*ZL)
if __name__=="__main__":
    q=diodes("06"); print(np.round(dans_glace(q),3))
    q28=diodes("28"); print("ecart 28 - 06 en pixels",np.round(q28-q,1).tolist())
    for fixe in (True,False):
        def res(p):
            a,b=(A0 if fixe else p[6:8]); M=repere_glace(a,b,p[0]); G=np.stack([GR[:,0]*p[1],GR[:,1]*p[2],np.full(8,p[3])],1)@M.T+np.array([p[4],p[5],0]); return (pix_L(G)-q).ravel()
        s=least_squares(res,[0,.94,.815,-.5,*C0]+([] if fixe else list(A0))); print("fixe" if fixe else "libre","roulis %.2f pas %.4f rangee %.4f (rapport %.4f) prof %.2f centre (%.3f, %.3f)"%(*s.x[:3],s.x[2]/s.x[1],*s.x[3:6]),"tilt",s.x[6:],"reste px %.2f"%np.sqrt((s.fun**2).mean()))
    # centre impose sur l'axe des cercles : la profondeur devient lisible
    for zref in (0,):
        def res(p):
            M=repere_glace(*A0,p[0]); G=np.stack([GR[:,0]*p[1],GR[:,1]*p[2],np.full(8,p[3])],1)@M.T+np.array([*C0,0]); return (pix_L(G)-q).ravel()
        s=least_squares(res,[0,.94,.815,-.5]); print("centre impose : roulis %.2f pas %.4f rangee %.4f prof %.3f"%tuple(s.x),"reste px %.2f"%np.sqrt((s.fun**2).mean()))
