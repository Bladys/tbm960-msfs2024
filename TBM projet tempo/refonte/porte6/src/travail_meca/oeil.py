"""points de vue en face d'une prise de la tranche ou du cadre, porte ouverte : imprime 'ox,oy,oa vx,vy,va'"""
import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path[:0]=[T+"refonte/porte6/src",T+"refonte/avion/src/fuselage"]; sys.dont_write_bytecode=True
import numpy as np, pieces6_mecanisme as Z, mouvement_fus as KM; Z.applique_mouvement(); P=KM.etat(pilote=1.)["PORTE_PILOTE"]; ap=lambda p:(P@[*p,1])[:3]
f=lambda p:",".join("%.1f"%v for v in p)
for k,(l,u) in Z.S_PENE.items():
    M=Z.TR_.M(l,u); d=M[:3,2]*13+M[:3,1]*(-3)+M[:3,0]*3; print(k,"porte",f(ap(M[:3,3]+d)),f(ap(M[:3,3])))
    q=Z.PR()[k]; N=q["N"].M(*q["q"]); d=N[:3,2]*11+N[:3,1]*2+N[:3,0]*3; print(k,"cadre",f(N[:3,3]+d),f(N[:3,3]))
