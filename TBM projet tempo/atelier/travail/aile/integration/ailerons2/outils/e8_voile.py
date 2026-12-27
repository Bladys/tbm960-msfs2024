import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils"); sys.dont_write_bytecode = True
from remplace import applique
applique("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/pieces_aile_saumon.py", [
 ('''(points releves a .05 in de la peau, z .13 et 3.1)
    U0 = [(-8.35, 8.36, 8.52), (-9.5, 8.36, 8.54), (-11, 8.37, 8.58), (-13, 8.41, 8.63), (-15, 8.46, 8.69), (-16.9, 8.54, 8.75), (-16.35, 13.82, 13.71), (-15, 13.66, 13.57), (-13, 13.40, 13.35), (-11, 13.11, 13.10), (-9.5, 12.88, 12.88), (-8.35, 12.69, 12.69)]
    r = nappe(np.array([[(x, a, .13), (x, b, 3.1)] for x, a, b in U0]), NOIR, dec=40)''',
  '''(points releves sur la peau, z .13, 2 et 3.1 ; ecart .06 in)
    U0 = [(-8.35, 8.31, 8.40, 8.47), (-9.5, 8.31, 8.41, 8.49), (-11, 8.32, 8.44, 8.53), (-13, 8.36, 8.50, 8.58), (-15, 8.42, 8.59, 8.64), (-16.9, 8.50, 8.69, 8.71), (-16.35, 13.87, 13.78, 13.76), (-15, 13.72, 13.64, 13.62), (-13, 13.45, 13.41, 13.40), (-11, 13.16, 13.15, 13.15), (-9.5, 12.93, 12.93, 12.95), (-8.35, 12.74, 12.76, 12.77)]
    r = nappe(np.array([[(x, y + (.06 if y < 11 else -.06), z) for y, z in zip(Y_, (.13, 2.0, 3.1))] for x, *Y_ in U0]), NOIR, dec=40)'''),
])
