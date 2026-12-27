import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts20 import *
print("arete avant de la garniture claire (t980 silhouette x n330 arete)")
AR = [(495, 345), (510, 390), (515, 445), (517, 537), (520, 595), (523, 645)]; AR2 = [(503, 300), (504, 655), (507, 695), (511, 745), (512, 772)]
for p in ((566, 456), (571, 480), (576, 500), (580, 528), (585, 552), (591, 580), (597, 600), (601, 616), (604, 626), (606, 644)): courbe("t980 %s" % (p,), p, AR)
print("bord avant du panneau du haut")
PH = [(495, 655), (500, 695), (507, 757), (517, 777), (520, 840), (523, 875), (527, 890), (529, 920), (530, 945)]
for p in ((612, 650), (614, 680), (617, 700), (618, 720), (624, 760), (628, 785), (628, 800)): courbe("t980 %s" % (p,), p, PH)
montre("coin bas av panneau haut", _980=(627, 802), _330=(530, 945))
def sur(n, px, d=None, x=None, f=None, e=None):
    """rayon n330 coupe : profondeur d donnee, plan x donne, ou ecart e donne"""
    o, r = ray2("330", px); t = np.arange(90, 190, .02); P = o + t[:, None] * r
    if x is not None: k = np.abs(P[:, 0] - x).argmin()
    else:
        R = REL(P); v = np.abs(R[2] - d) if d is not None else np.abs(R[3] - e); v[np.abs(R[3]) > 12] = 99; k = v.argmin()
        if v[k] > .1: print(n, px, "pas coupe", round(float(v[k]), 2)); return None
    print("%-26s n330 %s H (%.2f %.2f %.2f) %s" % (n, px, *P[k], info(P[k]))); return P[k]
print("vis dorees sur la bride")
for px in ((557, 376), (571, 421), (581, 510), (601, 813), (615, 1017), (630, 1235), (607, 1410), (430, 239), (152, 126)): sur("doree", px, d=-.75)
print("vis blanche ovale, bout de tige, piece claire du bas"); sur("ovale", (570, 892), d=-.80); sur("tige grise", (607, 1152), d=-.80); sur("cordon", (597, 885), d=-.80); sur("claire bas", (556, 1442), d=-.75)
print("joint et tole : e a d du modele")
if __name__ == "__main__":
    print("languette");
    for px in ((504, 655), (507, 695), (511, 745), (512, 772), (560, 520), (572, 595), (582, 645), (590, 695), (595, 745), (596, 760), (587, 774)):
        for d in (-1.0, -2.0, -3.0): sur("languette", px, d=d)
