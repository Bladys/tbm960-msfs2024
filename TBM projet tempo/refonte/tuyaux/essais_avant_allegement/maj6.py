p = "refonte/tuyaux/essais/neuf1.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
r("trous=(), n=8, k=.115, ec=.31):", "trous=(), n=8, k=.115, ec=.31, jeu=.11):")
r("lui-meme decale de dec le long de la vis ; trous", "lui-meme decale de dec le long de la vis ; ec : longueur de l'ecrou, jeu : tige nue avant lui ; trous")
i = s.index("    y0 = dec + h; f = dec + bout;"); j = s.index("    return (q + nu.T(repere((xb, 0, 0), (0, 1, 0)))).T(repere(p, d, x))")
s = s[:i] + '''    y0 = dec + h + jeu; f = dec + bout; nu = revolution([(dec - h - .22, 0), (dec - h - .22, .13), (dec - h - .09, .13), (dec - h - .09, .07), (y0, .07), (y0, .16), (y0 + ec, .16), (y0 + .01 + ec, .195), (y0 + .08 + ec, .195), (y0 + .09 + ec, .15), (y0 + .09 + ec, 0)], n + 2, fin, seuil=40); v = y0 + ec + .08; m = max(v + .06, min(v + .28, f - .36))
    nu = nu + revolution([(v, 0), (v, .155), (m, .145), (m + .08, .11), (max(f - .20, m + .10), .105), (max(f - .17, m + .12), .07)], n, "manchon_rose", seuil=50) + revolution([(f - .22, 0), (f - .22, .072), (f - .03, .068), (f, .05), (f, 0)], n, fin, seuil=40)
''' + s[j:]
r("(.88, .44, .17), 1.57, dec=.35, b=.26, ec=.50)", "(.88, .44, .17), 1.90, dec=.02, b=.26, ec=.24, jeu=.80)")
r("(.93, .37, -.05), 1.22, dec=.20, b=.24, ec=.38)", "(.93, .37, -.05), 1.40, dec=.00, b=.24, ec=.24, jeu=.50)")
r("(.03, .97, .25), 1.42, dec=.64, h=.20, b=.36)", "(.03, .97, .25), 1.42, dec=.31, h=.20, b=.36)")
r("(.95, 0, -.30), 1.50, dec=.16, h=.245, b=.20, k=.14)", "(.95, 0, -.30), 1.36, dec=.18, h=.245, b=.20, k=.14)")
open(p, "w", encoding="utf-8", newline="\n").write(s); print("ecrit")
