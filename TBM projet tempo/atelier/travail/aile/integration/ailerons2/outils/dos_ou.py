# rayons qui touchent le dos d'une piece : ou ils passent le plan du voile du bout d'aile (repere local de nervure()) ; <blend> piece=NOM etat=.. centre= dir= large= nom=
import sys, os
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path[:0] = [CO, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
i = sys.argv.index("--"); piece = [a[6:] for a in sys.argv[i + 1:] if a.startswith("piece=")][0]; sys.argv = [a for a in sys.argv if not a.startswith("piece=")]
__file__ = os.path.join(CO, "perce.py"); src = open(__file__, encoding="utf-8").read().split("tout = collections.Counter()")[0]; exec(compile(src, __file__, "exec"))
import cotes_aile as G
O, n = G.plan_bout("saumon"); n = np.asarray(n, float) / np.linalg.norm(n); O = np.asarray(O, float); X = np.cross(n, [0, 1.0, 0]); X /= np.linalg.norm(X); Y = np.cross(n, X); Y = Y if Y[1] > 0 else -Y; X = np.cross(Y, n); O = O + .032 * n
loc = lambda p: np.array([(p - O) @ X, (p - O) @ Y, (p - O) @ n])
for nom, c0, d0, large, foc in L_:
    z = Vector(d0).normalized(); x = Vector((0, 1, 0)).cross(z); x = x.normalized() if x.length > 1e-4 else Vector((1, 0, 0)); y = z.cross(x); C = Vector(c0) + z * large * foc / 36; R = []; tot = 0
    for py in range(int(W * .75)):
        for px in range(W):
            u, w = (px + .5) / W - .5, (py + .5) / W - .375; d = (x * u * 36 / foc - y * w * 36 / foc - z).normalized(); h, nn, k_, _ = T.ray_cast(C, d)
            if h is None or N[k_] != piece or nn.dot(d) <= 0: continue
            if len(R) % 4 == 0 and len(R) < 16:
                l = (h - C).length; D = {}
                for t in np.arange(max(0, l - 60), l - .05, .03):
                    q = C + d * float(t); r = T.find_nearest(q, .25)
                    if r[0] is not None and (N[r[2]] not in D or r[3] < D[N[r[2]]][0]): D[N[r[2]]] = (r[3], tuple(round(v, 2) for v in q))
                print("   passe pres de", sorted(((round(v[0], 3), k, v[1]) for k, v in D.items()))[:5])
            a, b = loc(np.array(C)), np.array([np.dot(d, X), np.dot(d, Y), np.dot(d, n)]); R.append(np.r_[a + (-16.65 - a[0]) / b[0] * b, h[:], a + (-8.35 - a[0]) / b[0] * b, a + (-4.95 - a[0]) / b[0] * b, loc(np.array(h))])
    print(nom, piece, len(R), "pixels de dos")
    if R:
        R = np.array(R); print("  au plan du voile (X local -16.65) : Y %.2f a %.2f, z %.2f a %.2f" % (R[:, 1].min(), R[:, 1].max(), R[:, 2].min(), R[:, 2].max()))
        for r in R[:: max(1, len(R) // 8)]: print("   Y %.2f z %.2f -> touche (%.2f, %.2f, %.2f) local (%.2f, %.2f, %.2f) ; a X -8.35 : Y %.2f z %.2f ; a X -4.95 : Y %.2f z %.2f" % (r[1], r[2], *r[3:6], *r[12:15], r[7], r[8], r[10], r[11]))
sys.stdout.flush(); os._exit(0)
