import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from pts2 import *
T9 = [("vis haute", (130.3, 96.7)), ("vis mi", (88, 530)), ("pene TL", (139, 171)), ("pene TR", (170, 177)), ("pene BR", (155, 254)), ("pene BL", (125, 250)), ("pene c", (147, 213)), ("voyant ar", (181.5, 189)), ("ferrure 1", (92, 599)), ("ferrure 2", (123, 595)), ("ferrure 3", (136, 640)), ("ferrure c", (108, 618)), ("teton", (149, 764)), ("vis doree", (201, 905)), ("anneau", (346, 1056)), ("gache", (352, 1093)), ("vis basse", (411, 1113)), ("vis haut av", (371, 175)), ("voyant av", (529, 442)), ("voyant haut", (456.4, 198.6)), ("voyant creux", (329, 795))]
for n, px in T9: dit(n, "980", px)
d3 = lambda px, d: (px[0] + d[0], px[1] + d[1])
for n, px in [("fente obl 1", (215 + 29, 193 - 27)), ("fente obl 2", (315 + 29, 232 - 27)), ("voyant obl", (213 + 29, 282 - 27))]: dit(n, "330", d3(px, DEC3))
for n, px in [("cordon", (568, 893)), ("vis claire", (503, 1055)), ("vis 1", (327, 1398)), ("vis 2", (497, 1365)), ("dorees 1", (557, 378)), ("d2", (568, 420)), ("d3", (582, 510)), ("d4", (602, 812)), ("d5", (616, 1017)), ("d6", (630, 1236)), ("d7", (608, 1410)), ("plaque hg", (290, 1085)), ("plaque hd", (465, 1055)), ("plaque bd", (490, 1110)), ("plaque bg", (305, 1150)), ("levre g", (205, 1188)), ("levre d", (482, 1138))]: dit(n, "330", px)
