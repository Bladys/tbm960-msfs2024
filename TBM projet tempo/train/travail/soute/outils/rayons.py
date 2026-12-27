import sys, numpy as np
SP="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,SP+"/train/travail/soute/outils"); sys.dont_write_bytecode=True
import cale as C, cotes_train as K
Z=np.load(SP+"/train/travail/soute/outils/cale.npz"); q=Z["q"]; cam,X,I=C.dep(q); FR=list(Z["FR"]); k=FR.index(410.0); CA=cam[k]; R=C.rots(CA[None,3:])[0]@C.Bb
def undist(u,v):
    d=(np.array([u,v],float)-[960,540])/I[0]; x=d.copy()
    for _ in range(60): r2=x@x; x=d/(1+I[1]*r2+I[2]*r2*r2)
    return x
def rayon(u,v): d=R.T@np.r_[undist(u,v),1]; return CA[:3],d/np.linalg.norm(d)
def au_plan(u,v,axe,val): p,d=rayon(u,v); t=(val-p[axe])/d[axe]; return (p+t*d)
def px(P): return C.proj(CA[None],np.atleast_2d(np.asarray(P,float)),I,np.zeros(len(np.atleast_2d(P)),int))
if __name__=="__main__":
    np.set_printoptions(precision=2,suppress=True); print("camera",CA[:3],"I",I)
    print("axe de visee",R[2])
    for nom,(u,v) in dict(bourrelet_dessus_g=(577,177),bourrelet_dessus_m=(780,210),bourrelet_dessous_g=(577,257),bourrelet_dessous_m=(800,262),bourrelet_dessous_d=(985,250),bord_metal_g=(760,261),bord_metal_d=(970,276),gaine_g=(577,350),gaine_d=(767,350),gaine_h=(672,262),gaine_b=(672,437),montant_h=(975,290),montant_b=(945,355)).items():
        print("%-22s"%nom,"a=-75.2:",au_plan(u,v,2,-75.2),"  a=-73.8:",au_plan(u,v,2,-73.8),"  a=-78:",au_plan(u,v,2,-78.))
