from bouche2 import *
print("groupe 2 triangule :")
for r in suit("906", [(563, 1062), (590, 1090), (622, 1125), (655, 1165), (695, 1195), (735, 1224), (775, 1242)], "877", [(180, 1135), (190, 1152), (207, 1178), (225, 1203), (245, 1240), (265, 1265), (300, 1291), (325, 1300)], 14): print([round(float(q), 2) for q in r[:4]], [round(float(q)) for q in r[4:8]], r[8])
print("groupe 1 avant le collier :")
for r in suit("906", [(610, 1028), (635, 1050), (660, 1075), (690, 1098), (714, 1120)], "877", [(205, 1118), (225, 1138), (248, 1156), (262, 1176), (272, 1188)], 10): print([round(float(q), 2) for q in r[:4]], [round(float(q)) for q in r[4:8]], r[8])
print("boite derriere la gaine rouge : 906 (540,1030)", [croise("906", 540, 1030, "s", s).round(2).tolist() for s in (36.0, 36.9)], "877 (172,1122)", [croise("877", 172, 1122, "s", s).round(2).tolist() for s in (36.0, 36.9)])
for th in (-15, -18, -21, -24): q = PB._arc(th)[0]; print("arceau", th, S(q))
G = [V(12.0, -9.6, 34.3), V(13.35, -7.6, 34.9), V(13.75, -5.4, 36.0), V(14.15, -3.0, 38.7), V(14.75, -.9, 41.9)]; print("gaine rouge 906", np.array(png("906", G)).round().tolist(), "877", np.array(png("877", G)).round().tolist())
