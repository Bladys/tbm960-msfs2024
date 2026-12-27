import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/cabine_parois/outils"); import sans_blender
import pieces_fus_cabine_parois as M; S, CA, T = M.S, M.CA, M.T
k = T.Carte(60); H = np.asarray(CA.ouverture(k, "cabine"), float); un = lambda q: np.asarray(q, float).reshape(-1)
gauche = [(19.9, -240.45, -240.05), (18.3, -240.30, -239.84), (16.4, -239.95, -239.35), (14.4, -239.52, -238.80), (12.9, -239.32, -238.42), (12.2, -239.30, -238.35), (11.0, -239.30, -238.35)]
Hh = np.concatenate([H + (np.roll(H, -1, 0) - H) * t for t in np.linspace(0, 1, 9)[:-1]])
for x, c, a0 in gauche:
    th = un(S.theta_x(np.array([x]), np.array([-240.0]))); P = np.asarray(S.point(th, np.array([-240.0]), -2.7)).reshape(-1, 3); u = un(k.de_theta(np.stack([th, np.array([-240.0])], 1)))[0] if hasattr(k, "de_theta") else 0
    m = np.abs(Hh[:, 0] - u) < .35; ar = Hh[m][:, 1].min() if m.any() else None
    print("peau x %.1f : reel x %.2f y %.2f ; u %.2f ; crete %.2f pied %.2f ; bord arriere de l'ouverture de porte a cet endroit %s" % (x, P[0, 0], P[0, 1], u, c, a0, "%.2f" % ar if ar else "aucun (au-dessus de la porte)"))
print("contour de porte : u %.2f a %.2f, a %.2f a %.2f" % (H[:, 0].min(), H[:, 0].max(), H[:, 1].min(), H[:, 1].max()))
q = M.coupelles()
for p, n in zip(q, ("coupelles", "embases")): v = p.v; print(n, len(v), "sommets,", len(p.f), "faces ; gauche", v[v[:, 0] > 0].min(0).round(2), v[v[:, 0] > 0].max(0).round(2), "droite", v[v[:, 0] < 0].min(0).round(2), v[v[:, 0] < 0].max(0).round(2))
