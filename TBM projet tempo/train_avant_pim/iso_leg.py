# Lit la figure 7.4.4 du manuel TBM 980 : verifie que la vue est isometrique, puis mesure la jambe en diametres de roue
import sys, math, pymupdf
import numpy as np
d = pymupdf.open(sys.argv[1]); p = d[673]
dr = p.get_drawings()
def bez(q, n=12):
    t = np.linspace(0,1,n)[:,None]; q = np.array([[a.x,a.y] for a in q])
    return (1-t)**3*q[0]+3*(1-t)**2*t*q[1]+3*(1-t)*t**2*q[2]+t**3*q[3]
def pts(k, only=None):
    out=[]
    for i,it in enumerate(dr[k]["items"]):
        if only is not None and i not in only: continue
        if it[0]=="c": out.append(bez(it[1:5]))
        elif it[0]=="l": out.append(np.array([[it[1].x,it[1].y],[it[2].x,it[2].y]]))
    return np.vstack(out)
def fit(P):
    x,y=P[:,0],P[:,1]; mx,my=x.mean(),y.mean(); x=x-mx; y=y-my
    D1=np.c_[x*x,x*y,y*y]; D2=np.c_[x,y,np.ones_like(x)]
    S1=D1.T@D1; S2=D1.T@D2; S3=D2.T@D2; T=-np.linalg.inv(S3)@S2.T
    M=S1+S2@T; M=np.array([M[2]/2,-M[1],M[0]/2])
    w,v=np.linalg.eig(M); v=np.real(v); c=4*v[0]*v[2]-v[1]**2; a1=v[:,np.argmax(c)]
    a2=T@a1; A,B,C,Dd,E,Ff=*a1,*a2
    M2=np.array([[A,B/2],[B/2,C]]); ctr=np.linalg.solve(2*M2,-np.array([Dd,E]))
    k=ctr@M2@ctr-Ff; w,v=np.linalg.eigh(M2/k); r=1/np.sqrt(w)
    i=np.argmax(r); j=1-i
    res=np.abs(np.sqrt(np.einsum('ij,jk,ik->i',np.c_[x,y]-ctr,M2/k,np.c_[x,y]-ctr))-1).max()
    return ctr+[mx,my], r[i], r[j], math.degrees(math.atan2(-v[1,i],v[0,i]))%180, res
for name,k in [("pneu, flanc proche (121)",121)]:
    c,a,b,ang,res=fit(pts(k)); print(name,"centre %.2f %.2f  a=%.3f b=%.3f a/b=%.3f  grand axe %.1f deg  ecart max %.3f"%(c[0],c[1],a,b,a/b,ang,res))
c,a,b,ang,res=fit(pts(87)); print("pneu, flanc eloigne (87) centre %.2f %.2f a=%.3f b=%.3f a/b=%.3f %.1f ecart %.3f"%(c[0],c[1],a,b,a/b,ang,res))
# deux flancs ensemble : meme ellipse decalee le long de l'essieu (3.31,1.91)
Q=np.vstack([pts(121), pts(87)+np.array([3.31,1.91])]); c,a,b,ang,res=fit(Q); print("deux flancs ramenes centre %.2f %.2f a=%.3f b=%.3f a/b=%.3f %.1f ecart %.3f"%(c[0],c[1],a,b,a/b,ang,res))
for nm,only in [("jante exterieure (117, 3 dernieres)",[3,4,5])]:
    c2,a2,b2,ang2,res2=fit(pts(117,only)); print(nm,"centre %.2f %.2f a=%.3f b=%.3f a/b=%.3f %.1f ecart %.3f"%(c2[0],c2[1],a2,b2,a2/b2,ang2,res2))
c3,a3,b3,ang3,res3=fit(pts(96)); print("bout d'essieu (96) centre %.2f %.2f a=%.3f b=%.3f a/b=%.3f %.1f ecart %.3f"%(c3[0],c3[1],a3,b3,a3/b3,ang3,res3))
c4,a4,b4,ang4,res4=fit(pts(89)); print("haut du cylindre (89) centre %.2f %.2f a=%.3f b=%.3f a/b=%.3f %.1f ecart %.3f"%(c4[0],c4[1],a4,b4,a4/b4,ang4,res4))
