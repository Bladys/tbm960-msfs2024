# place les poulies de la figure 7.4.1 dans le plan de l'aile (homographie sur braquets connus)
import numpy as np
from scipy.optimize import least_squares
inch=0.0254
def arm(a): return (43.25-a)*inch
# plan : (|x| m, bras m) ; page : points
P=[((3.776,arm(-167.6)),(270.2,342.2)),((4.989,arm(-165.5)),(297.9,357.9)),((4.989,arm(-168.6)),(300.0,357.4)),((3.776,arm(-170.7)),(272.6,341.7)),
   ((5.10,arm(-167.1)),(301.5,358.0)),((6.10,arm(-165.0)),(326.7,372.0)),((5.10,arm(-182.0)),(312.5,354.8)),((6.10,arm(-178.5)),(335.5,368.2))]
c=lambda y:1.8421-0.11876*y
LE=lambda y:4.7695-c(y)/4
TE=lambda y:4.7695+0.75*c(y)
def H(p,X):
    X=np.atleast_2d(X); w=p[6]*X[:,0]+p[7]*X[:,1]+1
    return np.c_[(p[0]*X[:,0]+p[1]*X[:,1]+p[2])/w,(p[3]*X[:,0]+p[4]*X[:,1]+p[5])/w]
def dl(q,a,b):
    a=np.array(a);b=np.array(b);d=(b-a)/np.hypot(*(b-a)); n=np.array([-d[1],d[0]]); return (q-a)@n
A=np.array([p[0] for p in P]);B=np.array([p[1] for p in P])
ys=np.array([1.2,2.5,3.8,5.2,5.9])
def res(p,lignes=True):
    r=list(((H(p,A)-B)).ravel())
    if lignes:
        r+=list(dl(H(p,np.c_[ys,LE(ys)]),(168.9,320.2),(307.2,384.2)))
        r+=list(dl(H(p,np.c_[ys,TE(ys)]),(215.1,297.6),(335.3,368.1)))
    return np.array(r)
# depart : affine
M=np.c_[A,np.ones(len(A))]; k,_,_,_=np.linalg.lstsq(M,B,rcond=None)
p0=np.r_[k[:,0],k[:,1],0,0]
for nom,lig in (("8 coins seuls",False),("coins + bords d'attaque et de fuite",True)):
    s=least_squares(lambda p:res(p,lig),p0,x_scale=np.maximum(abs(p0),1e-3))
    p=s.x; r=res(p,lig); print("==",nom,"residu eff. %.2f pt, max %.2f"%(np.sqrt(np.mean(r**2)),abs(r).max()))
    print(np.round((H(p,A)-B),1).tolist())
    h=np.array([[p[0],p[1],p[2]],[p[3],p[4],p[5]],[p[6],p[7],1]]); hi=np.linalg.inv(h)
    def inv(u,v):
        q=hi@np.array([u,v,1.0]); return q[0]/q[2],q[1]/q[2]
    for n,u,v in (("poulie 1 (pres emplanture)",203.9,308.5),("poulie 2",215.7,316.9),("poulie 3",221.6,319.0),("poulie 4 haut",261.9,340.4),("poulie 5 bas",261.7,343.4),
                  ("tambour spoiler",271.65,347.35),("tambour spoiler 2e joue",273.0,346.3),("poulie 6",278.4,349.4),("poulie 7",296.1,358.75),("tambour aileron",317.1,371.8),
                  ("levier spoiler bas",275.9,347.4),("levier spoiler haut",276.8,346.0),("guignol aileron a",315.8,374.2),("guignol aileron b",319.9,375.2),("bielle depart",319.9,377.9),("bielle arrivee",328.3,373.3),
                  ("bord attaque emplanture",168.9,320.2),("bord attaque saumon",307.2,384.2),("bord fuite emplanture",215.1,297.6),("bord fuite saumon",335.3,368.1)):
        y,m=inv(u,v); a=43.25-m/inch
        ch=(m-LE(y))/c(y)
        print("  %-26s |x| %.2f m  (%.0f in)  a %.1f in  soit %.0f %% de corde"%(n,y,y/inch,a,ch*100))
