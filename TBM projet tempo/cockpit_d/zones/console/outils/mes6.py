import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from mes2 import *
import cales
def cyl2(n, uv, r=RC):
    o, d = cales.rayon2(n, uv); C = np.array([0, YC, AC]); oo = o - C; A = (d[:, 1:] ** 2).sum(1); B = (d[:, 1:] * oo[1:]).sum(1); c = (oo[1:] ** 2).sum() - r * r; t = (-B - np.sqrt(np.maximum(B * B - A * c, 0))) / A; P = o + d * t[:, None]; return np.stack([P[:, 0] * MM, np.degrees(np.arctan2(-(P[:, 2] - AC), P[:, 1] - YC))], 1)
def S(t, r): print("%-46s" % t, np.round(np.asarray(r)[:, :2], 1).tolist())
if __name__ == "__main__":
    S("B fente ar (ligne 3022), coins", cyl("B", [(2770, 3022), (2615, 3020), (2905, 3028), (2549, 2950), (2981, 2955), (2549, 2900)]))
    S("B arete ar du dos", cyl("B", [(2700, 3062), (2430, 3050), (3110, 3075), (2380, 3010), (3150, 3020)]))
    S("B fente avant", cyl("B", [(2690, 1853), (3050, 1862), (2680, 1800), (3058, 1800)]))
    S("B bords fente y=2100", cyl("B", [(2635, 2050), (3042, 2050), (2600, 2500), (3010, 2500)]))
    S("B bords du dos y=2050/2500", cyl("B", [(2468, 2050), (3082, 2050), (2440, 2500), (3080, 2500), (2395, 2900), (3155, 2900)]))
    S("E fente ar", cyl("E", [(4035, 3095), (4060, 3078), (4018, 3097)])); S("E arete ar du dos", cyl("E", [(3998, 3118), (4100, 3090)]))
    S("E fente avant", cyl("E", [(3750, 2858)]))
    G = lambda u, v: (640 + u / 3.2, 600 + v / 3.2); V = lambda u, v: (130 + u / 2.4, v / 2.4); Z = lambda u, v: (280 + u / 2.3, 150 + v / 2.3); J = lambda u, v: (280 + u / 2.3, v / 2.3)
    S("G pointe tige, bas de fente, bords", cyl2("G", [G(398, 530), G(398, 656), G(362, 640), G(437, 640), G(360, 500), G(438, 500)]))
    S("G arete ar dos g d", cyl2("G", [G(322, 664), G(476, 664)]))
    S("V pointe tige, bas fente, haut fente", cyl2("V", [V(822, 635), V(915, 890), V(600, 380), V(850, 890), V(1000, 870)])); S("V arete ar", cyl2("V", [V(780, 950), V(1070, 850)]))
    S("Z bas fente", cyl2("Z", [Z(370, 1075), Z(240, 970), Z(455, 1035)])); S("Z haut fente", cyl2("Z", [Z(780, 385), Z(850, 400)]))
    S("J pointe tige, bas fente, haut", cyl2("J", [J(672, 232), J(750, 462), J(830, 440), J(520, 105), J(600, 135), J(690, 120)]))
    for im, L in (("B", [(1960, 1850)]),): pass
    print("pont (deck) B : bord g/d du pied du dos"); print(deck("B", [(2440, 1950), (3100, 1950), (2395, 2500), (3110, 2500), (2380, 2900), (3170, 2900), (2380, 3080), (3110, 3150)], 0) if deck.__code__.co_argcount > 2 else deck("B", [(2440, 1950), (3100, 1950), (2395, 2500), (3110, 2500), (2380, 2900), (3170, 2900)]))
