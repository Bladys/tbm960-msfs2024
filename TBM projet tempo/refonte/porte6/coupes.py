"""coupes.py <projet/> <image> axe=valeur:u0,u1,v0,v1 ... : coupes de l'avion ferme, une couleur par piece (metres, repere modele). axe x -> (z,y) ; y -> (z,x) ; z -> (x,y)"""
import sys,numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR,OUT,V=sys.argv[1],sys.argv[2],sys.argv[3:]; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
import rendu; rendu.PROJET=PR
from rendu import Scene
from PIL import Image,ImageDraw,ImageFont
S=Scene(["FUSELAGE","PORTES","CABINE","COCKPIT"],{},livree=None,niveau=0,dossier=PR+"model",q=256)
if V==["info"]: print({k:getattr(getattr(S,k),"shape",type(getattr(S,k)).__name__) for k in vars(S)}); print(S.pieces[:3]); sys.exit()
P=np.asarray(S.P,float).reshape(-1,3,3); K=np.repeat(np.arange(len(S.pieces)),[p["n"] for p in S.pieces]); noms=[p["module"][:4]+" "+p["noeud"][:18]+" "+p["mat"].replace("TBM960_","") for p in S.pieces]
F=ImageFont.truetype("arial.ttf",15); W=[]; rng=np.random.default_rng(5)
for v in V:
    ax,r=v.split("="); c,b=r.split(":"); c=float(c); u0,u1,v0,v1=map(float,b.split(",")); i=dict(x=0,y=1,z=2)[ax]; iu,iv=dict(x=(2,1),y=(2,0),z=(0,1))[ax]
    q=np.nonzero((P[...,i].min(1)<c)&(P[...,i].max(1)>c)&(P[...,iu].max(1)>u0)&(P[...,iu].min(1)<u1)&(P[...,iv].max(1)>v0)&(P[...,iv].min(1)<v1))[0]
    H=900; e=min(1100/(u1-u0),H/(v1-v0)); im=Image.new("RGB",(1500,H),"white"); d=ImageDraw.Draw(im); lab={}
    for t in q:
        X=[]
        for a,z in ((0,1),(1,2),(2,0)):
            p0,p1=P[t,a],P[t,z]
            if (p0[i]-c)*(p1[i]-c)<0: X.append(p0+(p1-p0)*(c-p0[i])/(p1[i]-p0[i]))
        if len(X)==2:
            n=noms[K[t]]; lab.setdefault(n,tuple(int(x) for x in rng.integers(0,200,3))); d.line([((x[iu]-u0)*e,H-(x[iv]-v0)*e) for x in X],fill=lab[n],width=2)
    for k,(n,co) in enumerate(lab.items()): d.text((1110,10+18*k),n[:46],fill=co,font=F)
    d.text((8,8),"%s ; 1 cm = %d px"%(v,e*.01),fill="black",font=F); W.append(im)
R=Image.new("RGB",(1500*min(2,len(W)),900*((len(W)+1)//2)),"white")
for k,im in enumerate(W): R.paste(im,((k%2)*1500,(k//2)*900))
R.save(OUT,quality=90)
