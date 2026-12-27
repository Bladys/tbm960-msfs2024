# -*- coding: utf-8 -*-
"""Place de la plaquette de remorquage et du coin du nez, lue sur 3l95vt avec la camera fine et les petits decalages de m_global4."""
from m_global4 import *
import sys
c0,z,r=cale4(dict(vp=.72)); y=dict(zip(NM,z)); p=dict(th={1:DEG[1]+y["dthL"],-1:DEG[-1]+y["dthR"]},d={1:np.array([y["dxL"],y["dyL"]]),-1:np.array([y["dxR"],y["dyR"]])})
xc=lambda b:K.x_charniere(-45.05-np.asarray(b))
def inv(c,P,v,x0=(3,3)):
    s=least_squares(lambda t:Q(c,t[0],v,t[1],p)[0]-np.array(P,float),x0,x_scale=[1,2]); return s.x if np.abs(s.fun).max()<.5 else np.array([np.nan]*2)
print("plaquette, plateau a .72 : u, b")
for nom,P in (("haut avant",(166,440)),("haut, plus loin",(177,460)),("bas avant",(194,577)),("bas, ligne blanche debut",(198,586)),("bas arriere",(223,625)),("texte 1re ligne debut",(188.5,505)),("texte 1re ligne fin",(199,527)),("texte derniere debut",(199,555)),("texte derniere fin",(211,575)),("28 gauche",(172.5,458)),("28 droite",(178,468)),("marque basse",(196,565)),("marque basse 2",(200.5,576)),("crete a cote du haut",(163,437)),("crete a cote du bas",(192,577))):
    print("  %-26s"%nom,"  ".join("v %.2f: u %.2f b %.2f"%(v,*inv(-1,P,v)) for v in (.68,.72,.76)))
print("coin du nez, porte gauche (pied, v .10 et .15) : x, b")
for P in ((917.7,601),(926,610),(931,625),(933,640),(905,592),(915,605),(918,625),(915,650),(905,690),(893,700)):
    print("  G",P,"  ".join("v %.2f: x %.2f b %.2f"%(v,xc(t[1])-t[0],t[1]) for v in (.05,.10,.15,.30,.50) for t in [inv(1,P,v,(5,1))]))
for P in ((172,612),(165,625),(160,640),(150,640),(152,652),(165,665),(180,690)):
    print("  D",P,"  ".join("v %.2f: x %.2f b %.2f"%(v,xc(t[1])-t[0],t[1]) for v in (.05,.10,.15,.30,.50) for t in [inv(-1,P,v,(5,1))]))
