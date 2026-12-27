from trc import *
np.set_printoptions(precision=2, suppress=True, linewidth=190)
c = cam("hegm"); print(CAMS["hegm"]["radome"], CAMS["hegm"]["tau"])
for x in (178, 180, 182, 183.9, 186):
    a = np.array([-133, -135, -137, -139, -141, -143, -145, -148, -151, -154.8, -158.0]); print("x", x); print(np.c_[a, proj(c, G.peau(np.full(len(a), x), a, "b"))].T)
M = np.array([(3400,1740),(3410,1790),(3420,1830),(3450,1870),(3500,1910),(3560,1933),(3640,1950),(3740,1965),(3850,1975),(3990,1978),(4130,1980),(4240,1988),(4335,2000)])
print("mastic"); print(np.c_[M, coupe(c, M, dans_aile, 60, 260)])
E = np.array([(3330,1730),(3415,1730),(3430,1640),(3470,1500),(3525,1380),(3555,1390),(3560,1310),(3590,1275)])
print("oreille"); print(np.c_[E, coupe(c, E, dans_aile, 60, 260)])
P = np.array([(4205,1921),(4260,1899),(4400,1879),(4700,1865),(5020,1870)]); print("plaque ronde"); print(np.c_[P, coupe(c, P, dans_aile, 60, 260)])
