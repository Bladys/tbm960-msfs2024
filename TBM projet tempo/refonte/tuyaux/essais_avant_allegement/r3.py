from regle import *
b0, b1 = PA._bas(47.2), PA._bas(37.4); Q = PA._q2(); C2, Z = Q[:3, 3], Q[:3, 2]
regle([("ligne basse", v, b0, b1 - b0, -1.0, 7.4, 1.35) for v in ("873", "877", "854", "876")], REF + "rg_b2.jpg", 150)
regle([("verticale", v, C2, -Q[:3, 1], .6, 7, 1.2) for v in ("873", "877", "854")], REF + "rg_v2.jpg", 150)
