# ou sont les pixels vus de dos d'une piece : meme lancer de rayons que commun/perce.py ; arguments en plus : piece=NOM
import sys, os
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path[:0] = [CO, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
i = sys.argv.index("--"); piece = [a[6:] for a in sys.argv[i + 1:] if a.startswith("piece=")][0]; sys.argv = [a for a in sys.argv if not a.startswith("piece=")]
__file__ = os.path.join(CO, "perce.py"); src = open(__file__, encoding="utf-8").read(); src = src.split("tout = collections.Counter()")[0]; exec(compile(src, __file__, "exec"))
import cotes_aile as G
for nom, c0, d0, large, foc in L_:
    z = Vector(d0).normalized(); x = Vector((0, 1, 0)).cross(z); x = x.normalized() if x.length > 1e-4 else Vector((1, 0, 0)); y = z.cross(x); C = Vector(c0) + z * large * foc / 36; R = []
    for py in range(int(W * .75)):
        for px in range(W):
            u, w = (px + .5) / W - .5, (py + .5) / W - .375; d = (x * u * 36 / foc - y * w * 36 / foc - z).normalized(); h, nn, i, _ = T.ray_cast(C, d)
            if h is None or N[i] != piece or nn.dot(d) <= 0: continue
            R.append((px, py, *h, C, d))
    if not R: continue
    print(nom, len(R), "pixels de dos ; x", min(r[0] for r in R), max(r[0] for r in R), "y", min(r[1] for r in R), max(r[1] for r in R))
    if not R: continue
    for r in R[:: max(1, len(R) // 14)]:
        C, d = r[5], r[6]; O, n = G.plan_bout("saumon"); O, n = np.asarray(O, float), np.asarray(n, float); n = n / np.linalg.norm(n); t = ((O + .06 * n - np.array(C)) @ n) / (np.array(d) @ n); p = np.array(C) + t * np.array(d)
        print("pixel (%d, %d) touche (%.2f, %.2f, %.2f) ; coupe le plan du joint (+.06) en (%.2f, %.2f, %.2f), %.3f sous l'extrados, %.3f sur l'intrados" % (r[0], r[1], r[2], r[3], r[4], *p, float(G.y_haut(p[0], p[2])) - p[1], p[1] - float(G.y_bas(p[0], p[2]))))
sys.stdout.flush(); os._exit(0)
