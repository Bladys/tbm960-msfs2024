# -*- coding: utf-8 -*-
"""budget_tex.py : surface de texture demandee par chaque maille (aire x poids au carre), pour voir ou vont les pixels."""
import sys, numpy as np
SRC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src"; sys.path.insert(0, SRC); sys.argv = ["apercu.py"]
import apercu as Q, construit as K, gtc, geo
K.objet = Q.objet; K.tourne = Q.tourne; gtc.mot = lambda *a, **k: geo.Piece(); K.monte()
import atelier as A
vus, L = set(), []
for x in Q.SCENE:
    nom, col = x[0], x[1]
    if col != "BAS" or "LUM" in nom: continue
    L.append(x)
print(type(L[0]), [type(q).__name__ for q in L[0]][:8], len(L)); print(L[0][:2])
D = {"PLC_BAS": .60, "PLC_FOND": .45, "PLC_NOIR_BAS": .12, "PLC_NOIR_COL": .12, "PLQ_PRISES": .8, "PLQ_VOLANT_G": .8, "PLQ_VOLANT_D": .8, "PLQ_COLONNE_D": .8}
import re, collections
R = collections.OrderedDict(); vu = set()
for nom, ou, V, T, F in L:
    g = np.array([not f.startswith(("CKP_", "TBM960_")) for f in F])
    if not g.any(): continue
    a = np.linalg.norm(np.cross(V[T[g, 1]] - V[T[g, 0]], V[T[g, 2]] - V[T[g, 0]]), axis=1).sum() / 2 * 25.4 ** 2; k = re.sub(r"_\d\d$", "", nom)
    if nom.startswith(("PLC_VI",)) and k in vu: continue          # maille partagee
    vu.add(k) if nom.startswith("PLC_VI") else None
    d = D.get(nom, 1.0); R[nom] = (a, a * d * d)
s = sum(x[1] for x in R.values()); print("total pondere %.0f mm2 ; a 6.4 px/mm : %.0f %% du carre" % (s, 100 * s * 6.41 ** 2 / 4096 ** 2))
for n, (a, w) in sorted(R.items(), key=lambda e: -e[1][1])[:45]: print("%-16s aire %8.0f pondere %7.0f  %4.1f %%" % (n, a, w, 100 * w / s))
