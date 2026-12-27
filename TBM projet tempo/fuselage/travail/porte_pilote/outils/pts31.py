import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
montre("bout spherique (240,1156) x (563,888)", _980=(563, 888), _330=(240, 1156))
montre("haut de la bande (232,1097) x (577,849)", _980=(577, 849), _330=(232, 1097))
montre("bout avant bas (478,1118) x (599,888)", _980=(599, 888), _330=(478, 1118))
montre("bout avant bas (478,1118) x (563,888)", _980=(563, 888), _330=(478, 1118))
for n, px in (("bande haut", (232, 1097)), ("bande bas", (240, 1156)), ("vif haut", (288, 1096)), ("vif bas", (301, 1147)), ("av haut", (468, 1052)), ("av bas", (478, 1118)), ("pli g", (310, 1130)), ("pli d", (474, 1096)), ("levre g", (206, 1200)), ("levre d", (478, 1157)), ("panneau g bas", (222, 1290))):
    print(n, px, "  ".join("x %.1f: a %.2f y %.2f" % (x, *plan(px, x)[[2, 1]]) for x in (22.2, 22.7, 23.2, 23.8)))
