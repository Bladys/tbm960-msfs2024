import sys, os
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path[:0] = [CO, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
i = sys.argv.index("--"); piece = "SAUMON_WINGLET"
__file__ = os.path.join(CO, "perce.py"); src = open(__file__, encoding="utf-8").read(); src = src.split("tout = collections.Counter()")[0]; exec(compile(src, __file__, "exec"))
import cotes_aile as G
O, n = G.plan_bout("saumon"); n = np.asarray(n, float) / np.linalg.norm(n); O = np.asarray(O, float); e = .032
X = np.cross(n, [0, 1.0, 0]); X /= np.linalg.norm(X); Y = np.cross(n, X); Y = Y if Y[1] > 0 else -Y; X = np.cross(Y, n); M4 = np.eye(4); M4[:3, 0], M4[:3, 1], M4[:3, 2], M4[:3, 3] = X, Y, n, O + e * n; I = np.linalg.inv(M4); lo = lambda p: (I @ np.r_[p, 1])[:3]
o = bpy.data.objects["SAUMON_WINGLET"]; vv = np.array(V)[[j for t, nm in zip(F, N) if nm == "SAUMON_WINGLET" for j in t]]; vl = np.c_[vv, np.ones(len(vv))] @ I.T; s = vl[abs(vl[:, 0] + 17) < 1.2]; print("peau vers X=-17 : z<2.7 : Y", s[(s[:, 2] < 2.7) & (s[:, 2] > 0)][:, 1].min(), s[(s[:, 2] < 2.7) & (s[:, 2] > 0)][:, 1].max())
s = s[(s[:, 2] < 2.9) & (s[:, 2] > 0)]; b = s[s[:, 1] < 11]; h = s[s[:, 1] >= 11]; print("bas max", b[:, 1].max() if len(b) else None, "haut min", h[:, 1].min() if len(h) else None)
for nom, c0, d0, large, foc in L_:
    z = Vector(d0).normalized(); x = Vector((0, 1, 0)).cross(z); x = x.normalized() if x.length > 1e-4 else Vector((1, 0, 0)); y = z.cross(x); C = Vector(c0) + z * large * foc / 36; R = []
    for py in range(int(W * .75)):
        for px in range(W):
            u, w = (px + .5) / W - .5, (py + .5) / W - .375; d = (x * u * 36 / foc - y * w * 36 / foc - z).normalized(); h, nn, i, _ = T.ray_cast(C, d)
            if h is None or N[i] != piece or nn.dot(d) <= 0: continue
            a, b = lo(np.array(C)), lo(np.array(C) + np.array(d)); D = b - a; r = [(a + (x0 - a[0]) / D[0] * D) for x0 in (-17.0, -12.0, -9.0, -8.3)]; t = lo(np.array(h)); R.append(np.r_[r[0][1:], r[1][1:], r[2][1:], r[3][1:], t])
    R = np.array(R); print(nom, len(R)); print("X=-17 (Y, z)", R[:, :2].min(0), R[:, :2].max(0)); print("X=-12", R[:, 2:4].min(0), R[:, 2:4].max(0)); print("X=-9", R[:, 4:6].min(0), R[:, 4:6].max(0)); print("X=-8.3", R[:, 6:8].min(0), R[:, 6:8].max(0)); print("touche (X, Y, z)", R[:, 8:].min(0), R[:, 8:].max(0))
sys.stdout.flush(); os._exit(0)
