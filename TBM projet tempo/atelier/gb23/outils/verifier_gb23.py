# -*- coding: utf-8 -*-
"""Contrôle commun de la famille (commun/verifier_famille.py), avec deux différences : les six animations du sol en pente sont connues (contrôlées à part par verifier_pente.py), et le câble est toujours lu dans son animation GPU_CABLE, à l'image 0 quand l'état ne la règle pas.
Le contrôle commun prend la pose fixe du fichier ; ici elle est la position de liaison, câble branché, comme le jeu le demande : il annonce donc un écart sur le câble dans les états où la commande n'est pas citée. Le contrôle « même place avec ou sans squelette » est fait par verifier_cable.py.
    FAMILLE=gb23 python verifier_gb23.py <dossier model>"""
import sys, os
SOLS = ("GPU_SOL_HAUTEUR", "GPU_SOL_ROULIS", "GPU_SOL_TANGAGE", "GPU_SOL_CABLE_HAUTEUR", "GPU_SOL_CABLE_ROULIS", "GPU_SOL_CABLE_TANGAGE")      # ajoutées par apres_export.py
C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "commun"); sys.path.insert(0, C); f = os.path.join(C, "verifier_famille.py"); t = open(f, encoding="utf-8").read()
for a, b in (("if a not in temps: continue\n        t = temps[a] / 30.0;", 'if a not in temps and a != "GPU_CABLE": continue\n        t = temps.get(a, 0) / 30.0;'), ("if not e: dit(np.abs((M[i] @ h.T).T[:, :3] - x).max() < 2e-5,", "if False: dit(True,"), ("LONG = {a + suf: n for a, n in AF.ANIMS.values()}", "LONG = {**{a + suf: n for a, n in AF.ANIMS.values()}, **{q: 100 for q in %r}}" % (SOLS,))): assert t.count(a) == 1, a; t = t.replace(a, b)
exec(compile(t, f, "exec"), dict(__name__="__main__", __file__=f))
