p = "refonte/tuyaux/essais/neuf3.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
r("V(8.15, 9.72, 51.65), V(7.62, 10.18, 52.7), V(7.66, 10.58, 53.6)]", "V(8.15, 9.72, 51.65), V(7.55, 10.18, 52.7), V(7.66, 10.45, 53.2), V(7.90, 10.58, 53.85)]")
i = s.index("    r_ = r_ + _tour(*at(L - .05)"); j = s.index("\n", i); s = s[:i] + "    r_ = r_ + _collier_vis(*at(L - .62), R, .30, (-1, .3, 0))" + s[j:]
r("_manche(P, L - 1.95, L - .32, R + .005, \"jaune_vif\"", "_manche(P, L - 2.35, L - .85, R + .005, \"jaune_vif\"")
# alternateur : axe retrouve sur 865d, 874 et 906 (accord de 0,1 in), rayon .97, manchon noir lisse au bout
i = s.index("    A = [V(15.65, -4.0, 27.05)"); j = s.index("    # grosse gaine annelee grise")
s = s[:i] + '''    A = [V(15.65, -4.0, 27.05), V(15.9, -2.35, 27.55), V(16.5, .4, 28.85), V(16.5, 2.45, 31.0), V(15.45, 2.40, 33.2), V(14.52, 1.75, 35.2), V(13.95, 1.35, 37.2), V(13.6, 1.75, 38.9), V(13.35, 3.05, 41.4), V(13.3, 4.10, 44.2), V(13.45, 4.33, 46.5), V(13.5, 4.15, 48.5), V(13.5, 4.03, 50.0), V(13.45, 4.05, 51.4), V(13.4, 4.45, 52.9), V(13.35, 5.0, 54.0)]; X = souple(A, .2); a_ = float(longueur(X)[-1])
    g = g + _annelee(X[longueur(X) < a_ - 2.0], .975, .36, .11, (1, .25, 0), zones=((5.5, 11.5), (a_ - 9.5, 999), (0, 999, 0))) + _embase(V(15.63, -4.25, 26.95), (0, 1, .35), .90, "alu_brut") + _collier_vis(*au_long(X, .42), .96, .32, (1, .2, .4))
    g = g + _coque(X[longueur(X) > a_ - 2.25], [(0, .86), (0, .99), (.03, 1.02), (.50, 1.02), (.62, .97), (1.55, .93), (-.02, .93), (-.0, .90)], 26, "gaine_noire", ang=10) + _collier_vis(*au_long(X, a_ - .35), .93, .32, (.8, .5, 0))
''' + s[j:]
# ventilation du caisson : montee relevee sur 906, elle entre en biais dans la premiere bouche
i = s.index("    B = [V(16.55, -13.05, 27.35)"); j = s.index("    # gaine basse a fil blanc")
s = s[:i] + '''    B = [V(16.55, -13.05, 27.35), V(15.4, -13.4, 29.3), V(14.4, -13.7, 34.0), V(14.2, -13.7, 40.0), V(14.6, -13.5, 46.0), V(15.7, -13.3, 49.4), V(17.4, -12.7, 51.4), V(19.0, -11.3, 52.35), V(19.8, -9.3, 52.8), V(19.95, -7.0, 53.42), V(19.95, -5.15, 54.12), V(19.95, -4.15, 54.62), V(19.95, -3.45, 55.15), V(19.95, -3.20, 55.60)]; X = souple(B, .2); lb = float(longueur(X)[-1])
    g = g + _annelee(X, .86, .33, .10, (1, .1, .35), zones=((lb - 11.5, 999), (lb - 17, 999, 0))) + _embase(V(16.82, -13.0, 27.2), (-.95, -.1, -.3), .82, "alu_brut") + _collier_vis(*au_long(X, lb - .30), .86, .30, (.9, .5, 0))
''' + s[j:]
# gaine a fil blanc : axe retrouve sur 874 et 906
i = s.index("    C = [V(16.62, -7.93, 35.7)"); j = s.index("    return r_, g, n_")
s = s[:i] + '''    C = [V(16.55, -7.75, 34.0), V(16.62, -7.80, 36.0), V(16.8, -7.72, 38.5), V(16.98, -7.50, 41.0), V(17.05, -7.22, 43.0), V(17.10, -6.95, 44.2), V(17.05, -6.60, 45.6), V(16.90, -6.25, 47.0), V(16.62, -5.98, 48.6), V(16.32, -5.80, 50.3), V(16.15, -5.45, 52.0), V(16.42, -4.86, 53.3), V(17.15, -4.44, 54.25), V(17.95, -4.40, 54.95), V(18.25, -4.45, 55.60)]; X = souple(C, .15); L = longueur(X); lc = float(L[-1]); d = _pres(X, V(17.09, -7.02, 43.9))
    g = g + _spirale(X[(L > d - .15) & (L < lc - .05)], .575, .32, .035, 14) + _coque(X[L < d + .2], [(.0, .30), (.0, .33), (d - 1.75, .335), (d - 1.55, .40), (d - .45, .59), (d - .35, .625), (d + .10, .635), (d + .12, .60), (d + .12, .50)], 20, "gaine_noire", ang=11)
    g = g + _collier_vis(*au_long(X, .55), .335, .26, (1, .3, 0)) + _collier_vis(*au_long(X, lc - .30), .60, .30, (-.4, 1, 0))
''' + s[j:]
r('crete="cable_blanc", lp=.42)', 'crete="cable_blanc", lp=.27)')
open(p, "w", encoding="utf-8", newline="\n").write(s)
p = "refonte/tuyaux/essais/neuf2.py"; s = open(p, encoding="utf-8").read()
i = s.index("    c = souple([a + d * 2.6"); j = s.index("    o, e = _ligne_basse(4.35)"); s = s[:i] + s[j:]
r("(-3.05, -.22)], .16)", "(-3.05, -.22)], .16)")
open(p, "w", encoding="utf-8", newline="\n").write(s)
