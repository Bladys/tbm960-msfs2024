from vraie import *
q = np.load("cam_n961_tout.npy"); S = Scene(["FUSELAGE", "CAPOT", "AILE_DROITE"], FERME, livree=None, q=64)
def proj(X):
    a, r, h = base(q); e = np.atleast_2d(X) - q[:3]; z = e @ a; u, v = (e @ r) / z, (e @ h) / z; k = 1 + q[7] * (u * u + v * v) + q[8] * (u * u + v * v) ** 2; return np.c_[3000 + q[6] * u * k, 2000 - q[6] * v * k], z
def point(X, Y):
    u, v = defait(np.array([(X - 3000) / q[6]]), np.array([-(Y - 2000) / q[6]]), q[7], q[8]); a, r, h = base(q); d = a + r * u[0] + h * v[0]; d /= np.linalg.norm(d); r2 = r - d * (r @ d); r2 /= np.linalg.norm(r2); I, _, _, Z = S.lance(S.C == 0, camera(q[:3], d, r2, 1e-4), 3, 3); i = I[1, 1]; return (q[:3] + d * Z[1, 1]).round(3), (S.pieces[S.M[i]]["noeud"], S.pieces[S.M[i]]["mat"]) if i >= 0 else None
print("palette attendue x -4.42 :", proj((-4.42, .06, -3.31))[0].round(0))
for n, p in dict(palette_reelle_haut=(2425 - 0, 2190), palette=(2330, 2205), palette_b=(2325, 2235), grille_g=(1500 + (1340 - 906) * 800 / 900, 1700 + 415 * 450 / 506), grille_c=(1500 + (1390 - 906) * 800 / 900, 1700 + 418 * 450 / 506), grille_d=(1500 + (1438 - 906) * 800 / 900, 1700 + 432 * 450 / 506)).items(): print(n, np.round(p, 0), *point(*p))
