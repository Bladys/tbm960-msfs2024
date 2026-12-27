# -*- coding: utf-8 -*-
"""Trappe gauche : silhouette de l'arete basse du plateau (x = 1,55) sur la photo recalee, selon le profil de hauteur ; ecart horizontal en px avec la ligne lue."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_latte6 import *
L=np.array([(884,565),(880,582),(870,620),(860,660),(850,700),(840,740),(830,785),(823,815),(815,860)],float)
PR={"actuel":([47.22,48.85,51.40,60.70,61.70],[.64,.61,.40,.40,.62]),
    "fiche .42 etroit":([47.22,48.85,50.5,55.0,56.45,60.05,61.5],[.64,.61,.66,.66,.42,.42,.66]),
    "pente .54":([47.22,48.85,51.0,56.6,60.2,63.2],[.64,.61,.66,.54,.54,.66]),
    "pente .52":([47.22,48.85,51.0,56.6,60.2,63.2],[.64,.61,.66,.52,.52,.66]),
    "pente .50":([47.22,48.85,51.0,56.6,60.2,63.2],[.64,.61,.66,.50,.50,.66]),
    "plat .66":([47.22,48.85,51.0,90],[.64,.61,.66,.66])}
for n,(X,Y) in PR.items():
    r=[]
    for b in (3,4.5,6,8,10,12,13.5,15,16.5,18,20,22,24):
        a=-45.05-b; h=float(np.interp(-a,X,Y)); p=q(1,K.x_charniere(a)-1.50,h,a); 
        i=np.interp(p[1],L[:,1],L[:,0]); r.append("%d:%+.0f"%(b,p[0]-i))
    print("%-18s"%n," ".join(r))
