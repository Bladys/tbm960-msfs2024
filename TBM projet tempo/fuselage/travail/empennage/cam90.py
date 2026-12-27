# cale N90KJ (profil droit) sur les points 3D connus ; pixels = image "tail.jpg" etendue (u_full*2.775 , (v_full-204)*2.775)
from ortho import *
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
K=2.775
hub=lambda X,Y:((655+X/5.352)*K,(470+Y/5.352-204)*K); nez=lambda X,Y:((1000+X/2.7143)*K,(460+Y/2.7143-204)*K); q=lambda X,Y:(X/1.11765,Y/1.11765)
O=[ # pixel, H, sigma
 (hub(299,255),(-22.37,25.47,-226.13),3),(hub(78,258),(-21.71,25.29,-237.10),3),(hub(303,512),(-25.0,13.0,-225.6),4),
 (hub(795,240),(-22.88,26.07,-201.95),3),(hub(574,243),(-22.42,25.87,-213.05),3),(hub(799,496),(-26.0,13.47,-201.84),3),(hub(578,498),(-25.6,13.19,-212.89),3),
 (hub(1069,229),(-23.67,26.13,-187.72),3),(hub(1075,486),(-25.67,13.72,-188.48),3),(hub(1296,484),(-25.65,14.04,-177.9),3),
 (hub(1783,205),(-23.48,26.98,-153.45),3),(hub(1561,208),(-23.54,26.73,-164.06),3),(hub(1789,460),(-25.61,14.8,-153.54),3),
 (hub(358,80),(0,34.85,-224.7),4),(hub(262,86),(0,34.4,-229.71),4),
 (nez(1773,397),(0,0,21.95),3),(nez(1072,880),(-2.4,-47.44,-45.45),6),
 (q(188,78),(0,103.65,-400.2),3),(q(418,642),(0,55.75,-380.7),4),(q(1240,725),(0,47.2,-309.8),3),(q(640,172),(0,96.35,-361.9),3),
 (q(1200,770),(-2.6,43.4,-314.2),4),(q(1333,913),(-3.0,31.5,-302.6),4)]
U=np.array([o[0] for o in O]); P=np.array([o[1] for o in O],float); S=np.array([o[2] for o in O],float)
def pr(v,P):
    f=np.exp(v[0])*1000; X=(np.asarray(P,float)-v[4:7])@Rot.from_rotvec(v[1:4]).as_matrix().T; return np.stack([850*K+f*X[...,0]/X[...,2],(567-204)*K+f*X[...,1]/X[...,2]],-1),X[...,2]
def base(pos,c):
    f=np.array(c,float)-pos; f/=np.linalg.norm(f); r=np.cross(f,[0,1.,0]); r/=np.linalg.norm(r); return np.vstack([r,np.cross(f,r),f])
def fit():
    best=None
    for D in (600,900,1400):
        pos=np.array([-D,8,-185.]); f=10.34*D; v0=np.r_[np.log(f/1000),Rot.from_matrix(base(pos,(0,20,-185))).as_rotvec(),pos]
        r=least_squares(lambda v:((pr(v,P)[0]-U)/S[:,None]).ravel(),v0,loss="soft_l1",x_scale=np.r_[.05,.02,.02,.02,D*.02,5,5],max_nfev=2000)
        if best is None or r.cost<best.cost: best=r
    return best.x
V=fit()
def sol(uv,n,d):
    """point H ou le rayon du pixel coupe n.P=d"""
    R=Rot.from_rotvec(V[1:4]).as_matrix(); f=np.exp(V[0])*1000; dr=np.array([(uv[0]-850*K)/f,(uv[1]-363*K)/f,1.])@R; n=np.array(n,float); return V[4:7]+dr*((d-V[4:7]@n)/(dr@n))
if __name__=="__main__":
    e=pr(V,P)[0]-U; print("f %.0f pos %s"%(np.exp(V[0])*1000,np.round(V[4:7],1))); print(np.round(np.c_[P,e],1).tolist()); print("eqm",np.sqrt((e**2).mean()))
    z=lambda X,Y:(60+X/2.8788,740+Y/2.8788)
    for n,uv,x in (("cone haut",z(225,487),-.5),("cone bas",z(240,615),-.5),("ventre",z(610,715),0),("ventre",z(880,788),0),("ventre",z(1200,880),0),("ventre 1365",z(1365,915),0),
        ("saumon BA boudin",z(1168,170),-95),("bout corne arriere",z(108,262),-98),("corne haut",z(975,55),-97),("saumon fixe",z(1060,130),-96.5),("racine BA",z(1728,520),-8.5),("bord fuite interieur",z(355,668),-6),("corne gauche haut",z(355,135),97),
        ("joint cone h",z(1360,650),-7),("joint cone b",z(1385,905),-2)):
        print("%-22s"%n,np.round(sol(uv,(1,0,0),x),2))
