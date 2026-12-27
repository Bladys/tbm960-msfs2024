# -*- coding: utf-8 -*-
"""Pied de la rampe du bord libre : ecart en px entre la ligne lue et le modele, pour plusieurs distances au milieu ; mesure perpendiculaire au bord, et limite blanc/noir comme temoin."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_latte6 import *
G=np.array([(917,622),(910,650),(900,685),(885,740),(868,800),(855,850)],float); GN=np.array([(936,655),(925,690),(910,735),(893,790),(875,845)],float)
D=np.array([(168,640),(200,700),(225,731),(250,763),(300,830),(350,898)],float); DN=np.array([(150,672),(180,710),(220,762),(260,812),(300,862),(340,914)],float)
def ligne(c,x,v,bs): return np.array([q(c,K.x_charniere(-45.05-b)-x,v,-45.05-b) for b in bs])
def ecart(P,L):                                   # distance signee du point P a la polyligne L
    r=[]
    for p in P:
        best=None
        for i in range(len(L)-1):
            d=L[i+1]-L[i]; t=np.clip(((p-L[i])@d)/(d@d),0,1); e=p-(L[i]+t*d); s=np.sign(d[0]*e[1]-d[1]*e[0]); h=np.hypot(*e)
            if best is None or h<abs(best): best=s*h
        r.append(best)
    return np.array(r)
bs=np.linspace(0.3,26,60)
for nom,c,P in (("gauche pied",1,G),("droite pied",-1,D)):
    for v in (.14,):
        for x in (.66,.80,.95,1.10): print("%-12s x %.2f v %.2f"%(nom,x,v)," ".join("%+.1f"%e for e in ecart(P,ligne(c,x,v,bs))))
for nom,c,P in (("gauche b/n",1,GN),("droite b/n",-1,DN)):
    for x,v in ((.03,.085),(.03,.14),(.06,.14)): print("%-12s x %.2f v %.2f"%(nom,x,v)," ".join("%+.1f"%e for e in ecart(P,ligne(c,x,v,bs))))
# echelle : px par pouce en travers
for c in (1,-1):
    print("px par pouce en x a b=8 :",c,np.hypot(*(q(c,K.x_charniere(-53)-1,.14,-53)-q(c,K.x_charniere(-53)-2,.14,-53))))
