import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from mesure import *
C2, x2, y2, z2, C1, d1, l1, n1 = np.load(os.path.join(D, "reperes.npy"))[:8]
def sur_plan(im, P, o, n, base):
    """points de l'agrandissement -> coordonnees locales sur le plan (o, n) ; base = 3 vecteurs"""
    O = []
    for u in ecran(im, P):
        c, d = rayon(im, u); S = lambda t: (lambda X: np.array([X[0], X[1], -3.85 - SM(-3.85 - X[2])]))(c + t * d); a, b = 0., 200.
        fa = (S(a) - o) @ n
        for _ in range(60):
            m = (a + b) / 2
            if ((S(m) - o) @ n) * fa > 0: a = m
            else: b = m
        q = S(a) - o; O.append([q @ v for v in base])
    return np.array(O)
B = [x2, y2, z2]; np.set_printoptions(precision=2, suppress=True, linewidth=170)
L = {"906": [(1065, 560), (1130, 550), (1170, 592), (1225, 588), (1245, 640), (1335, 730), (1340, 775), (1290, 830), (1235, 835), (1150, 850), (1115, 830)], "877": [(480, 760), (520, 748), (560, 772), (600, 775), (622, 812), (665, 845), (675, 905), (640, 960), (590, 985), (545, 990)], "874": [(760, 620), (800, 605), (845, 632), (885, 630), (898, 665), (968, 750), (970, 790), (935, 800), (900, 830), (840, 850), (790, 852)]}
for x in (2.1, 2.6):
    print("ferrure verte, plan x =", x)
    for im, P in L.items(): print(" ", im, sur_plan(im, P, C2 + x * x2, x2, B)[:, 1:].tolist())
print("console en tole : plan exterieur x = -.45")
for im, P in {"874": [(522, 645), (590, 625), (590, 700), (525, 700), (680, 612), (680, 690), (600, 700)], "906": [(716, 640), (830, 595), (832, 680), (718, 685), (965, 580), (960, 645)], "865g": [(385, 780), (520, 772), (520, 862), (388, 868), (655, 760), (650, 860)]}.items(): print(" ", im, sur_plan(im, P, C2 - .45 * x2, x2, B)[:, 1:].tolist())
print("face arriere de la console : plan z = -1.35")
b = lambda *P: [(X * 900 / 1166, Y * 900 / 1166) for X, Y in P]
# recadrage 1 : image 865, origine (520, 600) dans la video 3840, 900 px de large sur 1166 -> pixels zz865g
Z = lambda P: [((520 + X * 900 / 1166) * V.E2 * 1.649, ((600 + Y * 900 / 1166) * V.E2 - 250) * 1.649) for X, Y in P]
for n, P in (("face claire", [(545, 495), (820, 495), (820, 690), (760, 770), (690, 782), (610, 765), (548, 690)]), ("disque", [(592, 685), (690, 585), (785, 685), (690, 775)]), ("moyeu", [(632, 682), (690, 620), (745, 680), (690, 745)]), ("plaque dessus", [(385, 545), (440, 490), (830, 490), (830, 500)])): print(" ", n, sur_plan("865g", Z(P), C2 - 1.35 * z2, z2, B)[:, :2].tolist())
print("flanc de la console : plan x = -.6 (y, z)")
print(sur_plan("865g", Z([(388, 545), (545, 510), (545, 640), (440, 745), (390, 640), (400, 860), (450, 850), (532, 850), (588, 850), (430, 480), (430, 240), (150, 330), (150, 545)]), C2 - .6 * x2, x2, B)[:, 1:].tolist())
print("moteur : plan x = .32 (y, z)"); print(sur_plan("865g", Z([(210, 680), (300, 560), (390, 560), (390, 790), (300, 790)]), C2 + .32 * x2, x2, B)[:, 1:].tolist())
print("cloison : point ou la suite du gros tube et les gaines passent")
