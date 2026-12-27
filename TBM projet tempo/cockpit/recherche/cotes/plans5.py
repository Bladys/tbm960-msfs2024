from plans import *
def vue(crop, a, b):
    """plan passant par la camera et deux points lus : normale dans H, point camera dans H"""
    im, p = lu(crop, *a); im, q = lu(crop, *b); c = CAMS[im]; d = rayon(c, [p, q]); o = H(c[:3])[0]; e = H(c[:3] + d) - o; n = np.cross(e[0], e[1]); return o, n / np.linalg.norm(n), e
def ligne(cD, a, b, cE, c, d):
    """droite 3D vue dans D par a-b et dans E par c-d ; rend un point, la direction et l'angle entre les deux plans"""
    o1, n1, e1 = vue(cD, a, b); o2, n2, e2 = vue(cE, c, d); u = np.cross(n1, n2); s = np.linalg.norm(u); u /= s; A = np.array([n1, n2, u]); p = np.linalg.solve(A, [n1 @ o1, n2 @ o2, 0]); return p, u, s
def surligne(crop, uv, p, u):
    """point de la droite 3D le plus proche du rayon lu"""
    im, q = lu(crop, *uv); c = CAMS[im]; o = H(c[:3])[0]; d = H(c[:3] + rayon(c, [q])[0])[0] - o; d /= np.linalg.norm(d); A = np.stack([u, -d], 1); s = np.linalg.lstsq(A, o - p, rcond=None)[0]; return p + s[0] * u, float(np.linalg.norm(p + s[0] * u - o - s[1] * d))
def t2(cD, a, cE, b):
    i1, p = lu(cD, *a); i2, q = lu(cE, *b); P, e = tri(CAMS[i1], p, CAMS[i2], q); return H(P)[0], e
if __name__ == "__main__":
    print("== disjoncteurs")
    L = dict(bande_haut=ligne("c1", (355, 152), (803, 572), "c2", (320, 350), (1168, 490)), bande_bas=ligne("c1", (275, 245), (780, 773), "c2", (130, 457), (1108, 645)), plaque_haut=ligne("c1", (268, 297), (763, 833), "c2", (172, 525), (1095, 705)), plaque_bas=ligne("c1", (162, 1112), (340, 1365), "c2", (218, 1628), (590, 1738)))
    for k, (p, u, s) in L.items(): u = u * (1 if u[2] > 0 else -1); print("%-12s dir x %.3f y %.3f a %.3f  sin %.2f" % (k, *u, s), end=" ")
    print()
    for n, c, uv, k in (("bande bas avant (D)", "c1", (275, 245), "bande_bas"), ("bande bas avant (E)", "c2", (130, 457), "bande_bas"), ("bande bas arriere (E)", "c2", (1108, 645), "bande_bas"), ("bande haut avant (D)", "c1", (355, 152), "bande_haut"), ("bande haut avant (E, garde)", "c2", (320, 350), "bande_haut"), ("bande haut arriere (E)", "c2", (1168, 490), "bande_haut"), ("plaque haut avant (D)", "c1", (268, 297), "plaque_haut"), ("plaque haut arriere (E)", "c2", (1095, 705), "plaque_haut"), ("plaque bas avant (D)", "c1", (162, 1112), "plaque_bas"), ("plaque bas a 590 (E)", "c2", (590, 1738), "plaque_bas"), ("plaque bas a 820 (E)", "c2", (820, 1805), "plaque_bas")):
        q, e = surligne(c, uv, *L[k][:2]); print("%-28s x %7.2f y %6.2f a %8.2f ecart %.2f" % (n, *q, e))
    for n, a, b in (("bande bas avant", (275, 245), (130, 457)), ("trait vert bas", (632, 607), (818, 575)), ("trait vert haut", (710, 530), (840, 478)), ("trait g bas", (378, 345), (338, 462)), ("trait g haut", (447, 262), (362, 375)), ("crochet haut", (563, 898), (772, 918)), ("crochet bas", (549, 992), (752, 1060))): q, e = t2("c1", a, "c2", b); print("%-20s x %7.2f y %6.2f a %8.2f ecart %.2f" % (n, *q, e))
    print("== pylone, bas")
    for n, a, c, b in (("arete ar basse", ("q3", (700, 770)), "q1", (515, 742)), ("levre ar corps", ("s7", (737, 938)), "q1", (515, 352))): q, e = t2(a[0], a[1], c, b); print("%-20s x %7.2f y %6.2f a %8.2f ecart %.2f" % (n, *q, e))
    c = CAMS["E"]
    def pl(crop, uv, p0, n): im, q = lu(crop, *uv); c = CAMS[im]; o = H(c[:3])[0]; d = H(c[:3] + rayon(c, [q])[0])[0] - o; k = ((np.array(p0) - o) @ np.array(n)) / (d @ np.array(n)); return o + k * d
    for x in (4.0, 3.8):
        print(" flanc gauche x=%.1f :" % x, [("%s" % n, pl("q2", uv, (x, 0, 0), (1, 0, 0)).round(2).tolist()[1:]) for n, uv in (("av haut", (118, 60)), ("av bas", (112, 697)), ("coude", (585, 1000)), ("ar bas", (1005, 1037)), ("arete chanfrein haut", (960, 230)), ("sommet flanc", (520, 28)))])
    for n, uv in (("chanfrein ext bas", (1005, 1037)), ("chanfrein int haut", (1145, 245)), ("chanfrein int bas", (1152, 960)), ("ar d haut", (1330, 185)), ("ar d bas", (1365, 830)), ("trappe hg", (1207, 822)), ("trappe hd", (1322, 733)), ("trappe bg", (1210, 917)), ("selecteur haut", (1262, 372))): print("  face ar a=-123.8", n, pl("q2", uv, (0, 0, -123.8), (0, 0, 1)).round(2).tolist())
    for n, uv in (("corps g", (232, 600)), ("corps d", (1189, 600)), ("chanfrein g", (315, 600)), ("chanfrein d", (1085, 600)), ("bas", (700, 770)), ("anneau g", (459, 450)), ("anneau d", (950, 450)), ("anneau h", (700, 215)), ("anneau b", (700, 720)), ("bouton g", (522, 455)), ("bouton d", (890, 460)), ("bouton h", (705, 280)), ("bouton b", (705, 640))): print("  D face ar a=-123.85", n, pl("q3", uv, (0, 0, -123.85), (0, 0, 1)).round(2).tolist())
    for n, uv in (("corps g", (335, 600)), ("corps d", (712, 600)), ("bas", (515, 742)), ("trappe hg", (440, 667)), ("trappe bd", (608, 732)), ("anneau h", (515, 453)), ("anneau b", (515, 657))): print("  F face ar a=-123.85", n, pl("q1", uv, (0, 0, -123.85), (0, 0, 1)).round(2).tolist())
    print("  F plancher y=-15.6 : pied de la niche", pl("q1", (520, 947), (0, -15.6, 0), (0, 1, 0)).round(2).tolist(), "niche g/d", pl("q1", (400, 947), (0, -15.6, 0), (0, 1, 0)).round(2).tolist(), pl("q1", (645, 947), (0, -15.6, 0), (0, 1, 0)).round(2).tolist())
