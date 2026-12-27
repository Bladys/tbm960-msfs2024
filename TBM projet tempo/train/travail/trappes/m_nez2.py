import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/trappes")
from mes import *
V="3l95vt"; POSE={1:(87.3,-.18,-.02),-1:(76.2,.08,-.26)}
def plan_v(p,c,v):
    deg,dx,dy=POSE[c]; O,D=rayon(V,p); O=O-np.array([c*dx,dy,0]); M=np.linalg.inv(K.m_porte(c,deg)); o,d=K._pt(M,O),M[:3,:3]@D
    f=lambda t:(o+t*d)[1]-K.y_ventre((o+t*d)[2])-v
    ts=np.linspace(1,400,8000); F=np.array([f(x) if -200<(o+x*d)[2]<-30 else np.nan for x in ts]); k=np.where(np.sign(F[:-1])*np.sign(F[1:])<0)[0]
    if not len(k): return (np.nan,np.nan)
    a_,b_=ts[k[0]],ts[k[0]+1]
    for _ in range(40):
        m=(a_+b_)/2; a_,b_=(m,b_) if (f(m)>0)==(f(a_)>0) else (a_,m)
    P=o+a_*d; return K.x_charniere(P[2])-c*P[0],-45.05-P[2]
def pj(c,u,v,b):
    deg,dx,dy=POSE[c]; return proj(V,ouvre(c,u,v,-45.05-b,deg)+np.array([c*dx,dy,0]))[0]
if __name__=="__main__":
    for c,nm,L in ((1,"gauche : gorge du pied de rampe du bord libre",[(921,613),(920.5,622),(919.5,632),(916,642),(912.5,652),(910,662),(908.5,672),(906,682),(905,690)]),
        (1,"gauche : pied avant",[(923,400),(924,450),(925,500),(925,550),(924,590)]),
        (-1,"droite : pied du bord libre",[(148,636),(153,643),(160,652),(167,660),(172,668),(177,676),(183,685)]),
        (-1,"droite : pied avant",[(104,415),(108,430),(112,450),(119,480),(125,505),(131,530),(138,560),(143,590)])):
        print(nm); [print("   ",p,"u %.2f b %.2f (v .14)   u %.2f b %.2f (v .25)"%(*plan_v(p,c,.14),*plan_v(p,c,.25))) for p in L]
    print("lisere noir interieur a b 0, v .14 :",[pj(1,u,.14,0).round(1).tolist() for u in (1.5,3,4.5)],[pj(-1,u,.14,0).round(1).tolist() for u in (1.5,3,4.5)])
    print("pied avant b .93/1.06 v .14 :",[pj(1,u,.14,1.0).round(1).tolist() for u in (1.5,3,4.5)],[pj(-1,u,.14,1.0).round(1).tolist() for u in (1.5,3,4.5)])
