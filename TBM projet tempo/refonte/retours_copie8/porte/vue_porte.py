# vue_porte.py <projet/> <sortie> <groupes,> nom=ox,oy,oz:tx,ty,tz:champ ... : la garniture seule, comme sur la photo du vrai 960
import sys, numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=sys.argv[1]; S0=sys.argv[2]; GR=sys.argv[3].split(","); V=sys.argv[4:]; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
import rendu; rendu.PROJET=PR
from rendu import Scene, rend, regarde
S=Scene(GR,{},livree=None,niveau=0,dossier=PR+"model",q=2048); print("pieces",len(S.pieces),"triangles",len(S.P),flush=True)
for v in V:
    n,r=v.split("="); o,t,c=r.split(":"); K=regarde(tuple(map(float,o.split(","))),tuple(map(float,t.split(","))),float(c)); rend(S,K,1100,1000,S0+"/%s.jpg"%n,soleil=(-.6,.7,-.3),mode="jeu",ombres=False); print(n,flush=True)
