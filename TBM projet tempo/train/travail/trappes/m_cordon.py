from m_cam2 import *
def plan_v(p,c,v):
    O,D=rayonc(p); M=np.linalg.inv(K.m_porte(c,DEG[c])); o,d=K._pt(M,O),M[:3,:3]@D
    f=lambda t:(o+t*d)[1]-K.y_ventre((o+t*d)[2])-v
    ts=np.linspace(1,400,8000); F=np.array([f(q) if -200<(o+q*d)[2]<-30 else np.nan for q in ts]); k=np.where(np.sign(F[:-1])*np.sign(F[1:])<0)[0]
    if not len(k): return (np.nan,np.nan)
    a_,b_=ts[k[0]],ts[k[0]+1]
    for _ in range(40):
        m=(a_+b_)/2; a_,b_=(m,b_) if (f(m)>0)==(f(a_)>0) else (a_,m)
    P=o+a_*d; return K.x_charniere(P[2])-c*P[0],-45.05-P[2]
if __name__=="__main__":
    for n,c,v,L in (("droite, bord cote lame",-1,.17,[(83,322),(90,333),(95,341),(100,350),(105,359),(110,367),(116,377),(121,386)]),("droite, trait sombre",-1,.15,[(84,336),(90,347),(95,355),(100,363),(106,373),(112,383)]),
        ("gauche, bord cote lame",1,.17,[(923,304),(921,312),(920.5,320),(919,330),(917,340),(915.5,346)]),("gauche, trait sombre",1,.15,[(927.5,318),(926,326),(924,332),(922,338),(919,345)]),
        ("droite, bord de lame cote latte",-1,.17,[(113,325),(115,340),(117,355)]),("gauche, bord de lame cote latte",1,.17,[(908.5,300),(908,320),(908,335)])):
        print("CORDON",n); print("     "," ".join("(u %.2f; b %.2f)"%plan_v(p,c,v) for p in L))
