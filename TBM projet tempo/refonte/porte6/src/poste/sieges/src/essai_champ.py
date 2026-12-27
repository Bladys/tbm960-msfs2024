# -*- coding: utf-8 -*-
"""essai_champ.py : chaque panneau de cuir passe par son champ et son relief sur 4 000 points au hasard ; dit les erreurs, valeurs non finies et bornes. Aucun rangement necessaire."""
import sys, time; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, siege as SG, relief as RL, traceback
g = np.random.default_rng(0)
for nom, f in (("assise", SG.assise), ("dossier", SG.dossier), ("tete", SG.appuie_tete), ("bras", SG.accoudoir)):
    for p in f()[2]:
        if p.F is None: print("  ", p.nom, "sans nappe"); continue
        t0 = time.time()
        try:
            T, Q, F = p.grille(); k = g.integers(0, len(F), 4000); w = g.dirichlet((1, 1, 1), 4000); c = F[k][:, :3]; t, q = (T[c] * w).sum(1), (Q[c] * w).sum(1); ch = RL.champ(p); r = RL.fonction(p)(ch, t, q, t * 1.0, q * 100.0, 4.0); N = ch.lit(ch.N, t, q); mauvais = [n for n, x in (("h", r.h), ("alb", r.alb), ("rug", r.rug), ("occ", r.occ), ("N", N)) if not np.isfinite(x).all()]
            print("%-24s %5.1f s  h %.2f a %.2f  rug %.2f a %.2f  couleur %.2f  ts %s %s" % (p.nom, time.time() - t0, r.h.min(), r.h.max(), r.rug.min(), r.rug.max(), r.alb.mean(), hasattr(p, "ts"), "NON FINI " + str(mauvais) if mauvais else ""), flush=True)
        except Exception as e: print("!!", p.nom, repr(e)[:200]); traceback.print_exc(limit=-2)
