# -*- coding: utf-8 -*-
"""Latte en L des deux portes, relue sur les zooms gradues lat_d8 et lat_g8."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from m_latte6 import *
D0=lambda P: T1("09_70ynwe",P); G0=lambda P: T1("10_abylut",P)
L={(-1,"rouge dehors"):D0([(222,480),(243,520),(262,555),(283,595),(300,618)]),(-1,"haut de l'aile"):D0([(200,450),(220,488),(240,528),(260,566),(283,610)]),(-1,"pli"):D0([(187,475),(200,500),(215,530),(228,555),(240,580),(250,600)]),
   (1,"rouge dehors"):G0([(627,405),(622,430),(616,460),(611,490),(606,520),(601,550)]),(1,"haut de l'aile"):G0([(630,410),(626,440),(619,470),(615,500),(610,530),(606,550)]),(1,"pli"):G0([(655,420),(650,450),(645,480),(641,500),(638,515)])}
for (c,n),p in L.items():
    (u,v),r=ligne_uv(c,p); print("%2d %-15s libre u %.2f v %.3f res %s |"%(c,n,u,v,np.round(r,1))," ".join("u %.2f -> v %.3f"%(uu,ligne_uv(c,p,u=uu)[0][1]) for uu in ((.12,.2,.25,.30) if n!="pli" else (.28,.35,.42,.50))))
print("bord avant de l'aile plate, DROITE")
for v in (.17,.20,.22,.25): print("   v %.2f"%v,[tuple(float(x) for x in np.round(ab(-1,np.array(p),v=v),2)) for p in D0([(167,455),(168,480),(172,505),(177,520),(183,540),(190,560)])])
print("bord avant de l'aile plate, GAUCHE")
for v in (.17,.20,.22,.25): print("   v %.2f"%v,[tuple(float(x) for x in np.round(ab(1,np.array(p),v=v),2)) for p in G0([(663,415),(665,430),(667,460),(669,485)])])
print("vis : DROITE 1,2 ; GAUCHE 1")
for v in (.20,.22,.24,.26,.28): print("   v %.2f"%v,[tuple(float(x) for x in np.round(ab(-1,np.array(p),v=v),2)) for p in D0([(184,512),(215,570)])],[tuple(float(x) for x in np.round(ab(1,np.array(p),v=v),2)) for p in G0([(660,468)])],"| dorees 1..3 D",[tuple(float(x) for x in np.round(ab(-1,np.array(p),v=v),2)) for p in D0([(110.7,396),(138.3,447.3),(165,495)])],"G",[tuple(float(x) for x in np.round(ab(1,np.array(p),v=v),2)) for p in G0([(686,350),(678.3,398.3),(668,450)])])
