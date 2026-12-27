import sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=T+"cockpit_d/integration/final/projet/"; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
import rendu; rendu.PROJET=PR
from rendu import Scene, regarde
S=Scene(["CABINE","COCKPIT","PORTES","FUSELAGE"],{},livree=None,niveau=0,dossier=PR+"model")
for nom,o,t,c in [("p02",(.30,.60,-3.55),(.02,-.05,-3.0),.6),("p13",(.30,.566,-3.62),(.0,.80,-2.95),.65),("p05",(.22,.56,-3.62),(-.55,-.02,-3.1),.62),("c09",(.0,.62,-5.55),(.0,.15,-6.7),.6)]:
    K=regarde(o,t,c); W,H=900,510
    I,_,_,Z=S.lance(S.C==0,K,W,H,True)
    yy,xx=np.mgrid[0:H,0:W]; a,r,tg=K[3:6],K[6:9],K[9]; h=np.cross(r,a); V=a+r*(((xx+.5)/W*2-1)*tg*W/H)[...,None]+h*((1-(yy+.5)/H*2)*tg)[...,None]
    ok=I>=0; der=np.zeros(I.shape,bool); der[ok]=(S.G[I[ok]]*V[ok]).sum(1)>0
    single=np.array([not p["deux"] for p in S.pieces]); der&=single[S.M[np.maximum(I,0)]]
    u,n=np.unique(S.M[I[der]],return_counts=True)
    print("==",nom)
    for k,c_ in sorted(zip(u,n),key=lambda x:-x[1])[:5]:
        p=S.pieces[k]; t_=np.unique(I[der&(S.M[np.maximum(I,0)]==k)]); P=S.P[t_].reshape(-1,3); print(c_,"px",p["module"],p["noeud"],p["mat"],"y %.3f %.3f x %.2f %.2f z %.2f %.2f"%(P[:,1].min(),P[:,1].max(),P[:,0].min(),P[:,0].max(),P[:,2].min(),P[:,2].max()))
