import io, contextlib, sys, time
with contextlib.redirect_stdout(io.StringIO()): from pts25 import *; from pts24 import plan
montre("voyant AV", _980=(528.5, 443.1), _330=(214, 281))
# bord de l'embrasure le long du pan oblique, dans n330 : profil (ligne) croise avec le t980 (bord noir de la glace / levre)
EM = [(60, 235), (100, 258), (160, 287), (200, 303), (240, 320), (300, 345), (340, 362), (385, 385), (400, 405), (406, 430), (406, 450)]
z = lambda x, y: (260 + x / 2.6, 20 + y / 2.6)
# silhouette exterieure de la crete dans t980 (pan oblique) : on cherche, pour chaque point, les (e, d) possibles
SI = [z(*p) for p in ((525, 452), (540, 500), (575, 590), (598, 640), (625, 708), (658, 785), (692, 855), (733, 945), (760, 1015), (785, 1085), (805, 1160), (818, 1235), (822, 1290))]
for p in SI:
    o, r = ray2("980", np.array(p, float)); t = np.arange(20, 160, .02); P = o + t[:, None] * r; R = REL(P); out = []
    for d in (-3.0, -3.3, -3.6, -3.9, -4.2): i = np.abs(R[2] - d).argmin(); out.append("d %.1f: s %.1f e %+.2f" % (d, s_ex(P[i]), R[3][i]))
    print(np.round(p, 0), " | ".join(out))
