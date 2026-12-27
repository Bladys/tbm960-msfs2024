# -*- coding: utf-8 -*-
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_latte6 import *
print("DROITE bord libre de l'aile plate (v .20 / .25 / .285) :")
for v in (.20,.25,.285): print("   v %.3f :"%v,[tuple(np.round(ab(-1,np.array(p),v=v),2)) for p in D([(262,300),(285,430),(300,500),(335,595)])])
print("GAUCHE bord libre de l'aile plate :")
for v in (.20,.25,.285): print("   v %.3f :"%v,[tuple(np.round(ab(1,np.array(p),v=v),2)) for p in G([(405,120),(412,190),(425,290)])])
print("DROITE vis latte, a selon v :")
for v in (.28,.30,.32,.35): print("   v %.2f"%v,[tuple(np.round(ab(-1,np.array(p),v=v),2)) for p in D([(310,425),(402,602)])])
print("DROITE haut et bas de la vis 2 (px) : diametre apparent", 47/3*R["09_70ynwe"]["s"], "px ; echelle", np.linalg.norm(q(-1,.6,.3,-48.5)-q(-1,.6,.3,-49.5)),"px/in le long,", np.linalg.norm(q(-1,.6,.3,-48.5)-q(-1,1.6,.3,-48.5)),"px/in en u")
print("vis doree 2 (175,232) h 75 px x l 50 :", 75/3*R["09_70ynwe"]["s"]/np.linalg.norm(q(-1,.6,.3,-46.5)-q(-1,1.6,.3,-46.5)),"in en u")
print("vis latte 1 : hauteur 62 px ->", 62/3*R["09_70ynwe"]["s"]/np.linalg.norm(q(-1,.6,.3,-47.7)-q(-1,1.6,.3,-47.7)),"in en u ; vis 2 : 62 px ->",62/3*R["09_70ynwe"]["s"]/np.linalg.norm(q(-1,.6,.3,-48.7)-q(-1,1.6,.3,-48.7)))
