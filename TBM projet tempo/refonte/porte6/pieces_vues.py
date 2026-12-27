# pieces visibles (surface apparente) dans une vue, image coloree par piece et numeros
import sys, numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=sys.argv[1]; S0=sys.argv[2]; V=sys.argv[3:]; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
from rendu import Scene, regarde
from PIL import Image, ImageDraw
S=Scene(["FUSELAGE","PORTES","CABINE","COCKPIT","EMPENNAGE"],{},livree=None,niveau=0,dossier=PR+"model"); op=S.C==0; W,H=1100,700; pal=np.random.default_rng(5).uniform(50,235,(len(S.pieces),3))
for v in V:
    n,r=v.split("="); o,t,c=r.split(":"); K=regarde(tuple(map(float,o.split(","))),tuple(map(float,t.split(","))),float(c)); I,_,_,z=S.lance(op,K,W,H); m=np.where(I>=0,S.M[np.maximum(I,0)],-1); A=np.zeros((H,W,3)); A[:]=(255,255,255); g=m>=0; q=S.G[I[g]]; A[g]=pal[m[g]]*(.5+.5*np.abs(q@np.array([.5,.7,.5])))[:,None]
    im=Image.fromarray(A.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im); print("==",n)
    u,ct=np.unique(m[g],return_counts=True)
    for k in u[np.argsort(-ct)][:26]:
        y,x=np.nonzero(m==k); i=len(y)//2; d.text((x[i],y[i]),str(k),fill=(0,0,0)); p=S.pieces[k]; print(k,p["module"],p["noeud"],p["mat"],len(y))
    im.save(S0+"/pv_%s.jpg"%n)
