# -*- coding: utf-8 -*-
"""Ou tombe la crete de mon modele par rapport a la crete lue sur la photo 3l95vt, camera reajustee."""
from m_cam2 import *
P={-1:dict(haut=(157.5,417.5),bas=(192.5,590)),1:dict(haut=(878.7,396),bas=(880,580))}
for c,h in ((1,.64),(-1,.69)):
    d=DEG[c]; q=lambda u,v,b: pjc(pt3(c,u,v,b,d),x)[0]
    print("porte",c,"modele : crete coin haut",np.round(q(1.56,h,2.17),1),"crete coin bas",np.round(q(5.92-1.52,h,2.17),1),"| photo",P[c])
    print("    bord avant peau noire u 1.5 / 4.4 :",np.round(q(1.5,0,0),1),np.round(q(4.4,0,0),1)," levre dedans",np.round(q(4.4,.14,.02),1),"pied de rampe",np.round(q(4.4,.14,.97),1))
    for b in (1.2,1.5,1.8,2.17,2.5):
        print("    plan b %.2f : coin haut (u %.2f ; v %.2f)   coin bas (u %.2f ; v %.2f)"%((b,)+tuple(plan_b(P[c]["haut"],c,b))+tuple(plan_b(P[c]["bas"],c,b))))
