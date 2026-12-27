from plan3 import *
k = 1676 / 1600
print("images", list(M.Q)[:12])
for nom, X, Y in (("haut compresseur", 960, 360), ("sombre a droite", 1080, 352), ("sombre, sous la charniere", 1060, 300), ("bord poulie", 1120, 392), ("durite rose gauche haut", 890, 335), ("durite rose droite haut", 1010, 320), ("durite rose bas droite", 1030, 355), ("boite beige", 1100, 375), ("patte verte", 1160, 340)):
    print("%-26s" % nom, {x: np.round(plan("865", (X * k, Y * k), (x, 0, 0), (1, 0, 0))[1:], 1).tolist() for x in (7, 5, 3, 1, -1, -3)})
print("durites actuelles", {n: proj("865", P).tolist() for n, P in dict(a=[(6.45, 12.85, 54.4), (3.6, 13.25, 54.9), (.4, 13.28, 57.4), (-2.9, 13.2, 59.4), (-3.9, 12.7, 70.9)], b=[(7.95, 12.85, 54.4), (5.9, 13.4, 55.75), (2.0, 13.3, 59.8), (2.3, 13.3, 70.9)]).items()})
print("etalon : 1600 px de large = 1676 ; a l'ecran c_865 : diviser par", k)
