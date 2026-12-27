# redresse l'intrados de l'aileron gauche (photo d'usine Alamy 2CCA7TG, TBM 900) : 2 coins + 3 droites connues
import numpy as np
from scipy.optimize import least_squares
def ligne(p,q):
    p=np.array(p,float);q=np.array(q,float);d=(q-p)/np.linalg.norm(q-p); return p,np.array([-d[1],d[0]])
gap=lambda x:-162.8+1.3*(x-5.10)     # fente avant dessous (RIAT 2019)
te =lambda x:-182.0+3.5*(x-5.10)     # bord de fuite (plan d'usine)
def tab(x,ci=85.,co=75.): return te(x)+(ci+(co-ci)*(x-5.10))/25.4
Pc=[((5.10,gap(5.10)),(264,224.5)),((5.10,te(5.10)),(526.5,148.5))]
L=[(gap,ligne((258,221.5),(0,88))),(te,ligne((522,145),(357.5,0))),(tab,ligne((437,137.5),(266,0)))]
def H(p,x,a):
    w=p[6]*(x-5.1)+p[7]*(a+170)+1
    return np.array([(p[0]*(x-5.1)+p[1]*(a+170)+p[2])/w,(p[3]*(x-5.1)+p[4]*(a+170)+p[5])/w])
def res(p,ci,co):
    r=[]
    for (x,a),uv in Pc: r+=list(3*(H(p,x,a)-uv))
    for f,(pt,n) in L:
        for x in (5.1,5.3,5.5,5.7):
            a=f(x,ci,co) if f is tab else f(x)
            r.append((H(p,x,a)-pt)@n)
    return np.array(r)
pts={"trou visserie 1 (cote ext.)":(390.5,133.5),"trou visserie 2 (avant)":(375,162.2),"trou visserie 3 (int. arriere)":(432.5,165),"trou 4 (sur le guignol/plancher)":(450,147.5),"trou 5":(451.5,162.3),
"ouverture coin avant":(378.5,149.8),"ouverture coin ext. arriere":(417,136.8),"ouverture arriere ext.":(431,146),"ouverture arriere int.":(428,160),"ouverture coin int.":(401,162.5),"ouverture coin avant int.":(392,160),
"axe dore ext.":(434,147),"axe dore int.":(444,156),"guignol : depart ext. (couture)":(440.5,136),"guignol : fin ext.":(482,121),"guignol : bout arriere":(492,130),"guignol : depart int.":(449,162),
"plaque : coin ext. arriere":(259,143.5),"plaque : coin int. arriere":(331,191),"plaque : coin ext. avant":(166,168),
"vis plaque a":(174,170),"vis plaque b":(205,155),"vis plaque c":(246,147),"vis plaque d":(294,171),"vis plaque e":(324,190),"vis plaque f":(296,206),"vis plaque g":(248,211),
"rond noir 1 au bord int.":(325,211),"rond noir 2 au bord int.":(346,206),"trou clair au bout int. pres bord de fuite a":(462,157),"trou clair b":(480,164)}
for ci,co in ((85.,75.),(88.,80.),(82.,70.)):
    best=None
    for g in (0,1):
        p0=np.array([-900,-13,390,-700,4,185,0,0],float) if g==0 else np.array([-600,-13.7,350,-450,4,190,0.5,0],float)
        s=least_squares(res,p0,args=(ci,co),x_scale=np.maximum(abs(p0),1e-2),max_nfev=4000)
        if best is None or s.cost<best.cost: best=s
    p=best.x; r=res(p,ci,co); print("== corde de compensateur %g/%g mm : residu max %.2f px"%(ci,co,abs(r).max()))
    h=np.array([[p[0],p[1],p[2]],[p[3],p[4],p[5]],[p[6],p[7],1]]); hi=np.linalg.inv(h)
    for n,(u,v) in pts.items():
        q=hi@np.array([u,v,1.]); x=q[0]/q[2]+5.1; a=q[1]/q[2]-170
        print("  %-46s |x| %.3f m (%.1f in)  a %.1f  %4.0f mm devant le bord de fuite"%(n,x,x/0.0254,a,(a-te(x))*25.4))
    if ci!=85.: pass
