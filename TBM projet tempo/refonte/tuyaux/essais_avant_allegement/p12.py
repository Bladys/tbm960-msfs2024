from flanc import *
for v in ("877", "906", "874", "854"):
    o = np.array(mire.oeil(v), float); print(v, "oeil (x, y, s)", np.round(o, 1))
    for y in (-.6, -3.2, -4.5):
        d = 22.68 - o[0]; print("   a y %.1f, s 59.3 : saillie d'un pouce -> glissement en hauteur %.2f, en longueur %.2f" % (y, (y - o[1]) / (o[0] - 22.68), (59.3 - o[2]) / (o[0] - 22.68)))
# fil d'acier et ferrure doree : rayons des deux vues, point le plus proche
def ligne(v, q): o, d = rayon(v, np.array(q, float)); return o, d
A = [(620, 930), (540, 925), (480, 960), (400, 1040), (360, 1100), (352, 1170), (355, 1250), (368, 1300)]; B = [(1080, 1100), (1100, 1160), (1120, 1225), (1135, 1265), (1160, 1340), (1190, 1400), (1220, 1435), (1250, 1465), (1275, 1472), (1300, 1455), (1315, 1400), (1325, 1330)]
def dense(P, n=60):
    P = np.array(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, L[-1], n); return np.c_[np.interp(t, L, P[:, 0]), np.interp(t, L, P[:, 1])]
a, b = dense(A), dense(B); Ra = [ligne("877", q) for q in a]; Rb = [ligne("906", q) for q in b]
D = np.zeros((60, 60)); X = np.zeros((60, 60, 3))
for i, (o, d) in enumerate(Ra):
    d = d / np.linalg.norm(d)
    for j, (o2, d2) in enumerate(Rb):
        d2 = d2 / np.linalg.norm(d2); n = np.cross(d, d2); w = o2 - o; D[i, j] = abs(w @ n) / np.linalg.norm(n); M = np.array([d, -d2]).T; t = np.linalg.lstsq(M, w, rcond=None)[0]; X[i, j] = (o + d * t[0] + o2 + d2 * t[1]) / 2
# appariement monotone (programmation dynamique)
C = D ** 2; S = np.full((60, 60), 1e9); S[0, 0] = C[0, 0]; pr = {}
S[0, :12] = C[0, :12]
for i in range(1, 60):
    for j in range(60):
        k = [(S[i - 1, q], (i - 1, q)) for q in range(max(0, j - 4), j + 1)]; m = min(k); S[i, j] = m[0] + C[i, j]; pr[(i, j)] = m[1]
j = int(np.argmin(S[-1])); i = 59; ch = [(i, j)]
while (i, j) in pr: i, j = pr[(i, j)]; ch.append((i, j))
ch = ch[::-1]
for i, j in ch[::5] + [ch[-1]]: print(i, j, "ecart %.2f" % D[i, j], np.round(X[i, j], 2), "(x, y, s)")
