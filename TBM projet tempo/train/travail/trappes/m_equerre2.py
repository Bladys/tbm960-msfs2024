# -*- coding: utf-8 -*-
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_latte6 import *
from scipy.optimize import least_squares as ls
A0=-45.05; no=lambda v: v/np.linalg.norm(v)
def axe(c,a): p,d=K._charniere(c); return p+(a-p[2])/d[2]*d, d
def cadre(c,a):
    o,d=axe(c,a); U=np.array([-c,0,0.0]); U=no(U-(U@d)*d); V=-c*np.cross(d,U); return o,U,V,d
o,U,V,Dd=cadre(1,A0); H=lambda u,v,z: o+u*U+v*V+z*Dd; g=lambda u,v,z: pjc(H(u,v,z),x)[0]
dv=lambda p,u: ls(lambda q:g(u,q[0],q[1])-p,[.6,-1.5]).x
print("GAUCHE lame fixe, modele (U .03) :"," ".join("D%.2f V%.2f (%.0f;%.0f)"%(d,v,*g(.03,v,d)) for d,v in ((-.34,.205),(-.34,1.1),(-.49,1.25),(-2.62,1.25),(-2.16,.5),(-2.24,.205),(-.62,.66),(-1.55,.66))))
print("photo : bord de la plaque (901,237) (904,250) (907,264) (910,276) -> (V,D) si U=-.04, .03 :",[[np.round(dv(np.array(p,float),u),2) for u in (-.04,.03)] for p in ((901,237),(904,250),(907,264),(910,276))])
print("photo : noir haut (914,247) (914,253), tige brune bas (912.5,272) gauche (911,262) droite (916,262) -> (V,D) si U .03 .10 .15 :",[[np.round(dv(np.array(p,float),u),2) for u in (.03,.10,.15)] for p in ((914,247),(914,253),(912.5,272),(911,262),(916,262))])
print("boulons de la lame, photo (917,291.5)(912.5,318)(907.5,343) -> (u, a) si v .20 :",[np.round(ab(1,np.array(p,float),v=.20),2) for p in ((917,291.5),(912.5,318),(907.5,343))]," v .17",[np.round(ab(1,np.array(p,float),v=.17),2) for p in ((917,291.5),(912.5,318),(907.5,343))])
print("tube, trou centre (898,311) -> (v,a) u=.115 :",np.round(ab(1,np.array((898,311.)),u=.115),3))
print("latte : coin haut de l'aile (887.5,322) u=.235 :",np.round(ab(1,np.array((887.5,322.)),u=.235),3)," pli (900,322) u=.28 :",np.round(ab(1,np.array((900,322.)),u=.28),3))
print("latte, chant avant de l'ame, points (904,326)(905.5,335)(906,345)(905,356) si v=.19,.215,.25 :",[[np.round(ab(1,np.array(p,float),v=v),2) for v in (.18,.215,.25)] for p in ((904,326),(905.5,335),(906,345),(905,356))])
print("vis de latte (903,353) v=.20 .24 :",[np.round(ab(1,np.array((903,353.)),v=v),2) for v in (.20,.24)])
print("axe de charniere (u=v=0) a -45.1 : gauche",q(1,0,0,-45.1)," droite",q(-1,0,0,-45.1),"  photo gauche (930,232) droite (74,267)")
for c,p in ((1,(930,232)),(-1,(74,267))):
    print("  c",c,"-> (x, y) a a=-45.1 :",np.round(ls(lambda w: pjc(np.array([w[0],w[1],-45.1]),x)[0]-np.array(p,float),[c*5.9,-22]).x,3)," modele",np.round(axe(c,-45.1)[0],3))
