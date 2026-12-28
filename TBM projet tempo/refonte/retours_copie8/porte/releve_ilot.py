# trace rouge de l'utilisateur (point 5) projete sur le dessus de l'ilot (surface moyenne de pieces6_porte8) et compare a notre contour
import sys, numpy as np; src=open("refonte/retours_copie8/porte/releve.py",encoding="utf-8").read(); exec(src[:src.index("import peau as K")]); import pieces6_porte8 as Q, pieces6_porte as PP
w=np.load(D+"cale3_0.npy"); px=lambda X,Y:(X/.9,1000+Y/.9); C,n,m,u,v=Q._axes(); R=rot(w[:3]); o=w[3:6]
def sur(X,Y):
    x,y=px(X,Y); r=R.T@np.array([(x-w[7])/w[6],(y-w[8])/w[6],1.]); r/=np.linalg.norm(r); t=np.linspace(5,80,3000); L=o+r*t[:,None]; f=(L*0)[:,0]
    S,N=Q.surface(Q.uv_(L)); f=((L-S)*N).sum(1); k=np.flatnonzero(np.sign(f[1:])!=np.sign(f[:-1])); return [L[i] for i in k]
def proj(P): c=(np.atleast_2d(P)-o)@R.T; return np.stack([w[6]*c[:,0]/c[:,2]+w[7],w[6]*c[:,1]/c[:,2]+w[8]],1)
tr=[(512,575),(545,535),(585,490),(583,455),(583,420),(600,390),(640,370),(690,390),(715,430),(718,470),(690,525),(620,598)]
for nom,T in (("trace",tr),("fente",[(562,552),(600,520),(650,515),(615,552)]),("bague",[(588,428),(640,378),(690,428),(640,478)])):
    for p in T:
        H=sur(*p); print(nom,p,[tuple(np.r_[h,Q.uv_(h)[0]].round(2)) for h in H][:2])
print("C",C.round(2),"n",n.round(2),"u",u.round(2),"v",v.round(2)); c=Q.contour_ilot(); S,_=Q.surface(c[::40]); q=proj(S); print("notre contour px",[(round(a*.9),round((b-1000)*.9)) for a,b in q]); print("uv",c[::40].round(2).tolist()); print("bouche px",[(round(a*.9),round((b-1000)*.9)) for a,b in proj(PP.BUSE[1][0])])
print("BORD REEL"); 
for X,Y in [(470,170),(560,135),(640,140),(425,250),(418,330),(408,470),(385,550),(340,600),(300,630),(250,650),(805,400),(800,530),(700,630),(560,735)]:
    H=sur((480+X/2.6)*.9,((1360+Y/2.6)-1000)*.9); print((X,Y),[tuple(float(z) for z in np.r_[h,Q.uv_(h)[0]].round(2)) for h in H][:3])
