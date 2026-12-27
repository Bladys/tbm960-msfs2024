# quoi.py ox,oy,oz:tx,ty,tz:champ LxH px,py ... : pieces rencontrees par le rayon de ces pixels
import sys; AA=sys.argv[1:]; s=open("vues.py").read(); i=s.index("W,H=("); sys.argv=["vues.py","x_","neuf=pose.npz"]; exec(s[:i])
import numpy as np
X=AA[0].split(":"); K=np.asarray(regarde(tuple(map(float,X[0].split(","))),tuple(map(float,X[1].split(","))),float(X[2])),float); W,H=map(int,AA[1].split("x")); o,a_,r,tg=K[:3],K[3:6],K[6:9],K[9]; h_=np.cross(r,a_); T_=S.P
for p in AA[2:]:
    x,y=map(float,p.split(",")); d=a_+r*((x+.5)/W*2-1)*tg*W/H+h_*(1-(y+.5)/H*2)*tg; e1=T_[:,1]-T_[:,0];e2=T_[:,2]-T_[:,0];h=np.cross(d,e2);D=(e1*h).sum(1);D[np.abs(D)<1e-16]=np.nan;q0=o-T_[:,0];a=(q0*h).sum(1)/D;q=np.cross(q0,e1);v=(q@d)/D;w=(e2*q).sum(1)/D;g=np.flatnonzero((a>=0)&(v>=0)&(a+v<=1)&(w>0)); print(p)
    for i in g[np.argsort(w[g])][:6]: Q=(o+d*w[i])/.0254; print("   %.4f"%w[i],S.pieces[S.M[i]]["noeud"],S.pieces[S.M[i]]["mat"],"deux" if S.pieces[S.M[i]]["deux"] else "","face" if S.G[i]@d<0 else "DOS","pos",Q.round(2),"N",S.N[i][0].round(1), "G", S.G[i].round(1), i-np.flatnonzero([S.pieces[k]["noeud"].startswith("NEUF") for k in S.M])[0])
