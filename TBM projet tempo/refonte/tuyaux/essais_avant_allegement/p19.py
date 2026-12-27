import sys; sys.dont_write_bytecode = True
from atelier import *
sys.path.insert(0, MOI + "essais"); import neuf1 as N
C = {"877": [(471.5,1209.4),(469.4,1240.3),(460.9,1280.6),(440.3,1314.7),(414.7,1340.9),(391.2,1367.4),(367,1394.4),(346.8,1415.3),(318.8,1428.8),(287.9,1430.9),(258.5,1419.4),(234.7,1398.5)],
     "906": [(1111.7,1100),(1113.3,1173.3),(1099,1222.7),(1080,1256),(1052.3,1287.3),(1019,1319),(985.7,1350.7),(952,1379),(906,1397),(862,1395)],
     "874": [(769,1095),(759.7,1132),(743,1166.3),(719,1193),(692.3,1222.3),(662.3,1250.7),(640.3,1269.7),(609.7,1278),(572.3,1272.3),(544,1252.3)]}
def dist(q, L):
    L = np.array(L, float); b = 1e9
    for a, c in zip(L, L[1:]): u = c - a; t = np.clip((q - a) @ u / (u @ u), 0, 1); b = min(b, np.linalg.norm(a + t * u - q))
    return b
def en3d(v0, v1):
    print(v0, "->", v1)
    for q in C[v0]:
        o, d = rayon(v0, np.array(q, float)); r = []
        for x in np.arange(17.0, 23.0, .05): p = o + (x - o[0]) / d[0] * d; r.append((dist(pix(v1, p[None])[0][0], C[v1]), x, p))
        # minimum local le plus proche de x=20
        m = [r[i] for i in range(1, len(r) - 1) if r[i][0] <= r[i-1][0] and r[i][0] <= r[i+1][0] and r[i][0] < 6]; print("  ", q, [(round(float(e[0]), 1), e[2].round(2).tolist()) for e in m])
en3d("877", "906"); en3d("877", "874"); en3d("906", "877"); en3d("906", "874")
Q = N._q2(); L_ = lambda *p: N._l(Q, *p); V = N.V; _bas = N._bas
A = N.souple([L_(0, -4.85, 0), L_(0, -5.25, 0), V(18.86, -3.35, 50.94), V(19.14, -4.66, 50.76), V(19.92, -6.00, 49.98), V(20.27, -6.80, 49.17), V(20.22, -6.80, 48.25), _bas(47.2), _bas(46.6)], .12)
S = H2S(A); print("axe actuel", S[::6].round(2).tolist())
for v in C: print(v, "ecart en pixels de l'axe actuel a la photo :", [round(float(dist(pix(v, p[None])[0][0], C[v])), 1) for p in S[::5]])
print("--- a x donne : (y, s)")
def px(vue, q, x): o, d = rayon(vue, np.array(q, float)); k = (x - o[0]) / d[0]; p = o + k * d; return p[1:].round(2).tolist()
for x in (19.9, 20.2, 20.5):
    for v in C: print(x, v, [px(v, q, x) for q in C[v]])
