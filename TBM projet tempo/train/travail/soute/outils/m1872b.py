import sys, numpy as np; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/soute/outils"); sys.dont_write_bytecode=True
from pnp import *
np.set_printoptions(precision=2,suppress=True)
# inconnues : camera (6), focale, a du bord arriere, u du bout de la bande de charniere gauche
def bord(s,a,ar): return (s*K.paroi_puits(a),YV(a),a)
def fit(P2,F3,L2,f0,deps,sig=4.):
    P2=np.array(P2,float)
    def res(w):
        k=Cam(w); X=np.array([g(w) for g in F3]); r=[((k.px(X)-P2)/sig).ravel()]
        for m,g in L2: p,q=g(w); a,b=k.px([p,q]); d=(b-a)/(np.linalg.norm(b-a)+1e-9); e=np.array(m)-a; r.append([(e[0]*d[1]-e[1]*d[0])/sig])
        r.append([(w[6]-f0[0])/f0[1],(w[7]+91.8)/1.5,(w[8]-1.8)/.4]); return np.concatenate([np.ravel(x) for x in r])
    best=None
    for c0 in deps:
        for cib in ((0,-20,-85),(3,-22,-88)):
            z=np.array(cib,float)-np.array(c0,float); z/=np.linalg.norm(z)
            for up in ((0,1,0),(0,0,1),(0,0,-1)):
                for sg in (1,-1):
                    x=np.cross(z,up)*sg; n=np.linalg.norm(x)
                    if n<1e-3: continue
                    x/=n; y=np.cross(z,x); R=np.array([x,y,z]); th=math.acos(np.clip((np.trace(R)-1)/2,-1,1))
                    if math.pi-th<1e-3 or th<1e-6: continue
                    v=th/(2*math.sin(th))*np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])
                    try: s=least_squares(res,np.r_[c0,v,f0[0],-91.8,1.8],x_scale=[3,3,3,.2,.2,.2,60,.5,.2],loss="soft_l1",max_nfev=400)
                    except Exception: continue
                    if best is None or s.cost<best.cost: best=s
    return best,Cam(best.x)
if __name__=="__main__":
    G=lambda w:bord(1,w[7],0); D=lambda w:bord(-1,w[7],0); Lg=lambda w:(bord(1,-87.5,0),bord(1,-91.,0)); Lr=lambda w:(G(w),D(w))
    P2=[(408,287),(385,438),(905,570),(1235,516),(585,603),(772,592)]
    F3=[lambda w:porte(1,0,-87.3),lambda w:porte(1,w[8],-87.3),lambda w:porte(-1,0,-87.3),D,lambda w:porte(-1,0,-81.4),lambda w:porte(-1,0,-85.2)]
    L2=[((600,246),Lg),((800,200),Lg),((1050,298),Lr),((1100,360),Lr),((1180,455),Lr)]
    for f0 in ((830,60),(1250,600)):
        s,k=fit(P2,F3,L2,f0,[(x,y,a) for x in (10,18) for y in (-30,-38) for a in (-82,-92,-100)])
        w=s.x; print("f0",f0,"cout",round(s.cost,2),"camera",w[:7].round(2),"a arriere %.2f  u bande %.2f"%(w[7],w[8])); print(np.c_[P2,k.px([g(w) for g in F3]).round(0)].tolist())
        for n,(u,v) in dict(joint_lace_h=(862,205),joint_lace_m=(872,330),joint_lace_b=(880,520),couture_h=(488,270),couture_b=(495,560),fente_h=(455,315),fente_b=(455,430),boulon=(892,402),mastic_av=(830,560),mastic_ar=(1130,470),tube_h=(700,400),tube_b=(700,478)).items(): print("  %-14s"%n,"paroi x=-7.4 :",k.pl(u,v,0,-7.4),"  x=-3.8:",k.pl(u,v,0,-3.8))
    np.save(SP+"/train/travail/soute/outils/cam1872.npy",s.x)
