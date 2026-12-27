# camera et proportions du verin sur l'image du fabricant (2560 x 1280). Unite : D = 1. Repere local : Z axe (0 = oeil arriere), X dessus, Y vers l'observateur
import sys, math, json
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
A=np.linspace(0,2*np.pi,241)[:-1]; ca,sa=np.cos(A),np.sin(A)
def rond(z,r,o=(0,0,0)): return np.stack([r*ca,r*sa,np.full_like(ca,z)],1)+np.array(o)                       # cercle autour de l'axe
def oeil(z,r,y,th=0,o=(0,0,0)):                                                                              # cercle d'axe Y tourne de th autour de Z, decale de y suivant son axe
    q=np.stack([r*ca,np.full_like(ca,y),r*sa],1); c,s=math.cos(th),math.sin(th); return np.stack([q[:,0]*c-q[:,1]*s,q[:,0]*s+q[:,1]*c,q[:,2]+z],1)+np.array(o)
P0=dict(tl=.55,rb=.35,ri=.20,yi=.30,zt=.42,zg=1.87,ze=2.35,re=.53,zc=4.5,rc=.515,zs=4.63,rs=.5,zn=6.2,zl=6.5,rl=.32,rj=.26,L1=7.35,th=-.4,rfb=.33,rr=.44,tf=.29,L2=10.45,ox=.0,oy=-1.3,oz=1.0,rtg=.5,rtube=.375)
NP=list(P0)
OBS=[  # (cercle, extremum, valeur, sigma)
("rb","g",440.5,1),("rb","h",265,1),("rb","b",371,1),("ri","g",453.5,1.5),("ri","d",497,1.5),("ri","h",286,1.5),("ri","b",344,1.5),("tg","g",419.5,1),("tg","h",236,1.5),
("ft","g",497.5,1.5),("gr","g",640,1.5),("gr","h",319.5,1.5),("fe","b",504,1.5),("fe","d",818,3),
("co","g",965,1),("co","h",445,1),("co","b",617,2),("st","g",983,1.5),("st","h",452,1.5),
("nz","g",1194,1.5),("nz","h",533.5,1),("nz","b",702,1),("nz","d",1318,1.5),("lp","g",1253,1.5),("lp","h",577,1.5),("lp","b",687,1.5),("jt","g",1260,2),("jt","h",584,2),
("fb","g",1368,1),("fb","d",1459.5,1),("fb","h",636,1),("fb","b",757,1),("rn","d",1470,1.5),("rn","b",772,1),("rf","d",1509.5,1),("rf","h",605,1),
("fb2","g",2070,1),("fb2","d",2171,1),("fb2","h",713.5,1),("fb2","b",837,1),("rn2","d",2185,1.5),("rn2","b",852,1),("rf2","d",2220,1),("rf2","h",681,1),
("nz2","g",1426,1.5),("nz2","h",443,1),("nz2","b",606,1),("nz2","d",1541,1.5),("co2","g",1197,1),("co2","h",359,1),("st2","g",1213,1.5)]
def cercles(p):
    o=(p["ox"],p["oy"],p["oz"]); q=lambda k:p[k]
    return dict(rb=oeil(0,q("rb"),q("tl")/2),ri=oeil(0,q("ri"),q("yi")),tg=oeil(0,q("rtg"),q("tl")/2),ft=rond(q("zt"),.5),gr=rond(q("zg"),.5),fe=rond(q("ze"),q("re")),co=rond(q("zc"),q("rc")),st=rond(q("zs"),q("rs")),nz=rond(q("zn"),.5),lp=rond(q("zl"),q("rl")),jt=rond(q("zl"),q("rj")),
     fb=oeil(q("L1"),q("rfb"),q("tf")/2,q("th")),rn=oeil(q("L1"),q("rr"),q("tf")/2,q("th")),rf=oeil(q("L1"),q("rr"),-q("tf")/2,q("th")),
     fb2=oeil(q("L2"),q("rfb"),q("tf")/2,q("th"),o),rn2=oeil(q("L2"),q("rr"),q("tf")/2,q("th"),o),rf2=oeil(q("L2"),q("rr"),-q("tf")/2,q("th"),o),nz2=rond(q("zn"),.5,o),co2=rond(q("zc"),q("rc"),o),st2=rond(q("zs"),q("rs"),o))
def proj(c,X): R=Rot.from_rotvec(c[1:4]).as_matrix(); q=X@R.T+c[4:7]; z=np.maximum(q[:,2],.5); return np.stack([1000*c[0]*q[:,0]/z+1280,1000*c[0]*q[:,1]/z+640],1)
EX=dict(g=lambda u:u[:,0].min(),d=lambda u:u[:,0].max(),h=lambda u:u[:,1].min(),b=lambda u:u[:,1].max())
def res(x,brut=False):
    p=dict(zip(NP,x[7:])); C=cercles(p); U={k:proj(x[:7],v) for k,v in C.items()}; r=[(EX[e](U[k])-v)/(1 if brut else s) for k,e,v,s in OBS]
    if brut: return r
    s0=dict(tl=.15,yi=.1,th=2,ox=3,oy=3,oz=3,L1=1,L2=1,re=.02,rc=.02,rs=.01,rtg=.02); return np.array(r+[(p[k]-P0[k])/s0.get(k,.15)*.5 for k in NP])
if __name__=="__main__":
    # pose de depart : direction des axes dans l'image d'apres l'oeil : Z -> (99.3,39.9)*1.28, X -> (8,-120)*1.28
    best=None
    for f in (2.5,4.0,7.0):
        for ys in (1,-1):
            zi=np.array([127,51.]); xi=np.array([10,-153.]); k=160.0                          # px par D
            zv=np.r_[zi/k,0]; zv[2]=-math.sqrt(max(1-zv[:2]@zv[:2],.01))*ys; xv=np.r_[xi/k,0]; xv[2]=-(xv[:2]@zv[:2])/zv[2]; xv/=np.linalg.norm(xv); zv/=np.linalg.norm(zv); xv-=(xv@zv)*zv; xv/=np.linalg.norm(xv); yv=np.cross(zv,xv); R=np.stack([xv,yv,zv],1)
            d=1000*f/k; t=np.array([(480-1280)/(1000*f)*d,(317-640)/(1000*f)*d,d]); x=np.r_[f,Rot.from_matrix(R).as_rotvec(),t,[P0[k] for k in NP]]
            s=least_squares(res,x,loss="soft_l1",f_scale=2,x_scale="jac",max_nfev=3000); e=np.array(res(s.x,True)); print("f0",f,ys,"cout %.1f eqm %.2f px f=%.2f"%(s.cost,math.sqrt((e**2).mean()),s.x[0]), "Y vers obs:", (Rot.from_rotvec(s.x[1:4]).as_matrix()@np.array([0,1,0]))[2]<0)
            if best is None or s.cost<best.cost: best=s
    x=best.x; p=dict(zip(NP,x[7:])); e=res(x,True)
    for (k,c,v,s),q in zip(OBS,e):
        if abs(q)>2.5: print("   ecart %-4s %s %.1f"%(k,c,q))
    print({k:round(float(v),3) for k,v in p.items()}); json.dump(dict(cam=list(map(float,x[:7])),p={k:float(v) for k,v in p.items()}),open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/verin/cale_hl.json","w"),indent=1)
