# -*- coding: utf-8 -*-
"""Mon rendu 3l95vt avec la camera reajustee sur les aretes des portes et les ouvertures lues sur la photo (portes= gauche,droite en degres). Appelle voir_train.py sans le modifier."""
import sys, os, json, math
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; T=W+"travail/trappes/"; sys.path.insert(0,W+"src"); sys.path.insert(0,T)
import numpy as np, cotes_train as K
x=np.array(json.load(open(T+"cam3l.json"))); src=open(W+"src/voir_train.py",encoding="utf-8").read()

src=src.replace('os.path.join(TR, f)','(os.path.join(TR, f) if f!="cameras.json" else "%scameras_moi.json")'%T)
D={1:float(x[7]),-1:float(x[8])}; e0=K.etat
def etat(*a,**k):
    M=dict(e0(*a,**k))
    for c,n in ((1,"PORTE_G"),(-1,"PORTE_D")): M[n]=np.asarray(M[n])@np.asarray(K.m_porte(c,K.ouverture(c)))@np.linalg.inv(np.asarray(K.m_porte(c,K.ouverture(c))))@np.asarray(K.m_porte(c,D[c]))@np.linalg.inv(np.asarray(K.m_porte(c,K.ouverture(c))))
    return M
K.etat=etat; __file__=W+"src/voir_train.py"; exec(compile(src,__file__,"exec"),globals())
