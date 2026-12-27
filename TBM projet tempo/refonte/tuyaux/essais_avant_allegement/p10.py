from atelier import *
import pieces_alentour as PA0
old = {}
M, o, d = PA0._cable_vanne_carree(); av = lambda p: tuple(np.round([p[0], p[1], -3.85 - p[2]], 2)); sens = lambda v: tuple(np.round([v[0], v[1], -v[2]], 3))
print("AVANT vanne carree : depart", av((M @ np.array([*(o + d * .8), 1]))[:3]), "sens (x, y, s)", sens(M[:3, :3] @ d)); N = PA0._repere_connecteur(); print("AVANT actionneur : fin de gaine", av((N @ np.array([0, 0, 3.06, 1]))[:3]), "sens", sens(N[:3, 2]))
import neuf1, neuf2
M, o, d = neuf2._cable_vanne_carree()
for k in (.8, 1.2, 1.7): print("APRES vanne carree : a", k, av((M @ np.array([*(o + d * k), 1]))[:3]), "sens", sens(M[:3, :3] @ d))
N = neuf2._repere_connecteur()
for z in (2.4, 3.06, 3.75): print("APRES actionneur : a", z, av((N @ np.array([0, 0, z, 1]))[:3]), "sens", sens(N[:3, 2]))
