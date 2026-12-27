from lobe import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
B=lambda u,v,n=0: O.H_de("bas",np.array([u],float),np.array([v],float),n)[0]
px=lambda X,Y:(480+X/4,50+Y/4)
PTS=[(B(279.4,-57.2),px(226,202)),(B(375.8,-57.2),px(1475,354)),(B(396.6,-56.6),px(1733,375)),(B(340.6,-46.2),px(1040,160)),(B(370.0,-46.2),px(1408,213)),(B(370.0,-65.0),px(1383,450)),(B(340.6,-65.0),px(1012,403))]
COINS=[px(525,640),px(803,680),px(750,938),px(465,895)]       # haut gauche, haut droit, bas droit, bas gauche de la face
c={k:inv(O.C[k][:3]) for k in ("A","D")}
def surplan(k,X): d=X-c[k]; s=((o-c[k])@N-1.5/25.4)/(d@N); Y=c[k]+s*d-o; return Y@U*25.4,Y@V*25.4
def cam(p,X): R_=Ro.from_rotvec(p[3:6]).as_matrix(); q=R_@(np.asarray(X)-p[:3]); return np.array([575.5+p[6]*q[0]/q[2],323.5+p[6]*q[1]/q[2]])
def boite(q):
    cx=o+(q[0]*U+q[1]*V+q[2]*N)/25.4; t=np.radians(q[3]); u_=np.array([-1.,0,0]); v_=np.array([0,np.cos(t),np.sin(t)]); n_=np.array([0,np.sin(t),-np.cos(t)]); w=q[4]/2/25.4; e=q[5]/25.4
    return [cx+a*w*u_+b*w*v_ for a,b in ((-1,1),(1,1),(1,-1),(-1,-1))],[cx+a*w*u_+b*w*v_-e*n_ for a,b in ((-1,1),(1,1),(1,-1),(-1,-1))]
def res(z,dit=False):
    p,q,oA,oD=z[:7],z[7:13],z[13:15],z[15:17]; r=[]
    for X,m in PTS: r+=list((cam(p,X)-m)/1.0)
    F_,G_=boite(q)
    for X,m in zip(F_,COINS): r+=list((cam(p,X)-m)/1.2)
    a=[np.array(surplan("A",X))+oA for X in F_]; b=[np.array(surplan("D",X))+oD for X in F_]; g=[np.array(surplan("A",X))+oA for X in G_]
    r+=[(a[0][0]-318.6)/.4,(a[1][0]-341.7)/.4,(a[0][1]+275.9)/.5,(a[2][1]+300.2)/.5,(b[0][0]-314.6)/.6,(b[1][0]-339.5)/.4,(b[0][1]+273.4)/.4,(b[2][1]+298.8)/.4,(g[0][0]-314.7)/.6,(g[1][1]+272.8)/.8]
    r+=list(oA/1.5)+list(oD/1.0)+[(q[4]-25)/3,(q[5]-12)/6,q[3]/25]
    if dit: print("  A",np.round(a,1).tolist(),"\n  D",np.round(b,1).tolist(),"\n  05d",np.round([cam(p,X)-m for X,m in zip(F_,COINS)],1).tolist(),"\n  reperes",np.round([cam(p,X)-m for X,m in PTS],1).tolist())
    return np.array(r)
best=None
for ex in (-6,0,6,10):
    for ey in (20,26):
        for ea in (-140,-132):
            e=np.array([ex,ey,ea],float); cib=B(340,-57); z_=cib-e; z_/=np.linalg.norm(z_); x_=np.cross(z_,[0,1,0]); x_/=np.linalg.norm(x_); x_=x_ if x_[0]<0 else -x_; y_=np.cross(z_,x_); y_=y_ if y_[1]<0 else -y_; R0=np.stack([x_,y_,z_]); 
            if np.linalg.det(R0)<0: continue
            z0=np.r_[e,Ro.from_matrix(R0).as_rotvec(),900.,325,-283,5,10,24,12,0,0,0,0]
            s=least_squares(res,z0,method="trf",x_scale=np.r_[5,5,5,.2,.2,.2,300,5,5,5,10,2,5,1,1,1,1],max_nfev=400)
            if best is None or s.cost<best.cost: best=s
z=best.x; print("cout",best.cost,"camera",z[:3].round(1),"f",z[6].round()); print("boite u v n",z[7:10].round(1),"inclinaison %.1f cote %.1f profondeur %.1f"%tuple(z[10:13]),"decalages A",z[13:15].round(1),"D",z[15:17].round(1)); res(z,True)
J=best.jac; C_=np.linalg.pinv(J.T@J); print("ecart type",np.sqrt(np.diag(C_))[7:13].round(1))
