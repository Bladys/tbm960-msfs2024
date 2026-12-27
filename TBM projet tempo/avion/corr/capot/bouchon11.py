import sys
A_ = sys.argv[sys.argv.index("--") + 1:]; src = open(A_[3], encoding="utf-8").read().split("# lieu de repos")[0]; exec(src)
tr_ = [tuple(int(i) for i in t) for t in tr]
def libre(c, P=fin): return not BVHTree.FromPolygons((P + c).tolist(), tr_).overlap(T)
D = np.array(AR.D_BOUCHON); D = D / np.linalg.norm(D); l_ = AR.lisse
def tourne(i):
    t = np.radians(AR.TOUR_BOUCHON) * l_(*AR.VISSE, i); K_ = np.array(((0, -D[2], D[1]), (D[2], 0, -D[0]), (-D[1], D[0], 0))); return np.eye(3) + np.sin(t) * K_ + (1 - np.cos(t)) * K_ @ K_
cf = np.array((21.519, 2.502, -62.576)) + .015 * np.array((.707, .3, -.707)); V1, V2, v3, v4 = (np.array(v) for v in ((.388, .739, -.388), (-1.23, .46, -.85), (.66, 7.71, -.03), (26.69, -5.81, -4.88)))
v5 = np.round(cf - t0 - V1 - V2 - v3 - v4, 3); C = [(V1, (28, 40)), (V2, (34, 50)), (v3, (42, 56)), (v4, (50, 84)), (v5, (67, 99))]; print("CHEMIN_BOUCHON =", [(tuple(np.round(v, 3).tolist()), w) for v, w in C])
rot0 = (Q - t0) @ np.linalg.inv(tourne(0)).T; ko = []; pire = (9,)
for i in np.arange(0, 100.01, .5):
    c = t0 + sum(v * l_(*w, i) for v, w in C); P = rot0 @ tourne(i).T
    if i == 100: print("ecart d'orientation finale", np.abs(P - fin).max().round(4))
    e = proche(P + c)
    if not libre(c, P): ko.append((float(i), e))
    if 50 <= i <= 88: pire = min(pire, (e[0], float(i), e[1]))
print("images en contact :", ko[:6], "...", len(ko), "; derniere", ko[-1:] ); print("jeu mini de 50 a 88 :", pire); print("fin : libre", libre(cf), "ecart", proche(fin + cf))
