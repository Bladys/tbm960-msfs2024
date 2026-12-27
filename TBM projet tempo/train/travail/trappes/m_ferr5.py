# -*- coding: utf-8 -*-
"""Ferrure et bielle gauches vues sur 12_ie3knv (TBM 960) : a quelle abscisse ?"""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_latte6 import *
R=json.load(open("recale.json")); I0=lambda P: [np.array(p) for p in T1("12_ie3knv",P)]
pin=I0([(400,637),(432,637)]); print("axe de la chape, photo :",np.round(pin,1))
print("modele K : accroche gauche (u 2.0, v 1.8, a -69.3) ->",np.round(q(1,2.0,1.8,-69.3),1))
for u,v in ((2.0,1.8),(2.4,1.25),(2.2,1.25),(1.9,1.25),(2.0,1.1)):
    print("  u %.2f v %.2f :"%(u,v)," ".join("a %.1f (%.1f ; %.1f)"%(a,*q(1,u,v,a)) for a in (-60,-63,-66,-66.4,-69.3,-72)))
for v in (1.0,1.25,1.5,1.8,2.1): print("  axe photo, si v = %.2f : (u, a) gauche du boulon %s, droite %s"%(v,np.round(ab(1,pin[0],v=v),2),np.round(ab(1,pin[1],v=v),2)))
