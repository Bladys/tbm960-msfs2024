# arete du bord de fuite au coude, triangulee entre F-HEGM (retournee) et F-HAHF 651 ; ecart au modele : dn (vers l'exterieur, dans le plan de face) et da (vers l'arriere), in
import sys, io, contextlib, math
src=open(sys.argv[2]+"/cinq.py",encoding="utf-8").read(); src=src[:src.rindex('if __name__')]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
E=sys.argv[2]; J=__import__("json").load(open(E+"/photos_saumon.json",encoding="utf-8"))["cameras"]
def cam_(c):
    R,P,f,W,H=np.array(c["R"]),np.array(c["pos"]),c["f"],c["w"],c["h"]
    def g(X): q=(X-P)@R.T; return np.stack([W/2+f*q[...,0]/q[...,2], H/2+f*q[...,1]/q[...,2]],-1)
    return g
g1,g2=cam_(J["hegm"]),cam_(J["hahf651"])
def contour(photo,xs,y0,sens,seuil,sig):
    L=gaussian_filter(np.asarray(Image.open(photo).convert("L"),float),sig); r=[]
    for x in xs:
        c=L[:,int(x)]; y=int(y0(x)); n=0
        while y<len(c)-1 and n<400 and ((c[y]>seuil) if sens<0 else (c[y]<seuil)): y+=1; n+=1
        a,b=c[y-1],c[y]; r.append((x,y-1+(a-seuil)/(a-b) if a!=b else y))
    return np.array(r)
BFp=lambda q: brut(np.atleast_1d(np.asarray(q,float)),np.ones(np.size(q)))
q0=np.arange(240,254.01,.25); u1,u2=g1(BFp(q0)),g2(BFp(q0))
C1=contour(sys.argv[3],np.arange(3870,4600,6),lambda x: np.interp(x,u1[:,0],u1[:,1])-25,-1,62,1.2)
x2=np.array([x for x in np.arange(2962,3098,1) if not (2965<=x<=2979 or 2989<=x<=3003 or 3011<=x<=3019)]); C2=contour(sys.argv[4],x2,lambda x: np.interp(x,u2[:,0],u2[:,1])-6,1,120,.5)
print("C1",[(int(a),round(float(b),1)) for a,b in C1[::8]]); print("C2",[(int(a),round(float(b),1)) for a,b in C2[::6]])
f1=lambda x: np.interp(x,C1[:,0],C1[:,1]); f2=lambda x: np.interp(x,C2[:,0],C2[:,1])
import surface_aile as S
ext=np.array(S.SILHOUETTE_EXT); sx,sy=ext[:,0]/.0254,S.H_SOMMET+ext[:,1]/.0254
print("  q     BF(x,y,a)               dn     da   | residus px | ecart de face mesure (in, + = photo plus a l'exterieur)")
for q in np.arange(240.5,253.6,.75):
    P=BFp(q)[0]; T=BFp(q+.05)[0]-BFp(q-.05)[0]; t=T[:2]/np.linalg.norm(T[:2]); n=np.array([t[1],-t[0],0.]); d=np.zeros(2)
    F=lambda d: (lambda X: np.array([g1(X[None])[0][1]-f1(g1(X[None])[0][0]), g2(X[None])[0][1]-f2(g2(X[None])[0][0])]))(P+d[0]*n+np.array([0,0,-d[1]]))
    for _ in range(25):
        r=F(d); M=np.stack([(F(d+e)-r)/.02 for e in (np.array([.02,0]),np.array([0,.02]))],1); s=np.linalg.lstsq(M+1e-9*np.eye(2),r,rcond=None)[0]; d=d-np.clip(s,-.3,.3)
    tt=np.linspace(-1,1,401); X=brut(np.full(401,q),tt); k=X[:,:2]@n[:2]; i=k.argmax(); Z=X[i]; e=((np.stack([sx,sy],1)-Z[:2])@n[:2])[np.argmin(np.abs((np.stack([sx,sy],1)-Z[:2])@t))]
    print("%6.2f %s %6.2f %6.2f | %s cond %.0f | %.2f (extreme a tau %.2f, depasse BF de %.2f)"%(q,P.round(2).tolist(),d[0],d[1],F(d).round(1).tolist(),np.linalg.cond(M),e,tt[i],k[i]-P[:2]@n[:2]))
