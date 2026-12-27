# place commune des etiquettes TBM et 960 : centre C (a, y), pente, hauteur de lettre k et centre X_c des toiles, au mieux des deux photos TBM 960 ; puis (q, v) et pente de pose_logo pour chaque face
import sys; FD = sys.argv[sys.argv.index("--") + 1]; sys.path[:0] = [FD, FD + "/../commun"]
import numpy as np, math
import pieces_aile_saumon as S
G_ = dict(O=(-171.11, 15.33), U=(-.327, .302), V=(.171, .456), a=(13.64, -2.75), b=(22.67, -.53))
D_ = dict(O=(-178.75, 21.74), U=(.334, -.3075), V=(.48, .16), a=(13.7, -2.67), b=(22.85, -.5))
def mes(M, u, v): O, U, V = (np.array(M[k], float) for k in "OUV"); return O + u * U + v * V
# modele : le long du mot s (vu de gauche) = (-cos t, sin t) en (a, y), h = (sin t, cos t) ; lu de droite : -s ; point (X, z) en hauteurs de lettre, z au-dessus de la base du mot TBM
PTS = [(5.22, 0.0, "a", 1), (9.30 + .44, 1.0, "b", 1), (-.376, 0.0, None, 0)]
def modele(p, X, z, bas, sens):
    ca, cy, t, k, Xc, dy = p; s = np.array([-math.cos(t), math.sin(t)]); h = np.array([math.sin(t), math.cos(t)]); return np.array([ca, cy]) + sens * (X - Xc) * k * s + (z - .5 - bas * dy) * k * h
def ecarts(p):
    r = []
    for M, sens in ((G_, 1), (D_, -1)):
        for X, z, c, bas in PTS: r.append(modele(p, X, z, bas, sens) - (mes(M, *M[c]) if c else np.array(M["O"], float)))
    return np.array(r)
p = np.array([-174.54, 18.85, math.radians(42.65), .99, 4.59, 1.235])
for _ in range(30):      # Gauss-Newton, derivees par differences
    e = ecarts(p).ravel(); J = np.stack([(ecarts(p + d).ravel() - e) / 1e-5 for d in np.eye(6) * 1e-5], 1); p = p - np.linalg.lstsq(J, e, rcond=None)[0]
print("centre (a, y) %.2f %.2f  pente %.2f deg  hauteur de lettre %.3f in  centre des toiles X_c %.3f  ecart des lignes %.3f hauteurs" % (p[0], p[1], math.degrees(p[2]), p[3], p[4], p[5]))
for (n, c), e in zip([(n, c) for n in ("gauche", "droite") for c in ("9 bas gauche", "0 haut droit", "T bas gauche (suppose u = v = 0)")], ecarts(p)): print("  ecart %s %-34s da %.2f dy %.2f  distance %.2f in" % (n, c, *e, np.hypot(*e)))
# (q, v) des deux faces : point de la peau a la hauteur voulue
def cherche(v0, q0):
    x = np.array([q0, v0], float); f = lambda x: S.pt(np.array([x[0]]), np.array([x[1]]))[0][[2, 1]] - p[:2]
    for _ in range(60):
        e = f(x); J = np.stack([(f(x + d) - e) / 1e-4 for d in np.eye(2) * 1e-4], 1); x = x - .7 * np.linalg.solve(J, e)
    return x, f(x)
for face, q0, v0 in (("e", 261.48, 3.89), ("i", 261.5, -3.9)):
    x, r = cherche(v0, q0); pente = 42.0
    for _ in range(20):
        P, n, s = S.pose_logo(x[0], x[1], 9, 1, pente, face); a = math.degrees(math.atan2(s[1], -s[2])) if face == "e" else math.degrees(math.atan2(-s[1], s[2])); pente += math.degrees(p[2]) - a
    print("face", face, "(q, v) = %.2f, %.2f  reste %s  pente a donner %.2f  -> point %s normale %s  longueur vue de cote d'un pouce le long du mot %.4f" % (x[0], x[1], r.round(3).tolist(), pente, P.round(2).tolist(), n.round(3).tolist(), np.hypot(s[1], s[2])))
