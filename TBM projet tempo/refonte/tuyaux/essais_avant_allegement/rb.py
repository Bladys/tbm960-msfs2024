from regle import *
b0, b1 = PA._bas(47.2), PA._bas(37.4)
regle([("ligne basse", v, b0, b1 - b0, -.6, 7.4, 1.15) for v in ("906", "874", "876", "877")], REF + "rbn.jpg", 160)
