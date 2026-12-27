# -*- coding: utf-8 -*-
"""Trappe gauche, rampe du bord libre et plateau, lus sur 12_ie3knv recale : (x depuis l'axe de l'avion, b) pour une hauteur v donnee."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_latte6 import *
from scipy.optimize import least_squares as ls
def xb(c,p,v):
    s=ls(lambda z:q(c,K.x_charniere(-45.05-z[1])-z[0],v,-45.05-z[1])-np.array(p,float),[1.2,6.0],diff_step=1e-3); return s.x
P={"arete basse du plateau":[(880,582),(870,620),(860,660),(850,700),(840,740),(830,785),(823,815),(815,860)],
   "pied de la rampe (creme)":[(917,622),(910,650),(900,685),(885,740),(868,800),(855,850)],
   "limite blanc/noir du bord libre":[(936,655),(925,690),(910,735),(893,790),(875,845)],
   "arete haute du plateau (ligne sombre)":[(843,560),(832,620),(825,680)]}
for n,L in P.items():
    print(n)
    for p in L: print("  ",p," ".join("v%.2f:(x %.2f, b %.1f)"%(v,*xb(1,p,v)) for v in ((.60,.64,.68,.72) if "plateau" in n else (.10,.14,.18))))
