# calage de la photo ae (N14NX, cabine vue de la porte vers l'avant) : x,y,a,lacet,tangage,roulis,f,k1
import json, math, os, numpy as np
try: from scipy.optimize import least_squares
except ImportError: pass
ICI=os.path.dirname(os.path.abspath(__file__))
P={k:np.array(v) for k,v in json.load(open(os.path.join(ICI,"ptsae.json"))).items()}; P["hp"]=(P["nicheG"]+P["nicheD"])/2+[0,.15,0]
Q=dict(boucheG=(315.0,16.7),boucheD=(531.0,65.0),plafonnierG=(220.0,123.3),plafonnierD=(384.3,148.7),nicheG=(171.7,164.3),nicheD=(336.7,184.0),projecteurG=(154.3,199.3),projecteurD=(276.0,212.7),micro=(241.7,183.3),hp=(258.3,169.3),coffHG=(115.0,218.3),coffBG=(111.7,234.3),coffHD=(293.3,236.0),coffBD=(291.7,252.3),iss_avh=(479.3,153.3))
R={"R1_arg":(521.7,320.0),"R1_hautg":(493.3,242.7),"R1_basg":(506.7,364.0),"R1_avg":(456.,290.)}
C=(320.,426.5)
def rot(yaw,pit,rol):
    # regarde vers +a (avant) ; droite image = -x ; haut = y
    z=np.array([0,0,1.]); r=np.array([-1.,0,0]); u=np.array([0,1.,0])
    def Rk(v,k,t): return v*math.cos(t)+np.cross(k,v)*math.sin(t)+k*(k@v)*(1-math.cos(t))
    z,r=Rk(z,u,-yaw),Rk(r,u,-yaw); k=r.copy(); z,u=Rk(z,k,pit),Rk(u,k,pit); k=z.copy(); r,u=Rk(r,k,rol),Rk(u,k,rol); return z,r,u
def proj(p,X):
    z,r,u=rot(*p[3:6]); q=np.atleast_2d(X)-p[:3]; w=q@z; a,b=p[6]*(q@r)/w,-p[6]*(q@u)/w; k=1+p[7]*(a*a+b*b)/426.5**2; return np.stack([C[0]+a*k,C[1]+b*k],1)
def cale(N,p0,loss="soft_l1",pk=20.,pf=None):
    X=np.array([P[n] for n in N]); T=np.array([Q.get(n,R.get(n)) for n in N],float)
    f=lambda p:np.r_[(proj(p,X)-T).ravel(),p[7]*pk]
    s=least_squares(f,p0,loss=loss,f_scale=3.,x_scale=[5,5,5,.1,.1,.1,100,.1]); return s
if __name__=="__main__":
    np.set_printoptions(precision=1,suppress=True,linewidth=200); N=list(Q); best=None
    for x0 in (5.,15.):
        for f0 in (450.,650.):
            s=cale(N,[x0,14,-222,.3,.15,0,f0,0.])
            if best is None or s.cost<best.cost: best=s
    p=best.x; print("x %.1f y %.1f a %.1f lacet %.1f tang %.1f roul %.1f f %.0f k1 %.3f"%(*p[:3],*np.degrees(p[3:6]),*p[6:]),"cout %.0f"%best.cost)
    for n in N: print(n,Q[n],(proj(p,P[n])[0]-Q[n]).round(1))
    for n in R: print("controle",n,R[n],(proj(p,P[n])[0]-R[n]).round(1))
    json.dump(list(p),open("cam_ae.json","w"))
