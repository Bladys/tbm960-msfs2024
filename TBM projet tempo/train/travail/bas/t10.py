from face import *
# repere local du compas inferieur : u = X, v = s le long de l'axe pivot->genou, w = normale vers l'avant/dessous
B, G, H = (np.array(p) for p in (K.COMPAS_BAS_T, K.COMPAS_GENOU_T, K.COMPAS_HAUT_T))
sb = (G - B) / np.linalg.norm(G - B); nb = np.cross([1, 0, 0], sb); nb = nb if nb[2] > 0 else -nb
sh = (G - H) / np.linalg.norm(G - H); nh = np.cross([1, 0, 0], sh); nh = nh if nh[1] > 0 else -nh
print("bas s", sb, "n", nb, "L", np.linalg.norm(G - B)); print("haut s", sh, "n dessus", nh, "L", np.linalg.norm(G - H))
def loc(P, O, s, n): d = P - O; return np.array([d[0], d @ s, d @ n])
pts = dict(contour_gauche=[(412, 110), (380, 185), (345, 270), (320, 340), (292, 415), (280, 445), (275, 470), (274, 520), (274, 620), (276, 720)], contour_droit=[(574, 60), (573, 140), (574, 200), (590, 222), (620, 245), (680, 290), (740, 338), (800, 385), (840, 420), (865, 452), (882, 490), (886, 540), (884, 640), (880, 725)],
    pieds_int=[(388, 725), (388, 600), (392, 585), (410, 562), (440, 545), (500, 525), (560, 512), (620, 512), (680, 526), (720, 545), (750, 563), (768, 590), (772, 725)],
    poche=[(478, 150), (440, 185), (400, 280), (365, 370), (335, 440), (322, 480), (322, 515), (345, 540), (375, 547), (430, 530), (500, 492), (580, 480), (680, 500), (740, 535), (790, 547), (812, 530), (815, 500), (780, 460), (700, 395), (620, 320), (570, 270), (545, 220), (535, 165)],
    pave=[(425, 350), (577, 350), (580, 425), (418, 425)], trou=[(487, 303)], pastille_ap=[(478, 65), (478, 140), (540, 140), (548, 70)], pastille_g=[(280, 675), (332, 640), (385, 675), (332, 710)], pastille_d=[(778, 678), (828, 645), (876, 678), (828, 715)])
for v in ("a08_f", "a08"):
    print("==", v)
    for n, L in pts.items():
        r = [loc(m.plan(v, p, (B + nb * (.3 if n not in ("poche", "trou") else .12), nb), None, "COMPAS_BAS"), B, sb, nb) for p in L]; print("  %-14s" % n, " ".join("(%.2f,%.2f)" % (q[0], q[1]) for q in r))
