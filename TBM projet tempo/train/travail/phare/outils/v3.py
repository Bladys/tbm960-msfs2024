# version 3 : optiques au pas lu (.080), puits coniques, vis, platine a part
f="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_phare.py"; t=open(f,encoding="utf-8").read()
def bloc(debut,fin,neuf):
    global t
    i=t.index(debut); j=t.index(fin,i); t=t[:i]+neuf+t[j:]
def rem(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
rem('''Z_FOND, Z_OPT, Z_DIODE = -.065, -.005, -.065       # dans ML : platine ; dessus des optiques, en saillie de 0,06 ; diodes au fond de leur trou [P : décalages apparents entre diode, hexagone et bord du trou]
''','''Z_FOND, Z_OPT, Z_DIODE = -.065, .005, -.054        # dans ML : platine ; dessus des optiques, en saillie de 0,07 ; diodes au fond de leur trou [P : décalages apparents entre diode, hexagone et bord du trou]
''')
bloc('def optique(k):','def platine():','''CRETES = (-.383, -.303, -.223, -.137, -.063, .017, .108, .177, .257, .337, .417)      # [P] filets clairs entre les cannelures : pas de 0,080 in, le même calage sur les huit optiques ; deux sont décalés de 0,01 pour encadrer le trou de la diode


def optique():
    """Une optique, centrée sur sa diode [P] : disque strié (R 0,495) rogné par un hexagone pointe en haut. Cannelures verticales sombres au pas de 0,08 in, séparées par des filets clairs qui
    s'évasent en dents vers le haut ; dans chaque cannelure, une facette grise le long du filet ; côtés du bas bordés d'un liseré clair ; diode au fond d'un trou rond.
    Les huit optiques ont les mêmes UV : l'atlas les empile, ce qui permet une texture fine."""
    s, d, e, R = .0135, .024, .018, .495; w = PAS_X / 2 - .0012; t = math.tan(math.radians(30)); Rc = w * 2 / math.sqrt(3); z, zh, zr, zb = Z_OPT, Z_OPT - .030, Z_OPT - .020, Z_FOND - .040; f, fm = z - d, z - .55 * d; X = (-w, *CRETES, w); n = len(X) - 1
    clair, vif, gris, sombre = "phare_optique", "teflon", "anodise_gris", "phare_fond"; p = Piece(); T4 = (.012, .1199, .1344, .0818); trou = lambda x: float(np.interp(x, X[4:8], T4)); disque = lambda x: math.sqrt(max(R * R - x * x, 0)); bord = lambda x: Rc - abs(x) * t
    bas = lambda x: -min(bord(x) - .017, disque(x)); haut = lambda x: min(.385, bord(x) - .045, disque(x) - .020); pied = lambda x: max(haut(x) - min(.06 + .9 * max(abs(x) - .08, 0), .25), bas(x) + .10)

    def face(C, fin, uv=lambda q: (5 + q[0], 5 + q[1])):                  # polygone en éventail depuis son premier point
        p.ajoute(C, [(0, i, i + 1) for i in range(1, len(C) - 1)], [[uv(C[j]) for j in (0, i, i + 1)] for i in range(1, len(C) - 1)], fin)

    for i in range(n):
        x0, x1 = X[i], X[i + 1]; xm = x0 + .42 * (x1 - x0); b0, b1 = bas(x0), bas(x1); coupe = 4 <= i <= 6; bb = lambda x: b0 + (b1 - b0) * (x - x0) / (x1 - x0) + e; y = trou if coupe else bas; h = lambda x: trou(x) + .002 if coupe else bb(x)
        # cannelure, ouverte en haut sur une pointe : contour G à fleur, fond F, arête M au fond
        xc = (x0 + x1) / 2; yc, a0, a1 = haut(xc), pied(x0), pied(x1); G = [(x0, y(x0), z), (x0, a0, z), (xc, yc, z), (x1, a1, z), (x1, y(x1), z)]; F = [(x0 + s, h(x0 + s), f), (x0 + s, a0 - .012, f), (xm, yc - .060, fm), (x1 - s, a1 - .012, f), (x1 - s, h(x1 - s), f)]; M = (xm, h(xm), fm)
        g = [(x0, -T4[3], z), (x0, T4[3], z)] if i == 7 else []; k = [(x1, T4[0], z), (x1, -T4[0], z)] if i == 3 else []
        face([F[0], G[0], *g, G[1], F[1]], vif); face([F[1], G[1], G[2], F[2]], clair); face([F[2], G[2], G[3], F[3]], clair); face([F[3], G[3], *k, G[4], F[4]], clair); face([F[4], G[4], G[0], F[0], M], clair); face([M, F[0], F[1], F[2]], gris); face([M, F[2], F[3], F[4]], sombre)
        if coupe:                                    # la même, reprise sous le trou de la diode
            t0, t1 = -trou(x0), -trou(x1); u = lambda x: -trou(x) - .002; A = [(x0, b0, z), (x0, t0, z), (x1, t1, z), (x1, b1, z)]; B = [(x0 + s, bb(x0 + s), f), (x0 + s, u(x0 + s), f), (x1 - s, u(x1 - s), f), (x1 - s, bb(x1 - s), f)]; M, N = (xm, bb(xm), fm), (xm, u(xm), fm)
            face([B[0], A[0], A[1], B[1]], vif); face([B[1], A[1], A[2], B[2], N], clair); face([B[2], A[2], A[3], B[3]], clair); face([B[3], A[3], A[0], B[0], M], clair); face([M, B[0], B[1], N], gris); face([M, N, B[2], B[3]], sombre)
    # dents claires au-dessus des pointes, inclinées vers le ciel ; limite haute : le disque, rogné par l'hexagone
    c = disque(w); r3 = math.sqrt(3) / 2; A, B, m1 = (w * .5 + c * r3, w * r3 - c * .5), (w * .5 - c * r3, w * r3 + c * .5), (R * r3, R * .5); C = [(*q, z) for i in range(n) for q in ((X[i], pied(X[i])), ((X[i] + X[i + 1]) / 2, haut((X[i] + X[i + 1]) / 2)))]
    C += [(w, pied(w), z)] + [(*q, zh) for q in ((w, c), m1, A, B, (0, R), (-B[0], B[1]), (-A[0], A[1]), (-m1[0], m1[1]), (-w, c))]; T = tessellate_polygon([[Vector((q[0], q[1], 0)) for q in C]]); p.ajoute(C, T, [[(5 + C[j][0], 5 + C[j][1]) for j in q] for q in T], clair)
    # coins de l'hexagone hors du disque : matière lisse, de la couleur de la platine ; liseré clair des deux côtés du bas (arête abattue) ; flancs
    face([(0, Rc, zh), (*B, zh), (0, R, zh), (-B[0], B[1], zh)], PLATINE); face([(0, -Rc, zr), (X[5], bas(X[5]), z), (X[6], bas(X[6]), z)], vif); flanc = lambda o: (lambda q: (20 + o + (q[0] + q[1]) * .7, q[2]))
    for g, L in ((1, X[6:-1]), (-1, X[5:0:-1])):
        x1 = L[-1]; face([(g * w, Rc / 2, zh)] + [(g * q[0], q[1], zh) for q in ((w, c), m1, A)], PLATINE); face([(g * w, -Rc / 2, zr), (g * w, bas(w), z), (x1, bas(x1), z), (x1, -bord(x1), zr)], PLATINE)
        face([(0, -Rc, zr)] + [(x, bas(x), z) for x in L] + [(x1, -bord(x1), zr)], vif); face([(0, -Rc, zb), (0, -Rc, zr), (x1, -bord(x1), zr), (g * w, -Rc / 2, zr), (g * w, -Rc / 2, zb)], vif, flanc(0))
        face([(g * w, Rc / 2, zb), (g * w, Rc / 2, zh), (g * w, c, zh), (g * w, pied(w), z), (g * w, bas(w), z), (g * w, -Rc / 2, zr), (g * w, -Rc / 2, zb)], PLATINE, flanc(3)); face([(0, Rc, zb), (g * w, Rc / 2, zb), (g * w, Rc / 2, zh), (g * A[0], A[1], zh), (g * B[0], B[1], zh), (0, Rc, zh)], PLATINE, flanc(6))
    face([(Rc * math.sin(math.radians(60 * i)), Rc * math.cos(math.radians(60 * i)), zb) for i in range(6)], PLATINE, lambda q: (30 + q[0], q[1]))
    # trou de la diode : puits à huit pans caché sous une bague plate, fond clair, cuvette noire, puce jaune ; le fond reste juste au-dessus de la platine
    O = [(X[j], g * T4[j - 4]) for g, J in ((1, (7, 6, 5, 4)), (-1, (4, 5, 6, 7))) for j in J]; zp = Z_FOND + .003; face([(*q, zp) for q in O], vif)
    for j in range(8):
        a, b = O[j], O[(j + 1) % 8]; face([(*a, z), (*b, z), (*b, zp), (*a, zp)], sombre, lambda q: (40 + q[0] + q[1], q[2]))
    p = p + revolution([(zp - .004, .108), (z + .004, .106), (z + .003, .141), (z - .030, .160)], 14, clair, ferme=True, seuil=80, fins=[sombre] + [clair] * 3)
    return p + extrusion(cercle(0, 0, .056, 8), zp - .006, zp + .003, fin=sombre) + boite((-.037, .037), (-.035, .035), (zp - .005, Z_DIODE), fin="phare_diode")


def optiques():
    return somme([optique().T(tra(*vise(x, y, Z_DIODE), 0)) for x, y in OPTIQUES])


''')
bloc('def platine():','def lettres(','''def platine():
    """Platine grise des optiques : un seul volume fermé, avec ses quatre puits de vis borgnes, évasés vers l'avant, et le rebord qui porte la glace ; puis les quatre vis."""
    n = TOUR; f = PLATINE; R0 = 1.893; m = 18; ronds = [cercle(*vise(x, y, Z_FOND), R_LAMAGE, m) for x, y in LAMAGES]; e = extrusion(cercle(0, 0, R0, n), 0, 1, ronds, f); g = [i for i, a in enumerate(e.f) if all(x < n + 4 * m for x in a)]
    p = Piece(); v = e.v.copy(); v[:, 2] = Z_FOND; p.v = v; p.f = [e.f[i] for i in g]; p.uv = [e.uv[i] for i in g]; p.m = [f] * len(g); p = propre(p)
    p = p + revolution([(Z_FOND, R0), (.040, 1.905), (.042, 1.926), (-.395, 1.930), (-.395, 0)], n, f, fins=[f] * 3 + ["phare_corps"])
    for (x, y), q in zip(LAMAGES, ronds):                # puits : bord à R 0,25, fond à R 0,12, paroi un peu creuse
        o = np.array(vise(x, y, Z_FOND)); V = [(*(o + (np.array(a) - o) * k), z) for k, z in ((1, Z_FOND), (.80, -.170), (.50, Z_LAMAGE)) for a in q]; u = [2 * math.pi * i / m for i in range(m + 1)]; r = (.25, .39, .59)
        for j in (0, 1):
            p.ajoute(V, [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for i in range(m)], [[(60 + r[a] * math.cos(u[i + b]), r[a] * math.sin(u[i + b])) for a, b in ((j, 0), (j, 1), (j + 1, 1), (j + 1, 0))] for i in range(m)], f)
        p.ajoute(V[2 * m:], [tuple(range(m))], [[(70 + .125 * math.cos(u[i]), .125 * math.sin(u[i])) for i in range(m)]], f)
    # tête de vis : couronne plate et claire, empreinte creuse et sombre
    v = revolution([(-.022, 0), (-.022, .092), (.036, .094), (.040, .062), (.006, .054), (.006, 0)], 12, "inox_poli", seuil=50, fins=["visserie"] * 2 + ["inox_poli", "acier_phosphate", "gris_boitier"])
    return p + somme([v.T(tra(*vise(x, y, Z_LAMAGE + .04), Z_LAMAGE)) for x, y in ((-.455, 1.300), (.482, 1.294), (-.438, -1.447), (.485, -1.447))])


''')
rem('R_LAMAGE, Z_LAMAGE = .250, -.365                   # [P] profondeur 0,30 in, déduite du décalage apparent des vis au fond','R_LAMAGE, Z_LAMAGE = .250, -.365                   # [P] rayon au bord ; profondeur 0,30 in, déduite du décalage apparent des vis au fond')
# anneau et selle du berceau : moins de facettes, ils sont presque caches
rem('p = revolution([(-.640, 2.268), (-.655, 2.300), (-.640, 2.325), (-.365, 2.325), (-.360, 2.268)], 44, f, ferme=True, seuil=60)','p = revolution([(-.645, 2.268), (-.645, 2.325), (-.365, 2.325), (-.365, 2.268)], 40, f, ferme=True)')
rem('(-1.690, 1.985), (-.760, 2.020), (-.660, 2.130)], 236, 304, 10, f)','(-1.690, 1.985), (-.760, 2.020), (-.660, 2.130)], 236, 304, 7, f)')
rem('''    face = somme([platine(), vis_platine()] + [optique(k) for k in range(8)])
''','')
rem('''        dict(p=face.T(L), nom="PHARE_OPTIQUES", os_="JAMBE", libelle="Huit optiques à diodes en trois rangées, qui étalent la lumière pour le roulage et l'atterrissage", ref="[P] photo de face d'un TBM 960 de 2024", eclate=av(6.5), densite=1.4),
''','''        dict(p=platine().T(L), nom="PHARE_PLATINE", os_="JAMBE", libelle="Platine du phare, avec ses quatre vis au fond de leurs puits", ref="[P]", eclate=av(4.5), densite=1.3),
        dict(p=optiques().T(L), nom="PHARE_OPTIQUES", os_="JAMBE", libelle="Huit optiques à diodes en trois rangées, qui étalent la lumière pour le roulage et l'atterrissage", ref="[P] photo de face d'un TBM 960 de 2024", eclate=av(6.5), densite=4.0),
''')
open(f,"w",encoding="utf-8",newline="\n").write(t); print("ok")
