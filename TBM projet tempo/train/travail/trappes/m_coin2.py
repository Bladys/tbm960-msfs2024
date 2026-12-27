# -*- coding: utf-8 -*-
"""Coin de la crete (plateau, rampe avant, rampe basse) des deux portes sur 3l95vt : (b, d) a v = .72 ; sensibilites en pixels par pouce."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_cam2 import *
import numpy as np
from scipy.optimize import least_squares
xch=lambda b:5.95+.75*b/42.25
P=lambda c,b,d,v: q_(c,xch(b)-d,v,b)
q_=lambda c,u,v,b: pjc(pt3(c,u,v,b,DEG[c]),x)[0]
try: q_(1,3,.72,2)
except Exception: pass
import inspect; print(inspect.getsource(pt3))
def test(c,b,d,v): return pjc(pt3(c,xch(b)-d,v,b,DEG[c]),x)[0]
for n,c,Q in (("G",1,[("coin crete",(879.4,581)),("crete haut",(877.6,420)),("crete milieu",(877.6,500))]),("D",-1,[("coin crete",(194,590)),("crete milieu",(180,510)),("crete haut",(163,440))])):
    for v in (.68,.72,.76):
        for nom,p in Q:
            s=least_squares(lambda z:test(c,z[0],z[1],v)-np.array(p),[1.8,1.5],diff_step=1e-4); print(n,"v %.2f"%v,nom,"b %.2f d %.2f (reste %.2f)"%(*s.x,np.linalg.norm(s.fun)))
    o=test(c,1.8,1.47,.72); print("   sensibilites px/in : b",np.round((test(c,1.9,1.47,.72)-o)/.1,1)," d",np.round((test(c,1.8,1.57,.72)-o)/.1,1)," v",np.round((test(c,1.8,1.47,.82)-o)/.1,1))
