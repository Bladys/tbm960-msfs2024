"""ou.py : pour des pixels de la photo N330KT, point 3D de notre modele vu au meme endroit"""
from vraie import *
q = np.load("cam_kt3.npy"); S = Scene(["FUSELAGE", "CAPOT", "AILE_GAUCHE"], FERME, livree=None, q=64)
def point(X, Y):
    u, v = defait(np.array([(X - 3000) / q[6]]), np.array([-(Y - 2000) / q[6]]), q[7], q[8]); a, r, h = base(q); d = a + r * u[0] + h * v[0]; d /= np.linalg.norm(d); r2 = r - d * (r @ d); r2 /= np.linalg.norm(r2); I, _, _, Z = S.lance(S.C == 0, camera(q[:3], d, r2, 1e-4), 3, 3); i = I[1, 1]; return (q[:3] + d * Z[1, 1]).round(3), (S.pieces[S.M[i]]["noeud"], S.pieces[S.M[i]]["mat"]) if i >= 0 else None
P = [tuple(map(float, a.split(","))) for a in sys.argv[1:]]
for p in P: print(p, *point(*p))
