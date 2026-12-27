from rayons import *
np.set_printoptions(precision=2, suppress=True)
def ecart_axe(v, u, w, ax=(0, 0)):
    """Distance signee de l'axe de la jambe au rayon (dans XZ) et hauteur Y au point le plus proche."""
    C, d = rayon(v, u, w); p = np.array([ax[0] - C[0], ax[1] - C[2]]); q = np.array([d[0], d[2]]); s = p @ q / (q @ q); P = C + s * d; k = q / np.linalg.norm(q); n = np.array([-k[1], k[0]]); return round(float(n @ np.array([P[0] - ax[0], P[2] - ax[1]])), 3), round(float(P[1]), 2)
print("A arriere", [ecart_axe("A", u, v) for u, v in ((760, 288), (700, 290), (600, 293), (480, 296), (1000, 281), (1050, 269), (1115, 267))], "avant", [ecart_axe("A", u, v) for u, v in ((780, 534), (500, 530), (740, 531))])
print("B arriere", [ecart_axe("B", u, v) for u, v in ((560, 301), (700, 300), (820, 300), (280, 295), (225, 283), (160, 281))], "avant", [ecart_axe("B", u, v) for u, v in ((560, 536), (420, 536), (800, 536))])
print("F gauche", [ecart_axe("F", u, v) for u, v in ((640, 398), (700, 412), (800, 437), (900, 462))], "droite", [ecart_axe("F", u, v) for u, v in ((800, 660), (850, 672), (900, 686))])
print("R droite", [ecart_axe("R", u, v) for u, v in ((612, 363), (800, 395), (850, 412))], "gauche", [ecart_axe("R", u, v) for u, v in ((500, 592), (600, 625), (700, 660), (800, 690))])
