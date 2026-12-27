import sys; sys.path.insert(0, "refonte/train_avant/outils")
from edite import edite
edite("pieces_train_trappes.py", [
('if g[1] < v and (n[1] < -.30 or n[0] < -.55) and p.m[i] in (ROUGE, BLANC): p.m[i] = SOMBRE', 'if g[1] < v and (n[1] < (.15 if p.m[i] == ROUGE else -.30) or n[0] < -.55 or abs(n[2]) > .60) and p.m[i] in (ROUGE, BLANC): p.m[i] = SOMBRE'),
('    for i, (a0, a1) in enumerate(((-47.56, LATTES[0][1]),) + tuple(LATTES[1:])):\n', '''    for k in (1, 2):          # languettes de caoutchouc aux deux bouts des encoches de charniere : porte fermee, on voyait par la les pieces blanches du fond du puits [E]
        for za, zb in ((CH[k][0] + .26, CH[k][0] - .03), (CH[k][1] + .03, CH[k][1] - .26)): u0 = .13 if k == 1 else .03; P.append(couche(voile([[(u0, .192, z), (.28, .192, z), (.28, .22, z), (u0, .22, z)] for z in (za, zb)], SOMBRE, dec=600), c))
    for i, (a0, a1) in enumerate(((-47.56, LATTES[0][1]),) + tuple(LATTES[1:])):
'''),
('"acier_nu" if k == 0 else "acier_phosphate"), a, "UVD")          # axes sombres', '"acier_nu" if k == 0 else SOMBRE), a, "UVD")          # axes sombres'),
])
edite("pieces_train_bas.py", [
('(b - .34, .47)], YE, ZE, 26, "acier_nu"', '(b - .34, .47)], YE, ZE, 36, "acier_nu"'),
('(b - .050, .606)], YE, ZE, 26, "acier_chaud"', '(b - .050, .606)], YE, ZE, 36, "acier_chaud"'),
('(x1 - .5, t), (x1 - .5, 0)], y, z, 24, a,', '(x1 - .5, t), (x1 - .5, 0)], y, z, 32, a,'),
('for u, q in P][::c], y, z, 20, m, ferme=True', 'for u, q in P][::c], y, z, 28, m, ferme=True'),
('(u1, bord[1] - .02))][::c], y, z, 24, m, ferme=True)', '(u1, bord[1] - .02))][::c], y, z, 32, m, ferme=True)'),
])
edite("pieces_train_corps.py", [('(.290, .13), (.297, 0)], 15, "mastic_noir"', '(.290, .13), (.297, 0)], 22, "mastic_noir"')])
edite("exporter_train.py", [
('ECART = (0, .040, .16, .45, 1.6)                              # pouces : 1,0, 4, 11 et 40 mm, un demi-pixel', 'ECART = (0, .062, .16, .45, 1.6)                              # pouces : 1,6, 4, 11 et 40 mm, un demi-pixel'),
('PETIT = (0, .24, .75, 2.4, 7.0)                               # pouces : 6, 19, 61 et 178 mm', 'PETIT = (0, .30, .75, 2.4, 7.0)                               # pouces : 8, 19, 61 et 178 mm'),
('segments=32, coll=E.TMP', 'segments=28, coll=E.TMP'),
])
