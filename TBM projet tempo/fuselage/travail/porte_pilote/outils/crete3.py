"""croise les lignes d'aretes vues sur t980 et n330 : pour chaque pixel de l'arete n330 (rayon), le point du rayon qui se projette sur la ligne d'arete de t980"""
from relief_test import *
from cam980 import r980, p980
from cam330 import r330, p330
np.set_printoptions(precision=2, suppress=True)
def dl(q, L):
    a, b = L[:-1], L[1:]; D = b - a; t = np.clip(((q[:, None] - a) * D).sum(2) / (D ** 2).sum(1), 0, 1); return np.linalg.norm(q[:, None] - (a + t[..., None] * D), axis=2).min(1)
def croise_l(px, rr, pj, L):
    o, d = rr(px); d = d[0]; t = np.arange(40, 260, .03); P = o + t[:, None] * d; ok = (P[:, 0] > 14.2) & (P[:, 0] < 27) & (P[:, 1] > -14.5) & (P[:, 1] < 30) & (P[:, 2] > -148.5) & (P[:, 2] < -112.7); P = P[ok]
    if not len(P): return None
    m = dl(pj(P), np.array(L, float)); i = m.argmin(); return P[i], m[i]
def dit(P): r = [v[0] for v in REL(P[None])]; return "H (%.2f %.2f %.2f)  d %.2f  e %.2f  w %.2f  s %.1f" % (*P, r[2], r[3], r[4], abscisse(P)[0])
INT9 = [(300, 138), (380, 145), (405, 152), (415, 165), (425, 200), (440, 235), (455, 285), (470, 320), (487, 370), (500, 400), (520, 440), (540, 480), (555, 515)]
SIL9 = [(300, 50), (340, 57), (380, 65), (410, 75), (430, 92), (440, 110), (450, 145), (460, 185), (480, 235), (500, 285), (520, 330), (540, 385), (555, 420), (568, 470), (577, 520), (590, 575), (604, 642)]
if __name__ == "__main__":
    print("bord de la glace vu de n330 x arete paroi/face vue de t980")
    for px in [(20, 219), (60, 232), (100, 245), (150, 270), (200, 295), (250, 315), (300, 342), (350, 365), (385, 385), (400, 410), (408, 440)]:
        P, m = croise_l(px, r330, p980, INT9); print(px, dit(P), "ecart px %.1f" % m)
    print("fente n330 / voyant n330 / voyant t980")
    for px in [(215, 193), (312, 232)]:
        o, d = r330(px); t = np.arange(40, 260, .03); P = o + t[:, None] * d[0]; r = REL(P); print(px, [tuple(P[i].round(2)) + (round(float(r[3][i]), 2),) for dd in (-3.0, -3.5, -4.0) for i in [np.abs(r[2] - dd + (np.abs(r[3]) > 6) * 9).argmin()]])
    P, m = croise_l((213, 282), r330, p980, [(527, 447), (531, 437)]); print("voyant avant", dit(P), "ecart %.1f" % m)
    print("bas du bord clair (limite clair/fonce) n330 x t980"); LC = [(330, 632), (390, 635), (450, 640), (500, 641), (560, 644), (603, 645)]
    for px in [(5, 652), (60, 650), (150, 649), (250, 646), (350, 643), (430, 642), (480, 648), (505, 655)]: P, m = croise_l(px, r330, p980, LC); print(px, dit(P), "ecart px %.1f" % m)
    print("fente courbe : t980 (521,530)-(505,590) x ..."); 
    print("creux haut n330 : (0,703) (200,698) (430,690)")
