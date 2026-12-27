from lignes import *
B = CA["eb554"]
def plan(px, x): d = rayon(B, corrige(px))[0]; k = (x - B["pos"][0]) / d[0]; return B["pos"] + k * d
for x in (184.0, 185.0): print("boudin, point le plus en avant, plan x", x, plan((1633.5, 1238), x).round(2), "| a_ba", G.a_ba(x))
print("mastic (EBACE), y et a dans le plan x = 178 + s estime")
for q in [(1640,1250),(1660,1253),(1700,1258),(1750,1264),(1800,1269),(1850,1274),(1880,1277),(1886,1276.5)]:
    r = [plan(q, 178 + s) for s in (5, 3, 1)]; print("  ", q, " ".join("(%.2f %.2f)" % (p[1], p[2]) for p in r), "peau basse a x=178+s:", " ".join("%.2f" % G.y_bas(np.array([178. + s]), np.array([p[2]]))[0] for s, p in zip((5, 3, 1), r)))
print("bas du corps", [plan(q, 178.0).round(2)[1:].tolist() for q in [(1615,1318),(1660,1318),(1700,1316),(1750,1310),(1800,1299),(1840,1288),(1870,1280),(1885,1277)]])
print("fente", [plan(q, 182.).round(2)[1:].tolist() for q in [(1779,1269),(1777,1290),(1775,1305)]], "vis", plan((1786,1275.5), 181.5).round(2))
