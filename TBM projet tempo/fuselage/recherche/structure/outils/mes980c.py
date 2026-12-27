import sys; sys.path.insert(0,sys.argv[1])
from mes980 import *
print("== vitre laterale droite (peau)")
L("contour vitre",[("haut AR",(2076,1033)),("AR milieu",(2064,1082)),("bas AR",(2070,1151.5)),("pointe basse AV",(2242,1212)),("AV 1",(2254.5,1173)),("AV 2",(2224,1124)),("AV 3",(2182,1070)),("haut AV",(2158,1038)),("haut milieu",(2121,1032))],x0=4.5,z0=1.1)
L("trait du cadre",[("a",(2059,1011)),("b",(2130,1013)),("c",(2174,1001.5)),("d",(2212,982)),("f",(2045.5,1079)),("g",(2046,1124)),("h",(2053,1165)),("i",(2136,1194)),("j",(2197,1215)),("k",(2242,1232)),("l",(2259,1221)),("m",(2265,1200)),("n",(2273,1182)),("o",(2315,1226))],x0=4.5,z0=1.1)
L("divers",[("pastille laiton bas",(1629,1223)),("trait recouvrement toit AR",(1480,920)),("trait recouvrement toit AV",(2097,944))],x0=5.5,z0=1.)
