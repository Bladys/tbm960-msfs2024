import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from croix import *; from relief_test import touche
np.set_printoptions(precision=2, suppress=True, linewidth=200)
F_ = dict(h=f_haut, b=f_bas, a=f_acc); tout = lambda P: np.minimum(np.minimum(f_haut(P), f_bas(P)), f_acc(P))
def s_ex(P):
    r = REL(np.asarray(P, float)[None])[:, 0]; return float(LS[((r[:2] - CF) ** 2).sum(1).argmin()])          # abscisse exacte (projection sur la peau suivant la normale)
def pique(cam, px, f=tout):
    o, d = ray(cam, px); P = touche(o, d, f, 40., 260., .04)
    if P is None: return None
    r = REL(P[None])[:, 0]; s = s_ex(P); q = min(F_, key=lambda k: abs(F_[k](P[None])[0])); g = np.array([F_[q]((P + e)[None])[0] - F_[q]((P - e)[None])[0] for e in np.eye(3) * .03]); return P, s, r[3], r[2], q, g / np.linalg.norm(g)
def dit(n, cam, px):
    v = pique(cam, px); print("%-22s %s %-12s" % (n, cam, px), "-" if v is None else "H (%.2f %.2f %.2f) s %.2f e %.2f d %.2f [%s] n (%.2f %.2f %.2f)" % (*v[0], *v[1:4], v[4], *v[5]))
if __name__ == "__main__":
    for n, px in [("vis haute", (135, 99)), ("vis mi", (88, 530)), ("pene TL", (139, 171)), ("pene TR", (170, 177)), ("pene BR", (155, 254)), ("pene BL", (125, 250)), ("voyant ar", (186, 190)), ("ferrure 1", (92, 599)), ("ferrure 2", (123, 595)), ("ferrure 3", (136, 640)), ("teton", (149, 764)), ("vis doree", (201, 905)), ("anneau", (346, 1056)), ("gache", (352, 1093)), ("vis basse", (411, 1113)), ("vis haut av", (371, 175)), ("voyant av", (529, 442)), ("voyant creux", (329, 795)), ("tirette", (548, 758)), ("bouche", (571, 702))]: dit(n, "980", px)
    for n, px in [("tir AR ext", (990, 780)), ("tir AR mur", (1085, 697)), ("tir AV mur", (1172, 697)), ("tir AV ext", (1075, 783)), ("grille ar h", (505, 497)), ("grille ar b", (540, 515)), ("grille av h", (1000, 400)), ("grille av b", (1018, 414)), ("grille m h", (760, 440)), ("grille m b", (770, 465))]: dit(n, "hls", px)
    for n, px in [("fente obl 1", (215, 193)), ("fente obl 2", (312, 232)), ("voyant obl", (213, 282)), ("cordon", (568, 893)), ("plaque hg", (290, 1085)), ("plaque hd", (465, 1055)), ("plaque bd", (490, 1110)), ("plaque bg", (305, 1150)), ("vis claire", (503, 1055)), ("vis 1", (327, 1398)), ("vis 2", (497, 1365)), ("dorees", (557, 378)), ("d2", (568, 420)), ("d3", (582, 510)), ("d4", (603, 812))]: dit(n, "330", px)
