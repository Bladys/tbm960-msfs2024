# aile gauche N101NX (photo 2066626, intrados, bord d attaque en bas) : homographie par les trappes rondes dont la position vient de la camera RIAT (agent des cotes), puis position des pattes du caisson de volet
import json, numpy as np
from scipy.optimize import least_squares
R="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"
d=json.load(open(R+'cotes/riat_panneaux.json',encoding='utf-8'))
P=dict(l=(954,415),i=(598.5,434.5),e=(317.5,449),c=(25,465),k=(953.5,600),h=(461,598),d=(183.5,608),m=(1162,602.5))
k=list(P); S=np.array([P[q] for q in k],float); T=np.array([[d[q][1],d[q][0]] for q in k])   # (|y|, bras)
o=S.mean(0); s=400.; Q=(S-o)/s
def h(v,q): H=np.append(v,1).reshape(3,3); w=np.c_[q,np.ones(len(q))]@H.T; return w[:,:2]/w[:,2:]
A=np.linalg.lstsq(np.c_[Q,np.ones(len(Q))],T,rcond=None)[0]; f=least_squares(lambda v:(h(v,Q)-T).ravel(),np.r_[A.T.ravel(),0,0])
print('residus mm',dict(zip(k,np.round(1000*(h(f.x,Q)-T)).tolist())),'rms %.0f mm'%(1000*np.sqrt((f.fun**2).mean())))
def pos(u,v): return h(f.x,(np.array([[u,v]])-o)/s)[0]
for n,p in {'patte A (bord ext photo)':(88,268),'patte B':(368,243),'patte C (contre rail central)':(750,205),'patte D':(1200,158),'rail central, pied':(775,285),'rail central, bout':(832,118),'carter central, coupe':(815,183),'plaque noire (levage)':(762,303),'ferrure ovale':(322,302),'bouchon noir rond':(1091,300),'petite trappe':(69,332),'joint tole ext':(78,330),'joint tole centre':(772,330),'joint tole int':(1115,240),'bord peau intrados a gauche':(200,281),'bord peau intrados milieu':(600,240),'bord peau intrados droite':(1000,198),'levre extrados gauche':(200,201),'levre extrados milieu':(600,161),'levre extrados droite':(1000,115),'puits de train angle':(1143,285)}.items():
    y,a=pos(*p); print('%-32s |y| %.2f  bras %.2f'%(n,y,a))
