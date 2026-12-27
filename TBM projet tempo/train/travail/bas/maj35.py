p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:140]); s = s.replace(a, b)
i = s.index("def poche(c, M, fond, g, ch=.02, bas=.03, haut=.60):"); j = s.index("def coulee(L, nom,")
s = s[:i] + '''def poche(c, M, fond, g, ch=.02, bas=.03, haut=.60, pli=None):
    """Usinage d'une poche : contour c du plan XY de M, fond plat a z = fond, ouverte vers +z a travers la surface g = 0 ; pan coupe au pied, chanfrein du bord qui suit la surface.
    pli : (x, pente) : du cote des x plus petits, le fond remonte de pente (alors sans pan coupe au pied). Rend (Piece, champ)."""
    M = np.array(M, float); C = [tuple(q) for q in c]; C = C if aire(C) > 0 else C[::-1]; I = np.linalg.inv(M); bas = 0.0 if pli else bas
    if pli:                                                                                           # un sommet sur la ligne de pli a chaque passage
        D = []
        for a, b in zip(C, C[1:] + C[:1]):
            D.append(a)
            if (a[0] - pli[0]) * (b[0] - pli[0]) < -1e-9: t = (pli[0] - a[0]) / (b[0] - a[0]); D.append((pli[0], a[1] + t * (b[1] - a[1])))
        C = D
    n = len(C); pol = fd._polygone(C); sol = (lambda x: fond + pli[1] * np.maximum(pli[0] - x, 0)) if pli else (lambda x: fond + 0 * x); inc = 1 / math.hypot(1, pli[1]) if pli else 1.0; Z = fond + np.linspace(0, haut, 121)

    def leve(D, cible):                                                                               # hauteur ou la surface decalee de cible passe au-dessus de chaque point
        H = np.stack([g(np.c_[np.array(D), np.full(n, z)] @ M[:3, :3].T + M[:3, 3]) - cible for z in Z], 1); k = np.clip((H > 0).argmax(1), 1, len(Z) - 1); i = np.arange(n); a, b = H[i, k - 1], H[i, k]; return Z[k - 1] + (Z[k] - Z[k - 1]) * np.clip(-a / np.maximum(b - a, 1e-9), 0, 1)
    D, E = rentre(C, -ch), rentre(C, -3 * ch); z0 = sol(np.array(C)[:, 0]); z1 = np.maximum(leve(C, -ch), z0 + bas + .002); z2 = np.maximum(leve(D, 0.0), z1 + .002); z3 = np.maximum(leve(E, 2 * ch), z2 + .002); e = np.ones(n); zh = float(z3.max()) + .20
    R = ([(rentre(C, bas), z0)] if bas else []) + [(C, z0 + bas), (C, z1), (D, z2), (E, z3), (E, zh * e)]; m = len(R) - 1; V = np.vstack([np.c_[np.array(q), z] for q, z in R]); F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(m) for i in range(n)] + [tuple(m * n + i for i in range(n))]
    if pli:
        x = np.array(C)[:, 0] - pli[0]; F += [tuple(int(i) for i in np.nonzero(w)[0][::-1]) for w in (x > -1e-9, )]; q = np.nonzero(x < 1e-9)[0]; d = int(np.nonzero(np.diff(q) > 1)[0][0]) + 1 if (np.diff(q) > 1).any() else 0; F.append(tuple(int(i) for i in np.r_[q[d:], q[:d]][::-1]))
        q = np.nonzero(x > -1e-9)[0]; d = int(np.nonzero(np.diff(q) > 1)[0][0]) + 1 if (np.diff(q) > 1).any() else 0; F[-2] = tuple(int(i) for i in np.r_[q[d:], q[:d]][::-1])
    else: F.append(tuple(range(n))[::-1])

    def f(P):
        q = P @ I[:3, :3].T + I[:3, 3]; d, z = pol(q[:, :2]), q[:, 2]; u = (sol(q[:, 0]) - z) * inc; p = np.maximum(d, u); p = np.maximum(p, (d + bas + fond - z) * .7071) if bas else p; return np.maximum(np.minimum(p, np.maximum((d - ch - g(P)) * .7071, u)), z - zh)
    return Piece().ajoute(V, F, [[(0.0, 0.0)] * len(q) for q in F], "train_blanc").T(M), f


''' + s[j:]
# creux de l'ecrou arriere : exact
i = s.index("    x, y = BOULON_AR; c = [(.285 * math.cos(t) - x"); j = s.index("def croissant():")
s = s[:i] + "    return f\n\n\n" + s[j:]
r("    outils = [poche(c, np.eye(4), zf, g, .02, .045),", """    x, y = BOULON_AR; e = [(.285 * math.cos(t) - x, y + .285 * math.sin(t)) for t in np.radians(np.arange(-105, 91, 15))]; e = adouci(e + [(-x - .20, y + .272), (-x - .41, y + .03), (-x - .17, y - .245)], [0] * len(e) + [.09, .13, .09], 15)
    outils = [poche(e, repere(O, (0, 0, -1.0), (-1.0, 0, 0)), 1.24, g, .018, haut=.45, pli=(-x - .10, .71)),                             # logement de l'ecrou arriere : rond, ouvert en pente du cote du bras [P]
              poche(c, np.eye(4), zf, g, .02, .045),""")
r('4440)], "BAS_FOURCHE"', '4500)], "BAS_FOURCHE"'); r('zones=[(fond, "soute_blanc")], soin=[((.06, 8.92, -1.45), .50)], angle=72)', 'zones=[(fond, "soute_blanc")], angle=72)')
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
