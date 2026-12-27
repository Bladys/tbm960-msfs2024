import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "pieces_aile_gauchissement.py", [
('it = [(l - e, q) for q in av] + dem(l - e) + [(-l + e, q) for q in av[::-1]]; B, H = [], []\n', 'it = [(l - e, q) for q in av] + dem(l - e) + [(-l + e, q) for q in av[::-1]]; S = []\n'),
('    for dx, a in ext + it[::-1]: o, n = sur(x0 + dx, a); B.append(o - n * .03); H.append(o + n * haut(a) * MM)\n    R.append(dict(p=coulee([B, H], BLANC), nom="TAB_GUIGNOL"',
 '    for E_, I_ in zip(ext, it): S.append([o + n * h for o, n, h in [(*sur(x0 + dx, a), h) for dx, a, h in ((*E_, haut(E_[1]) * MM), (*E_, -.03), (*I_, -.03), (*I_, haut(I_[1]) * MM))]])      # sections de la paroi, d\'un bout a l\'autre du U : la tranche suit le bord avant en biais\n    R.append(dict(p=coulee(S, BLANC), nom="TAB_GUIGNOL"'),
])
