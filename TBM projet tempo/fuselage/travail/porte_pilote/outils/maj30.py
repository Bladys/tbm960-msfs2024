def ouvre(n): return open("blocs/" + n, encoding="utf-8").read()
def ferme(n, t): open("blocs/" + n, "w", encoding="utf-8", newline="\n").write(t)
def rem(t, a, b, n=1):
    assert t.count(a) == n, (t.count(a), a[:100]); return t.replace(a, b)
t = ouvre("35_charnieres.py")
t = rem(t, "        c, zf, an = ens; I = B @", '''        nz = [(r * math.cos(v * RAD), r * math.sin(v * RAD)) for v, r in ((111, .545), (117, .556), (128, .535), (142, .515), (158, .503), (177, .50), (197, .50))] if nom == "HAUTE" else [(-.68, .789), (-.7245, .781)] + [(-.72 + .247 * math.cos(v * RAD), .535 + .247 * math.sin(v * RAD)) for v in (108, 126, 144, 162, 180)] + [(-.952, .39)]
        tg = np.gradient(np.array(nz), axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); br = br + X.lisse(extrusion(nz + [tuple(q + .03 * np.array([-v[1], v[0]])) for q, v in zip(np.array(nz), tg)][::-1], -.465, .465, fin="fuselage_ext"), 50).T(B)          # bout arrondi, peint comme l'avion, qui plonge dans la poche [M] n330kt (kt_pilote)
        c, zf, an = ens; I = B @''')
t = rem(t, "(p0 - .04, -.70), (-1.0, -1.10), (-.10, -1.10), (.45, -.62)", "(p0 - .04, -.80), (-1.0, -1.22), (-.10, -1.22), (.45, -.62)")
t = rem(t, "        tr += [(a, y) for y, a in TR.CHARNIERES[nom][3]]\n", '''        sg = 1 if nom == "HAUTE" else -1; S_ = []                                              # bossage de l'axe : son logement bombe la tole, au-dessus du bras du haut, au-dessous du bras du bas [M] n330kt (kt_pilote)
        for y, k_ in ((.61, 1), (1.52, 1), (1.62, .85), (1.70, .55), (1.745, .15)):
            R_ = .469 + .058 * k_; b_ = math.sqrt(R_ * R_ - .469 ** 2); S_.append([(M @ [x, sg * y, z_peau(M, x, sg * y) + e, 1])[:3] for x, e in [(b_ * u, math.sqrt(R_ * R_ - (b_ * u) ** 2) - .469 + .002) for u in (-1, -.55, 0, .55, 1)] + [(b_, -.02), (-b_, -.02)]])
        po = po + X.lisse(coque(np.array(S_)[::sg], "fuselage_ext"), 50)
        tr += [(a, y) for y, a in TR.CHARNIERES[nom][3]]
''')
ferme("35_charnieres.py", t)
t = ouvre("60_champs.py"); t = rem(t, "tri=(4600, 4700, 1650)", "tri=(4510, 4600, 1600)"); ferme("60_champs.py", t); print("ok")
