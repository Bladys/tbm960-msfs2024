# -*- coding: utf-8 -*-
"""Trappe droite : rampe du bord libre, lus sur 3l95vt (vues/bas_d.jpg)."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_rampe import *
P={"arete basse du plateau":[(193,598),(215,632),(240,668),(270,711),(300,752),(340,812),(385,873)],
   "pied de la rampe":[(168,640),(200,700),(225,731),(250,763),(300,830),(350,898)],
   "limite blanc/noir du bord libre":[(150,672),(180,710),(220,762),(260,812),(300,862),(340,914)],
   "arete sous le placard ?":[(196,585),(222,623)]}
for n,L in P.items():
    print(n)
    for p in L: print("  ",p," ".join("v%.2f:(x %.2f, b %.1f)"%(v,-xb(-1,p,v)[0] if False else xb(-1,p,v)[0],xb(-1,p,v)[1]) for v in ((.56,.60,.64,.68,.72) if "plateau" in n or "?" in n else (.06,.10,.14,.18))))
print("ouvertures ajustees",DEG)
