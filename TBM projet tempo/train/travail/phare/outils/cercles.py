# ajuste des cercles aux bords concentriques lus dans l'image deroulee : r(a) = uc cos a + vc sin a + R (petits decalages)
from redresse import *
from scipy.ndimage import gaussian_filter1d
S=TR+"/travail/phare/ref/"; P=np.load(S+"polaire.npy").mean(2); r0,ppp=1.6,450.0; A=np.radians(np.arange(P.shape[0])*.25); G=gaussian_filter1d(P,2.0,axis=1,order=1); 
def ajuste(R,vc,uc,signe,larg=.05,sauf=((255,285),),tours=6,nom="",forme=0):
    """signe +1 : l'intensite croit avec r ; -1 : decroit ; 2 : ligne sombre ; -2 : ligne claire"""
    p=np.array([R,uc,vc],float); P2=gaussian_filter1d(P,2.0,axis=1,order=2) if abs(signe)==2 else G
    for t_ in range(tours):
        rp=p[0]+p[1]*np.cos(A)+p[2]*np.sin(A); L=larg if t_<3 else larg*.6; X=[];Y=[];Wt=[]
        for i,a in enumerate(A):
            d=math.degrees(a)
            if any(s0<=d<=s1 for s0,s1 in sauf): continue
            c=(rp[i]-r0)*ppp; j0,j1=int(max(1,c-L*ppp)),int(min(P.shape[1]-2,c+L*ppp))
            if j1-j0<5: continue
            g=P2[i,j0:j1]*(np.sign(signe) if abs(signe)!=2 else np.sign(signe)); k=int(g.argmax())
            if g[k]<=0 or k in (0,len(g)-1): continue
            q=.5*(g[k-1]-g[k+1])/(g[k-1]-2*g[k]+g[k+1]+1e-9); X.append(a);Y.append(r0+(j0+k+q+.5)/ppp);Wt.append(g[k])
        X,Y,Wt=map(np.array,(X,Y,Wt)); M=np.stack([np.ones(len(X)),np.cos(X),np.sin(X)],1); w=np.minimum(Wt,np.median(Wt)); 
        for _ in range(5):
            s=np.sqrt(w); p,*_x=np.linalg.lstsq(M*s[:,None],Y*s,rcond=None); e=Y-M@p; mad=np.median(np.abs(e))*1.5+1e-4; w=np.minimum(Wt,np.median(Wt))*(np.abs(e)<3*mad)
    print("%-34s R %.3f  centre u %+.3f v %+.3f   z estime par v %+.2f   reste %.4f  (%d pts)"%(nom,p[0],p[1],p[2],p[2]/.338,mad/1.5,len(X))); return p
if __name__=="__main__":
    ajuste(2.225,.10,0,+1,.06,((250,290),),nom="bord interieur blanc du collier")
    ajuste(1.95,.13,0,-2 if 0 else 2,.04,((186,215),(250,290)),nom="ligne sombre, bord de glace")
    ajuste(2.40,.06,0,+1,.05,((0,28),(80,150),(150,360)),nom="bord ext collier 28-80 (rouge)")
