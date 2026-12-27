import sys; sys.dont_write_bytecode = True
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/tuyaux/essais/p28.py", encoding="utf-8").read().split("print(len(T))")[0])
g = [i for i in range(len(N)) if T[i, :, 0].max() > 15 and T[i, :, 2].min() < 34 and T[i, :, 2].max() > 24 and T[i, :, 1].max() > -3 and T[i, :, 1].min() < 8]; T, N = T[g], N[g]; print(len(T))
S_ = np.arange(28.5, 31.6, .25)
for t_, o, d in (("dehors", 30.0, -1.0), ("dedans", 18.0, 1.0)):
    print(t_, " ".join("%5.2f" % s for s in S_))
    for y in (2.9, 2.8, 2.7, 2.6, 2.55, 2.5, 2.45, 2.4, 2.3, 2.2, 2.1):
        L = []
        for s in S_:
            h = rayon(np.array([o, y, s]), np.array([d, 0, 0])); L.append("%5.2f" % (o + d * h[0][0]) if h else "  -- ")
        print("%5.2f " % y + " ".join(L))
