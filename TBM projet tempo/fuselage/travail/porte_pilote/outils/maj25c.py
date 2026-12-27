import re
def ouvre(n): return open("blocs/" + n, encoding="utf-8").read()
def ferme(n, t): open("blocs/" + n, "w", encoding="utf-8", newline="\n").write(t)
def rem(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:100]); return t.replace(a, b)
# ---- 50 : paroi du haut et du pan oblique un peu plus vers la glace, pour couvrir l'encadrement interieur (vitrage), coin haut arriere aussi rond que lui
t = ouvre("50_relief.py")
t = rem(t, "[(46.0, .55, 2.12), (47.0, .55, 2.05), (48.0, .55, 1.93), (49.0, .55, 1.79), (50.4, .55, 1.58), (51.8, .545, 1.38), (53.2, .52, 1.20), (54.6, .476, 1.02)", "[(46.0, .46, 2.12), (47.0, .46, 2.05), (48.0, .465, 1.93), (49.0, .475, 1.79), (50.4, .485, 1.58), (51.8, .49, 1.38), (53.2, .485, 1.20), (54.6, .46, 1.02)")
t = rem(t, "(-.375, [(38.0, .50, 1.50), (40.4, .50, 1.60)])", "(-.375, [(38.0, .44, 1.50), (40.4, .44, 1.60)])")
t = rem(t, "(3.175, 2.0, 2.8)", "(3.40, 3.2, 2.8)")
t = rem(t, "(91.0, -.07), (94.5, .03)", "(91.0, -.06), (92.5, .02), (93.7, .05), (94.5, .06)")
ferme("50_relief.py", t)
# ---- 70 : voyant arriere, moulure du bord a pas adapte
t = ouvre("70_details.py")
t = rem(t, "rep_sur(f_haut, (17.86, 22.1, -145.33), (.82, .50, .27))", "rep_sur(f_haut, (18.85, 22.75, -146.435), (.64, .34, .69))")
t = rem(t, "decales de c vers la glace ; L : (coin, part de l'angle) ou (coin, None) pour le milieu du cote qui le suit", "decales de c vers la glace ; L : (coin, part de l'angle), ou (coin, 1 + part du cote qui le suit)")
t = rem(t, "if k[m] == z: O_[m] = coin(m, j, g) if g is not None else (coin(m, j, 1.0) + coin(m, (j + 1) % 5, 0.0)) / 2", "if k[m] == z: O_[m] = coin(m, j, g) if g <= 1 else coin(m, j, 1.0) * (2 - g) + coin(m, (j + 1) % 5, 0.0) * (g - 1)")
i0 = t.index("    G = []; C_ = [(j, g) for j, n in enumerate((6, 7, 10, 7, 8))"); i1 = t.index("    for u, c in ((-.17, -.03), (-.13, .012)")
t = t[:i0] + '''    def tour(C_):
        dl = np.full(len(C_), -1.0)
        for _ in range(3): dl = REL(K.point(bord5(C_, dl, dl, 0.0), dl - .1))[12]
        return K.point(bord5(C_, dl, dl, 0.0), dl), dl
    fi = [(j, g) for j in range(5) for g in np.linspace(0, 2, 61)[:-1]]; A = tour(fi)[0]; m = len(fi); A = np.r_[A, A[:1]]; I = [30 * i for i in range(11)]          # tour du bord libre : conges et cotes, en prenant des points jusqu'a suivre la ligne exacte a .011 in pres
    while True:
        t = np.interp(np.arange(m + 1), I, np.arange(len(I))); i = np.minimum(t.astype(int), len(I) - 2); a, b = A[np.array(I)[i]], A[np.array(I)[i + 1]]; e = b - a; g = np.clip(((A - a) * e).sum(1) / np.maximum((e * e).sum(1), 1e-9), 0, 1); r = np.linalg.norm(A - a - g[:, None] * e, axis=1); k = int(r.argmax())
        if r[k] < .011: break
        I = sorted(I + [k])
    G = []; C_ = [fi[i] for i in I[:-1]]; dl = tour(C_)[1]
''' + t[i1:]
ferme("70_details.py", t); print("ok")
