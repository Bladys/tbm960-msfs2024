import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils"); sys.dont_write_bytecode = True
from remplace import applique
A = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(A + "pieces_aile_peau.py", [
 ('''    P = lambda x, d: np.stack([np.full(2, x), y_bas(np.full(2, x), a) + DB - d, a], -1); a = np.array([-160.40, float(G.AILERON_B0(238.7)) + .025]); u, v = 238.30, float(G.x_bout("saumon", a[1], "b")) - .045      # second cote du coin qui depasse la peau, au-dessus de la baie du bout d'aile : on en voyait le dos par la fente, aileron baisse
    Q += [nappe(np.stack([P(u, .014), P(v, .014)]), BLANC, 440, vers=(0, -1, 0)), nappe(np.stack([P(u, .014)[1:].repeat(2, 0) + [[0, 0, 0], [0, .014, 0]], P(v, .014)[1:].repeat(2, 0) + [[0, 0, 0], [0, .014, 0]]]), BLANC, 442, vers=(0, 0, -1)), nappe(np.stack([P(v, .014), P(v, 0)]), BLANC, 444, vers=(1, 0, 0))]
''', ''),
 ('bande(np.r_[plan_x(FIXE_E, G.AILERON_B0), 210, 220, 230, 239.0], lambda x: G.AILERON_B0(x) + .025, FIXE_E, "saumon", 400)]', 'bande(np.r_[plan_x(FIXE_E, G.AILERON_B0), 210, 219, 226, 230, 232.5, 234.5, 236, 237.2, 238.2, 239.0], lambda x: G.AILERON_B0(x) + .025, FIXE_E, "saumon", 400)]      # stations serrees vers le bout, ou la peau se releve : avec moins, la doublure passait au-dessus de la tranche de la peau et montrait son dos par la fente'),
])
applique(A + "pieces_aile_saumon.py", [
 ('''    r = Piece().ajoute(np.array([(-17.0, 8.75, .3), (-17.0, 8.95, 3.1), (-16.3, 13.66, 3.1), (-16.3, 13.76, .3)]), [(0, 1, 2, 3)], [[(40, 0), (42.8, 0), (42.8, 5), (40, 5)]], NOIR); return garde((p + q + tourne(r, np.array([0, 10.0, 1.5]))).T(M))      # le voile noir, devant le renvoi, bouche la vue vers l'avant, jusque sous la peau du dessus''',
  '''    # voile noir devant le renvoi, prolonge d'un seul tenant sous la peau du dessus et sur celle du dessous jusqu'au logement : il bouche la vue vers l'avant et couvre le dos de la peau (points releves a .05 in de la peau, z .13 et 3.1)
    U0 = [(-8.35, 8.36, 8.52), (-9.5, 8.36, 8.54), (-11, 8.37, 8.58), (-13, 8.41, 8.63), (-15, 8.46, 8.69), (-16.9, 8.54, 8.75), (-16.35, 13.82, 13.71), (-15, 13.66, 13.57), (-13, 13.40, 13.35), (-11, 13.11, 13.10), (-9.5, 12.88, 12.88), (-8.35, 12.69, 12.69)]
    r = nappe(np.array([[(x, a, .13), (x, b, 3.1)] for x, a, b in U0]), NOIR, dec=40); return garde((p + q + tourne(r, np.array([-12.0, 11.0, 1.6]))).T(M))'''),
 ('def tete(d, fin="visserie", h=.0165, n=12):', 'def tete(d, fin="visserie", h=.0165, n=16):'),
])
import re
f = A + "pieces_aile_saumon.py"; s = open(f, encoding="utf-8").read(); i = s.index("# fenetre transparente en forme de cacahuete"); j = s.index("FEN = boucle_lisse("); print(s[i:j])
