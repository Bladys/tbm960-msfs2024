# recherche des reglages du bout bas : contour vu de l'oeil du pilote et zone sombre
import sys,time; import numpy as np, pieces6_prise as PR; IN=25.4; EYE=np.array([.32,.566,-3.62])/.0254; g=int(sys.argv[1]); rng=np.random.default_rng(g); T1=float(sys.argv[2])
BASE=dict(Z_BORD=21.,FACE=np.radians(8),L1=12.)
for a,b in BASE.items(): setattr(PR,a,b)
xs=np.arange(-160,-50,4.); nz=np.arange(8,53,2.); vv=np.linspace(.05,3.98,160)
def pose(p):
    xa,ra,te,pi,q,x0,lx,s0,ls=p; PR.NAPPE=((-xa,-51.),None); PR.RAIDE=ra; PR.TENSION=te; PR.PIED=(pi,1.); PR.CHARGE=((q,-x0,lx,s0,ls),None); PR.FONDU=(PR.XC-xa-8,0,0,PR.XB+PR.HAUT_[1]+2); PR._M.pop(("pl",0),None)
LO=np.array([110,.2,6,1.0,0,65,12,.6,.08]); HI=np.array([165,1.0,40,2.4,10,115,40,.9,.25])
def cout(p,det=False):
    if (p<LO).any() or (p>HI).any(): return 1e9
    pose(p); X=np.repeat(PR.XC+xs,len(vv)); V=np.tile(vv,len(xs)); S=PR.surface(X,V); N=PR.normale(X,V); r=PR._repere(PR._lit(X)); z=(-((S-r[0])*r[2]).sum(1)*IN).reshape(len(xs),-1); a=np.degrees(np.arcsin((N*PR._u(EYE-S)).sum(1))).reshape(len(xs),-1); A=np.stack([np.interp(nz,zz,aa) for zz,aa in zip(z,a)])
    b=xs<-70; vol=PR.volume(PR.surface,np.linspace(PR.FONDU[0],PR.XC-45,40),np.linspace(0,4,121))[0]; m1=(np.log1p(np.exp((6-A[b])/2))**2).mean(); d=np.gradient(A,4.,axis=0)[b]; d2=np.gradient(np.gradient(A,4.,axis=0),4.,axis=0)[b]; dz=np.gradient(np.gradient(A,2.,axis=1),2.,axis=1)[b]
    J=m1+4*(d**2).mean()+60*(d2**2).mean()+2*(dz**2).mean()+.35*vol
    return (J,m1,4*(d**2).mean(),60*(d2**2).mean(),2*(dz**2).mean(),vol) if det else J
p=np.array([[155,.4,10,1.5,3,85,25,.72,.16],[132,.4,14,1.,7,88,22,.78,.14],[155,.6,10,1.3,4,85,25,.72,.16]][g%3],float); s=(HI-LO)*.12; best=cout(p); print(g,best,flush=True); t0=time.time(); k=0
while time.time()-t0<T1:
    q=p+s*rng.normal(size=9)*(rng.random(9)<.5); c=cout(q); k+=1
    if c<best: best,p=c,q; s=np.minimum(s*1.15,(HI-LO)*.2)
    else: s=np.maximum(s*.97,(HI-LO)*.01)
print(g,k,[round(float(x),3) for x in p],[round(float(x),2) for x in cout(p,True)],flush=True)
