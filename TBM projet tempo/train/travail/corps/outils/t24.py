import numpy as np, rayons as R
def cyl(u, w, r=1.835):
    C, d = R.rayon("R", u, w); a = d[0] ** 2 + d[2] ** 2; b = 2 * (C[0] * d[0] + C[2] * d[2]); c = C[0] ** 2 + C[2] ** 2 - r * r; D = b * b - 4 * a * c
    if D < 0: return None
    p = C + d * (-b - D ** .5) / (2 * a); return p.round(2).tolist(), round(float(np.degrees(np.arctan2(p[0], -p[2]))), 1)
print("oeil", R.CAMS["R"][1])
for n, L in dict(haute=[(355, 306), (474, 340), (415, 543), (288, 507)], haute_int=[(368, 316), (455, 342), (402, 532), (303, 500)], basse=[(671, 410), (836, 458), (795, 632), (618, 583)], basse_int=[(690, 418), (831, 460), (792, 628), (634, 583)], jaune=[(806, 452), (768, 618)], trait1=[(733, 430), (697, 598)], eclat=[(1100, 612)]).items(): print(n, [cyl(*q) for q in L])
for z in (-2.3, -2.6, -2.9, -3.2): print("valve z", z, [R.sur_z("R", u, w, z).round(2).tolist() for u, w in ((1100, 612), (1118, 606), (1130, 610), (1142, 628), (1156, 632), (1118, 632), (1125, 632))])
