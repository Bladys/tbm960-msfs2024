from croix import *
def ligne(px9, proj, L):
    """point du rayon t980 dont la projection tombe sur la polyligne L de l'autre photo"""
    o, d = ray("980", px9); t = np.arange(60, 260, .02); P = o + t[:, None] * d; P = P[(P[:, 0] > 21) & (P[:, 0] < 25.5)]; q = proj(P); L = np.array(L, float); v = q[:, 1] - np.interp(q[:, 0], L[:, 0], L[:, 1]); ok = (q[:, 0] > L[0, 0]) & (q[:, 0] < L[-1, 0]); i = np.nonzero((v[:-1] * v[1:] <= 0) & ok[1:])[0]
    return [P[k].round(2).tolist() for k in i[:2]]
P3 = lambda X: p330(X) + DEC3
L3 = [(0, 644), (155, 647), (309, 644), (433, 644), (505, 640)]; LH = [(370, 690), (450, 665), (500, 650), (600, 622), (700, 592), (780, 565), (850, 548), (900, 530), (950, 515), (1000, 500), (1050, 483), (1100, 468), (1200, 460), (1245, 455)]
print("limite clair/fonce : t980 x n330 | t980 x hls | modele")
for px in [(340, 630), (391, 633), (420, 636), (446, 638), (480, 640), (520, 643), (560, 643), (590, 642)]:
    A, B = ligne(px, P3, L3), ligne(px, ph3, LH); M = face_x = None
    for R in A[:1] + B[:1]:
        r = REL(np.array([R])); print(px, R, "d %.2f D %.2f" % (r[2][0], r[10][0]), "lim modele y %.2f" % lim_face(R[2]))
# pli entre bandeau et creux : t980 ? n330 : ligne sombre, hls : (400,745)(500,725)(600,700)(700,668)(750,645)(850,610)(1000,545)(1060,515)
for a in (-135, -132, -129, -127, -125, -122, -119.5):
    for y in (6.0, 7.0, 8.0): pass
