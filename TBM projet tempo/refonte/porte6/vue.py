# vues interieures comme les photos en jeu : vue.py <projet/> <sortie> <mode> nom=ox,oy,oz:tx,ty,tz:champ ...
import sys, numpy as np
T="H:/TBM 980/TBM 960/TBM projet tempo/"; PR=sys.argv[1]; S0=sys.argv[2]; MO=sys.argv[3]; V=sys.argv[4:]; sys.path.insert(0,T+"refonte/exterieur/travail"); sys.argv=sys.argv[:1]
import rendu; rendu.PROJET=PR
from rendu import Scene, rend, regarde
S=Scene(["FUSELAGE","EMPENNAGE","PORTES","CABINE","CAPOT","COCKPIT","AILE_GAUCHE"],{},livree=None,niveau=0,dossier=PR+"model",q=2048)
print("pieces",len(S.pieces),"triangles",len(S.P),flush=True)
for v in V:
    n,r=v.split("="); o,t,c=r.split(":"); K=regarde(tuple(map(float,o.split(","))),tuple(map(float,t.split(","))),float(c)); rend(S,K,1200,680,S0+"/%s.jpg"%n,soleil=(.5,.8,-.2),mode=MO,ombres=False); print(n,flush=True)
