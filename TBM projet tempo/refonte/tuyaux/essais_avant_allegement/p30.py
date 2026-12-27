import sys; sys.dont_write_bytecode = True
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/tuyaux/essais/p28.py", encoding="utf-8").read().split("print(len(T))")[0])
g = [i for i in range(len(N)) if T[i, :, 0].max() > 15 and T[i, :, 2].min() < 34 and T[i, :, 2].max() > 24 and T[i, :, 1].max() > -3 and T[i, :, 1].min() < 8]; T, N = T[g], N[g]; print(len(T))
S_ = np.arange(26, 33.01, .5); print("s     " + " ".join("%5.1f" % s for s in S_))
for y in np.arange(6, -1.01, -.5):
    L = []
    for s in S_:
        h = rayon(np.array([18.0, y, s]), np.array([1.0, 0, 0])); L.append("%5.2f" % (18 + h[0][0]) if h else "  -- ")
    print("%5.1f " % y + " ".join(L))
print("dehors vers dedans")
for y in np.arange(6, -1.01, -.5):
    L = []
    for s in S_:
        h = rayon(np.array([30.0, y, s]), np.array([-1.0, 0, 0])); L.append("%5.2f" % (30 - h[0][0]) if h else "  -- ")
    print("%5.1f " % y + " ".join(L))
for q in ((30.0, 2.5, 29.75), (30.0, 3.0, 30.0), (30.0, 2.0, 29.5)): print(q, rayon(np.array(q), np.array([-1.0, 0, 0])))
