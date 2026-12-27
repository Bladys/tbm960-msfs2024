# trajets des grosses durites lus sur l'image 6:50 : pixels (1280x720) -> points a x donne, trois calages ; et durites actuelles projetees
from pz import *
import importlib.util, re
src=open(SRC+"/pieces_train_verin.py",encoding="utf-8").read()
ns={}; 
for nom in ("DURITE_A","DURITE_B"):
    m=re.search(nom+r" = (\[.*?\)\])",src,re.S); ns[nom]=eval(m.group(1))
B=[(745,0),(741,60),(738,120),(722,180),(707,222),(675,270),(642,318),(643,345),(650,373),(650,400),(647,427)]
A=[(800,0),(792,50),(783,95),(765,130),(748,165),(738,200),(730,235),(723,262)]
for n,(pj,ra,C) in CAMS.items():
    print("==",n)
    print("  B modele px",np.round(pj(ns["DURITE_B"])).astype(int).tolist())
    print("  A modele px",np.round(pj(ns["DURITE_A"])).astype(int).tolist())
    for nom,L in (("B",B),("A",A)):
        for x in (-6.9,-6.0): print("  photo",nom,"x",x,[tuple(np.round(auplan(n,u,v,0,x)[1:],1)) for u,v in L])
