import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(ICI, "trous.py"), encoding="utf-8").read().split("YEUX = dict(")[0].replace("for a in A[1:])", "for a in A[1:] if '=' in a)"); exec(compile(src, "trous", "exec"))
# rayons : pour chaque oeil et chaque boite de la peau (x0,x1,y0,y1,a0,a1), dit les pieces qui bordent le trou et ou passe le rayon
for r in A[1:]:
    if "=" in r: continue
    o, b = r.split(":"); o = np.array([float(x) for x in o.split(",")]); b = np.array([float(x) for x in b.split(",")]).reshape(3, 2); print("OEIL", o, "BOITE", b.tolist()); L = {}
    G = [np.linspace(*q, max(2, int(abs(q[1] - q[0]) / .12) + 1)) for q in b]; ax = int(np.argmin(np.abs(b[:, 1] - b[:, 0]))); pts = np.array(np.meshgrid(*[g if i != ax else [b[ax].mean()] for i, g in enumerate(G)])).reshape(3, -1).T; res = []
    for p in pts:
        d = Vector(p - o).normalized(); P = Vector(o); r_ = B.ray_cast(P, d, 400); t = 0; tv = []
        while r_[0] is not None and r_[1].dot(d) > 1e-4 and t < 12: t += 1; tv.append((nom[r_[2]][:24], mat[r_[2]], tuple(round(x, 2) for x in r_[0]))); r_ = B.ray_cast(r_[0] + d * .003, d, 400)
        if r_[0] is None: continue
        L[(nom[r_[2]], mat[r_[2]])] = L.get((nom[r_[2]], mat[r_[2]]), 0) + 1
        if mat[r_[2]].startswith("primaire"): res.append((r_[0], d, tv))
    print("  touche", sorted(L.items(), key=lambda q: -q[1])[:8], "vus", len(res))
    for z, d, tv in res[:: max(1, len(res) // 3)]:
        print('   TRAVERSE', tv)
        s = "   peau %6.2f %6.2f %7.2f :" % tuple(z)
        for t in (.25, .5, 1, 1.5, 2, 3, 4): c = z - d * t; q = B.find_nearest(c); u = [nom[k] for k in (q[2],)]; s += " | -%.2f (%.1f %.1f %.1f) %s %.2f" % (t, *c, u[0][:16], q[3])
        print(s)
