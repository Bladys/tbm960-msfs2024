# -*- coding: utf-8 -*-
"""Tour 5, radar : pied des oreilles pose sur la vraie peau du capot (et non sur le cylindre : pres de l'aile le conge du capot passait au-dessus et le pli se dechirait), chants plus minces, coins plus ronds, filets presque a fleur."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); from remplace import remplace
F = os.path.join(ICI, "..", "..", "atelier", "aile", "pieces_aile_equipement.py")
remplace(F, [
    ("EP_OREILLE, DEDANS = .105, .16", "EP_OREILLE, DEDANS = .080, .16"),
    ("rb, ra, bi = .24, .17, .034", "rb, ra, bi = .30, .22, .030"),
    ("axis=1); cg = .18\n", "axis=1); cg = .22\n"),
    ("    for sg in (1, -1):\n        mi = np.array([sg, 1, 1.0])\n        def met(P, F_, Nc, U):      # P (k, 3) local", """    A0, NA0, B0_ = A.copy(), NA.copy(), MR[:3, :3]
    for sg in (1, -1):
        mi = np.array([sg, 1, 1.0]); A, NA = A0.copy(), NA0.copy(); X = monde(A[:, 0] * mi); nr = (NA[:, 0] * mi) @ B0_.T; dep = np.zeros(len(X))
        for _ in range(8): dep = np.clip(dep + .8 * (.004 - coque_haute(X + dep[:, None] * nr)), -.12, .22)      # la vraie peau du capot, conge avec l'aile compris
        X = X + dep[:, None] * nr; gr = np.stack([coque_haute(X + e) - coque_haute(X - e) for e in np.eye(3) * .02], 1); gr /= np.maximum(np.linalg.norm(gr, axis=1, keepdims=True), 1e-9); gr = np.where(((gr * nr).sum(1) > .7)[:, None], gr, nr); A[:, 0], NA[:, 0] = local(X) * mi, (gr @ B0_) * mi
        def met(P, F_, Nc, U):      # P (k, 3) local"""),
    ("ha = .018 * np.sqrt(k) - .004 * (k <= 0)", "ha = .0065 * np.sqrt(k) - .004 * (k <= 0)"),
    ("prof = [(-.045, -.035 * np.ones(nb)), (-.020, ha), (.020, ha), (.045, -.035 * np.ones(nb))]", "prof = [(-.045, -.035 * np.ones(nb)), (-.016, ha), (.016, ha), (.045, -.035 * np.ones(nb))]"),
    ("nv = [-tr, norme_(nr - .55 * tr), norme_(nr + .55 * tr), tr]", "nv = [norme_(nr - .5 * tr), norme_(nr - .22 * tr), norme_(nr + .22 * tr), norme_(nr + .5 * tr)]"),
], essai="essai" in sys.argv)
