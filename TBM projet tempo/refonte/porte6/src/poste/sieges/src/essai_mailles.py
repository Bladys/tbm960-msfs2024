import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import siege as S
from mailles import *
for nom, f in (("assise", S.assise), ("dossier", S.dossier), ("tete", S.appuie_tete), ("bras", S.accoudoir)):
    c, ts, P, B = f(); n = Noeud(nom)
    for p in P: n.panneau(p)
    for b in B: n.bouchon(*b)
    n.fini(); o, t, i = n.controle()
    for e in o[:12]: print("   ouverte", n.d["v"][e[0]].round(2), n.d["v"][e[1]].round(2))
