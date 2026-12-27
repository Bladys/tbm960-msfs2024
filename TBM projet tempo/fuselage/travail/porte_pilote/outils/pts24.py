import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts20 import *; import pieces_fus_porte_pilote as Q
def plan(px, x, cam="330"): o, r = ray2(cam, px); t = (x - o[0]) / r[0]; return o + t * r
def liste(n, L, x):
    print(n, "(x %s) :" % (x if not callable(x) else "f"), " ".join("(%.2f, %.2f)" % (P[2], P[1]) for P in (plan(p, x) for p in L)))
print("toutes les listes en (a, y)")
liste("bord avant face principale", [(143, 1023), (150, 1040), (152, 1140), (162, 1240), (177, 1340), (200, 1440), (214, 1500)], 20.5)
liste("coin arriere du panneau", [(207, 1205), (225, 1290), (250, 1390), (272, 1485)], 22.6)
liste("coin arriere du panneau", [(207, 1205), (225, 1290), (250, 1390), (272, 1485)], 23.0)
for x in (22.3, 22.6): liste("renfoncement, bord avant", [(452, 990), (470, 1040), (492, 1100), (495, 1140), (480, 1155)], x); liste("renfoncement, levre", [(480, 1155), (350, 1175), (210, 1195)], x); liste("renf. paroi ar", [(160, 1035), (205, 1195), (220, 1100), (230, 1170)], x)
for x in (22.1, 23.0, 24.0): liste("plaque HG HD BD BG", [(230, 1098), (470, 1055), (493, 1115), (245, 1168)], x)
liste("vis claire", [(504, 1055)], 22.3); liste("vis noires", [(497.5, 1366), (330, 1400)], 22.6); liste("vis noires", [(497.5, 1366), (330, 1400)], 22.9)
liste("bas du panneau", [(272, 1487), (350, 1477), (470, 1460), (520, 1445)], 22.8)
liste("panneau haut, bas", [(395, 972), (450, 962), (530, 945)], 21.1); liste("panneau haut, rainure", [(417, 900), (470, 887), (525, 875)], 21.1)
liste("fente avant de l'accoudoir", [(452, 690), (435, 790), (420, 855), (392, 975)], 21.1); liste("fente avant de l'accoudoir", [(452, 690), (435, 790), (420, 855), (392, 975)], 20.4)
liste("accoudoir dessus", [(0, 860), (50, 880), (115, 892), (165, 870), (250, 850), (350, 830), (390, 805), (400, 765), (415, 705), (435, 685)], 20.4)
liste("accoudoir dessous", [(0, 997), (60, 1005), (100, 1015), (145, 1022), (270, 1000), (390, 975)], 20.3)
liste("limite claire", [(50, 650), (200, 647), (400, 645), (457, 645), (485, 652), (502, 652)], 21.5); liste("limite claire", [(50, 650), (200, 647), (400, 645), (457, 645), (485, 652), (502, 652)], 22.3)
liste("face principale, bas", [(0, 1475), (50, 1495), (100, 1512), (150, 1518), (180, 1508)], 20.3)
liste("poche coin", [(80, 1068), (82, 1040), (75, 1012)], 20.5)
liste("bouton", [(172, 769)], 23.6)
print("bouche"); montre("bouche", _980=(571, 702), _330=(385, 755))
print("bord de la glace a l'avant : t980 x n330")
E3 = [(265, 320), (325, 350), (385, 380), (407, 420), (410, 445), (408, 475), (400, 500), (390, 525), (345, 537)]
for p in ((480, 478), (488, 492), (494, 504), (498, 516), (499, 524), (499, 540), (498, 554), (492, 576), (482, 592)): P = courbe("t980 %s" % (p,), p, E3); r = REL(P[None])[:, 0]; print("          w %.2f" % r[4])
