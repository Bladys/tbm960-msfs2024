# -*- coding: utf-8 -*-
"""Equerre avant droite, goujon et vis de la lame fixe : projections du modele et relecture des points de la photo 09_70ynwe."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_latte6 import *
A0=-45.05; no=lambda v: v/np.linalg.norm(v)
def axe(c,a): p,d=K._charniere(c); return p+(a-p[2])/d[2]*d, d
def cadre(c,a):
    o,d=axe(c,a); U=np.array([-c,0,0.0]); U=no(U-(U@d)*d); V=-c*np.cross(d,U); return o,U,V,d
o,U,V,Dd=cadre(-1,A0); H=lambda u,v,z: o+u*U+v*V+z*Dd
g=lambda u,v,z: pjc(H(u,v,z),x)[0]
print("equerre D=-3.40 :"," ".join("(%.2f,%.2f)->(%.0f;%.0f)"%(u,v,*g(u,v,-3.40)) for u,v in [(-.05,.93),(.09,.67),(.24,.595),(.34,.42),(.455,.42),(.455,1.0),(.36,1.9),(-.05,1.9)]))
print("fente :"," ".join("(%.2f,%.2f)->(%.0f;%.0f)"%(u,v,*g(u,v,-3.36)) for u,v in [(.03,1.44),(.27,1.325)]))
print("goujon : haut (.045,1.06,-2.23)->",g(.045,1.06,-2.23)," epaule .945 ->",g(.045,.945,-2.23)," bout .755 ->",g(.045,.755,-2.23))
print("vis fixes : ",[("D%.2f V%.2f"%(d,v),np.round(g(.06,v,d),1)) for d,v in ((-.62,.66),(-1.55,.66),(-1.55,.40),(-1.7,.40),(-1.9,.5))])
from scipy.optimize import least_squares as ls
def uv(p,z): s=ls(lambda q:g(q[0],q[1],z)-p,[.2,.8]); return s.x
def dv(p,u): s=ls(lambda q:g(u,q[0],q[1])-p,[.6,-1.5]); return s.x
Z=lambda p: np.array(T1("09_70ynwe",[p])[0])
print("photo, plan D -3.40 (U,V) :"); 
for n,p in (("bord gauche haut",(140,330)),("gauche 340",(141,345)),("gauche 375",(146,375)),("chanfrein 385",(150,385)),("chanfrein 405",(162,405)),("fente gauche",(146,316)),("fente droite",(196,333)),("bord droit haut",(218,310)),("bord droit bas",(220,440)),("limite du jaune, droite",(210,337)),("limite du jaune, milieu",(185,322))): print("  %-24s"%n,p,np.round(Z(p),1),np.round(uv(Z(p),-3.40),2))
print("photo, goujon centre (130,320) (130,346) (129,373) plan D -2.23 :",[np.round(uv(Z(p),-2.23),2) for p in ((130,318),(130,346),(129,373))]," plan -2.0",[np.round(uv(Z(p),-2.0),2) for p in ((130,318),(130,346),(129,373))]," plan -2.6",[np.round(uv(Z(p),-2.6),2) for p in ((130,318),(130,346),(129,373))])
print("photo, vis fixe centre (113,338), haut (113,314) bas (115,363) -> (V, D) si U=.06 :",[np.round(dv(Z(p),.06),2) for p in ((113,338),(113,314),(115,363))]," si U=.10",[np.round(dv(Z(p),.10),2) for p in ((113,338),(113,314),(115,363))])
