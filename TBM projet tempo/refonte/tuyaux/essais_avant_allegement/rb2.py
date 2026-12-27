from regle import *
b0, b1 = PA._bas(47.2), PA._bas(37.4)
regle([("ligne basse", v, b0, b1 - b0, -.6, 7.4, 1.35) for v in ("854", "846")], REF + "rbn2.jpg", 160)
for v in ("854", "846", "865g"): print(v, Image.open(VD + "v%s.png" % v).size)
