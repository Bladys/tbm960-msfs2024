import bpy, sys, numpy as np, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avion", "src")); sys.dont_write_bytecode = True
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1]); IN = .0254
for nom in ("PORTE_G", "PORTE_D"):
    o = bpy.data.objects[nom]; me = o.data; X = np.array([v.co for v in me.vertices]) / IN; X = np.c_[X[:, 0], X[:, 2], -X[:, 1]]; s = -3.85 - X[:, 2]
    print(nom, len(X), "sommets", len(me.polygons), "faces ; s", s.min().round(2), s.max().round(2))
    import collections
    aretes = collections.Counter()
    for f in me.polygons:
        n = f.normal
        for a, b in zip(f.vertices, list(f.vertices)[1:] + [f.vertices[0]]): aretes[tuple(sorted((a, b)))] += 1
    lib = [a for a, k in aretes.items() if k == 1]; print("aretes libres", len(lib))
    # bord avant : sommets a moins de .3 in du joint avant, les plus exterieurs
    import pieces_capot as P
    c = 1 if nom.endswith("G") else -1
    av = [i for i in range(len(X)) if s[i] < 34.6]; Q = X[av]; r = np.hypot(Q[:, 0], Q[:, 1] + 5); a = np.degrees(np.arctan2(Q[:, 1] + 5, abs(Q[:, 0]))); k = np.argsort(a); print("bord avant : angle, rayon, s"); print([(round(float(a[i]), 1), round(float(r[i]), 2), round(float(-3.85 - Q[i, 2]), 2)) for i in k])
