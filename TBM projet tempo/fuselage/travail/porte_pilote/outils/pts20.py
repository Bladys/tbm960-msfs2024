import io, contextlib, sys
with contextlib.redirect_stdout(io.StringIO()): from pts19 import *
def courbe(n, px980, L330):
    """point du rayon t980 dont la projection n330 tombe sur la ligne L330"""
    o, d = ray2("980", px980); t = np.arange(55, 110, .02); P = o + t[:, None] * d; q = N3.p330(P); L = np.array(L330, float); a, b = L[:-1], L[1:]; D = b - a
    u = np.clip(((q[:, None] - a) * D).sum(2) / (D ** 2).sum(1), 0, 1); e = np.linalg.norm(q[:, None] - (a + u[..., None] * D), axis=2).min(1); i = e.argmin(); print("%-30s H (%.2f %.2f %.2f) %s ecart %.1f px  n330 %s" % (n, *P[i], info(P[i]), e[i], q[i].round(0))); return P[i]
AVP = [(547, 955), (555, 990), (560, 1040), (567, 1090), (577, 1140), (585, 1190), (592, 1240), (597, 1290), (597, 1340), (590, 1380), (570, 1415), (545, 1435), (520, 1445), (470, 1460), (350, 1477), (272, 1487)]
print("bord avant et bas du panneau avant")
for p in ((613, 860), (616, 900), (617.5, 930), (619, 960), (620, 985), (620, 1000), (616.5, 1015), (613, 1035), (608, 1048), (602, 1060)): courbe("t980 %s" % (p,), p, AVP)
FP = [(143, 1023), (150, 1040), (152, 1140), (162, 1240), (177, 1340), (200, 1440), (214, 1500), (180, 1508), (150, 1518), (100, 1512), (50, 1495), (0, 1475)]
print("bord avant de la face principale")
for p in ((599.5, 1063), (601, 1080), (603, 1100), (605, 1112), (598, 1122)): courbe("t980 %s" % (p,), p, FP)
print("renfoncement, plaque, vis")
for n, a, b in (("plaque bout bas av", (599, 888), (487, 1108)), ("plaque bout haut av", (597, 852), (470, 1055)), ("vis claire", (603, 845), (504, 1055)), ("levre basse av", (596, 902), (492, 1145)), ("levre basse av2", (590, 910), (480, 1155))): montre(n, _980=a, _330=b)
