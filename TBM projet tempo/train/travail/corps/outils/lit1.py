from rayons import *
np.set_printoptions(precision=2, suppress=True)
print("ame droite : bord avant-bas puis bord arriere, points de tr_a sur le plan de la silhouette de tr_front")
C, n = plan_vue("F", (345, 712), (490, 617))
for e, L in (("avant", [(820, 442), (860, 478), (900, 512), (940, 548), (980, 584), (1005, 607)]), ("arriere", [(815, 412), (860, 455), (900, 492), (940, 530), (980, 562)])):
    for q in L: print(e, q, sur_plan("A", *q, C, n))
print("ame gauche")
C, n = plan_vue("F", (500, 225), (558, 335))
for e, L in (("avant", [(455, 470), (420, 500), (380, 538), (340, 578), (300, 616), (270, 645)]), ("arriere", [(465, 432), (430, 465), (390, 500), (350, 540), (310, 575)])):
    for q in L: print(e, q, sur_plan("B", *q, C, n))
print("longeron droit sur le flanc X=-1.85 :", [sur_x("A", u, v, -1.85) for u, v in ((760, 405), (760, 447), (470, 420), (470, 458), (200, 422), (200, 459))])
print("longeron gauche sur X=1.85 :", [sur_x("B", u, v, 1.85) for u, v in ((500, 427), (500, 467), (900, 430), (900, 468))])
print("rebord haut droit : tr_a x tr_top"); 
for a, t in (((1110, 370), (490, 250)), ((1125, 420), (430, 310)), ((1145, 480), (370, 372))): print(a, t, *proche("A", a, "T", t))
print("tete : bord arriere X=0", [sur_x("A", u, v, 0) for u, v in ((960, 281), (1000, 281), (1025, 272), (1050, 269), (1115, 267), (1135, 275), (1150, 300))], "gauche", [sur_x("B", u, v, 0) for u, v in ((300, 298), (270, 295), (250, 288), (225, 283), (160, 281), (145, 290), (130, 310))])
print("bras, dessous et dessus vus de face @Z1.75", [sur_z("F", u, v, 1.75) for u, v in ((203, 822), (311, 828), (215, 733), (300, 760), (505, 93), (378, 55), (480, 180), (372, 150))])
print("petite oreille : fond, flancs a X=1.45", [sur_x("B", u, v, 1.45) for u, v in ((650, 641), (590, 594), (702, 594), (583, 550), (712, 550), (650, 594), (680, 594), (572, 510), (735, 510))])
print("grande oreille a X=-2.85", [sur_x("A", u, v, -2.85) for u, v in ((605, 695), (517, 600), (701, 600), (512, 510), (706, 510), (609, 610), (655, 610))])
print("grande oreille a X=-2.85 raccords", [sur_x("A", u, v, -2.6) for u, v in ((735, 440), (480, 440), (500, 470), (715, 470))])
