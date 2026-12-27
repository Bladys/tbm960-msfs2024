import sys
src = open(sys.argv[sys.argv.index("--") + 1 + 3], encoding="utf-8").read().split("# lieu de repos")[0]; exec(src)
print("fin", fin.min(0).round(2), fin.max(0).round(2), "S", len(S), "tri", len(tr), tr.max(), len(fin))
for x, a in ((18.0, -69.5), (19.4, -70.9)):
    for y in (4.9, 4.6, 4.4, 4.3, 4.2, 4.0, 3.5, 3.0, 2.7, 2.6):
        c = np.array([x, y, a]); print(x, a, y, "libre", libre(c), len(BVHTree.FromPolygons((fin + c).tolist(), [tuple(int(i) for i in t) for t in tr]).overlap(T)), "proche", proche(fin + c))
for x, a in ((18.0, -69.5), (19.4, -70.9), (19.0, -61.5)):
    y = 9.0; L = []
    while True:
        r = T.ray_cast(Vector((x, y, a)), Vector((0, -1, 0)), 20)
        if r[0] is None: break
        L.append((round(r[0][1], 2), str(N[r[2]]))); y = r[0][1] - .001
    print("surfaces sous", x, a, L)
