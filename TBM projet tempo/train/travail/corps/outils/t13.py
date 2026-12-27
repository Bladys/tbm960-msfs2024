from trace import *
V = Vue("28kemb", 5.0); Ph = Photo("28kemb")
c = V.px([(-.2, 21.9, 3.0)])[0] / 5
C, d = Ph.rayon(*c); print("oeil", C.round(1), "direction", d.round(3))
def silh(y, z, r):
    v = np.array([C[1] - y, C[2] - z]); L = np.linalg.norm(v); a0 = np.arctan2(v[0], v[1]); da = np.arccos(r / L); return [(y + r * np.sin(a), z + r * np.cos(a)) for a in (a0 + da, a0 - da)]
for r, k in ((.49, (0, 255, 60)), (.75, (255, 200, 0))):
    for y, z in silh(21.95, 2.55, r): print(r, round(y, 2), round(z, 2)); V.ligne([(-1.55, y, z), (.5, y, z)], k, 1, "r%.2f" % r)
for z in (1.82, 2.1): V.ligne([(-1.55, 22.6, z), (.4, 22.6, z)], (255, 0, 255), 1, "y22.6 z%.2f" % z)
b = (c[0] - 170, c[1] - 130, c[0] + 170, c[1] + 130); V.sauve(TR + "/travail/corps/ref/t_13.jpg", b)
# points lus dans la vue agrandie : ligne du rebord au-dessus de l'axe, haut et bas de l'axe
o = np.array([540.27 - 170, 613.137 - 130])
for n, (u, w) in dict(rebord=(400, 545), haut_noir=(400, 565), bas_noir=(400, 690), bas_axe=(300, 1088), bas_axe2=(180, 1085), haut_ombre=(400, 500)).items():
    p = o + np.array([u, w]) / 5; print(n, {"Z%.2f" % z: Ph.sur(*p, "Z", z).round(2).tolist() for z in (1.82, 2.06, 2.3, 2.55, 2.9)})
