# Photo de gauche F-HAHF : Canon 5D IV, 41 mm -> 7653 px, image recadree : point principal libre.
import cotes_photos as Q, numpy as np, math, json, sys
from scipy.optimize import least_squares
np.set_printoptions(precision=2,suppress=True)
F=41/36*6720
def cam_de(v,cle):
    d=Q.PH[cle]; p=np.r_[v[0],v[1:7],v[7:11],v[11]]; c=Q.Cam(p,d["centre"],d["sg"]); c.o=np.array(d["centre"])+np.array(v[12:14])*1000; return c,p
def res(v,cle,f0,sf,brut=False,sans=()):
    d=Q.PH[cle]; cam,p=cam_de(v,cle); q=Q.points3d(d["sg"],p); r=[]
    for n,m in d["obs"].items():
        if n in sans and not brut: continue
        e=cam(q[n])-np.array(m); r+=list(e if brut else e/Q.SIG.get(n,1))
    if brut: return np.array(r).reshape(-1,2)
    return np.array(r+[(p[0]*1000-f0)/sf,(p[7]+46.3)/.5,(p[8]+53.65)/1.5,(p[9]+47.4)/1.5,(p[10]+53.65)/3,p[11]/.3,v[12]/.4,v[13]/.3])
def cale(cle,f0,sf,sans=()):
    d=Q.PH[cle]; best=None
    for D in (400,600,800):
        for a0 in (-100,-40,30):
            for th in (-.3,0,.3):
                v0=[f0/1000,d["sg"]*D,10,a0,0,th,0,-46.3,-53.65,-47.4,-53.65,0,0,0]
                r=least_squares(res,v0,args=(cle,f0,sf,False,sans),x_scale=[1,300,20,60,.1,.1,.1,1,1,1,1,1,.3,.3],loss="soft_l1",f_scale=2.0,max_nfev=400)
                if best is None or r.cost<best.cost: best=r
    return best.x,best.cost
def montre(cle,v,c):
    d=Q.PH[cle]; print("==",cle,"cout %.1f f %.0f cam %s rot %s k1 %.3f pp %s | a axe %.2f, y sol av %.2f, axe %.2f, sol pr %.2f"%(c,v[0]*1000,np.round(v[1:4],1),np.round(np.degrees(v[4:7]),2),v[11]/10,np.round(v[12:14]*1000),*v[7:11]))
    print("   ",{n:(round(float(e[0]),1),round(float(e[1]),1)) for n,e in zip(d["obs"],res(v,cle,0,1,True))})
if __name__=="__main__":
    v,c=cale("G",F,20); montre("G",v,c); json.dump(list(map(float,v)),open("cam_G.json","w"))
    for f0 in (3500,4000,4500,5000,6000):
        w,c=cale("D",f0,20); montre("D",w,c)
