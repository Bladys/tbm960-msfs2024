"""ecart vertical en mm entre le bord bas des carenages construits et le bord bas releve sur F-HAHF, meme camera"""
import sys, io, contextlib; D = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/mecavolet/"; sys.path.insert(0, D)
src = open(D + "camera3.py", encoding="utf-8").read().split("def ramene")[0]; sys.argv = ["x", sys.argv[1]] if len(sys.argv) > 1 else ["x"]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
tout = []
for k in "ECI":
    for nom, M in (("mobile", MOB), ("fixe", FIX)):
        n = "CARENAGE_%s_%s" % (nom.upper(), k); W = proj(p, H(k, Z[n])); T = Z[n + "__t"]; e = []
        for u, v in M[k]:
            b = -1e9
            for t in T:
                q = W[t]
                for a, c in ((0, 1), (1, 2), (2, 0)):
                    x0, x1 = q[a][0], q[c][0]
                    if (x0 - u) * (x1 - u) <= 0 and x0 != x1: b = max(b, q[a][1] + (q[c][1] - q[a][1]) * (u - x0) / (x1 - x0))
            if b > -1e8: e.append((v - b) / p[3])
        s = np.array(e); r = s[:-3] if nom == "mobile" else s; tout += list(r); print(k, nom, "bord bas, modele - photo (mm, + = modele plus haut) :", " ".join("%+.1f" % x for x in r), "| moyen %.1f, max %.1f" % (np.abs(r).mean(), np.abs(r).max()))
t = np.array(tout); print("tout : %d points, ecart absolu moyen %.1f mm, 90 %% sous %.1f mm, max %.1f mm (1 px = %.1f mm)" % (len(t), np.abs(t).mean(), np.quantile(np.abs(t), .9), np.abs(t).max(), 1 / p[3]))
