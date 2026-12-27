import os
S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src/"
def change(f, L):
    t = open(S + f, encoding="utf-8").read()
    for a, b in L:
        assert t.count(a) == 1, (f, t.count(a), a[:90]); t = t.replace(a, b)
    open(S + f + ".neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(S + f + ".neuf", S + f); print(f, len(L), "changements")

change("bandeau.py", [
# --- fente et joues de la molette, collerettes
('ROUE = (X_(-2.28), V_(19.06), 10.8, 27.5, 15.9, -8.6 + ZG)      # u, v, fente, rayon, axe\n',
 'ROUE = (X_(-2.28), V_(19.06), 7.5, 27.5, 15.9, -8.6 + ZG)       # u, v, fente (l, h), rayon, axe\n'),
('def gmc(H=0):\n', '''COL_R, COL_H, COL_L = 9.75, 2.8, .8                    # collerette d'un bouton : rayon, hauteur, largeur (photos 01a, 01c, 04a, 04b)
COL_SPD, OUV_SPD = 11.75, 43.0                         # celle de SPD est ouverte en haut de +/- 43 degres : le bec de la couronne FMS / MAN y passe


def _bout(p, S, fin, debut):
    """Ferme le bout d'un bourrelet ouvert : section S (5 points, du pied dehors au pied dedans)."""
    S = np.asarray(S, float); o = p.ilot(); L = [(0, 1, 3, 4), (1, 2, 3)]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]; w = {i: (o + (0, 0, .4, .8, .8)[i], (0, 2.4, 2.8, 2.4, 0)[i]) for i in range(5)}
    if not debut: L = [tuple(reversed(f)) for f in L]
    p.ajoute(S, L, [[w[i] for i in f] for f in L], fin)


def collerette(p, u, v, r, H=0, ouvert=0.0):
    """Bourrelet brillant au pied d'un bouton. ouvert : demi-ouverture en haut, en degres."""
    F = "collerette"; h, l = COL_H, COL_L; pr = [(r, .02), (r, h - .4), (r - .4, h), (r - l, h - .4), (r - l, .3)] if not H else [(r, .02)] + [(r - .4 + .4 * math.cos(t), h - .4 + .4 * math.sin(t)) for t in np.linspace(0, math.pi, 13)] + [(r - l, .3)]
    if not ouvert: n = 160 if H else 40; p.mur([en3(rond(u, v, q, n), ZG + z) for q, z in pr], F); return
    n = 144 if H else 32; T = np.radians(np.linspace(90 + ouvert, 450 - ouvert, n + 1)); A = [np.stack([u + q * np.cos(T), v + q * np.sin(T), np.full(n + 1, ZG + z)], 1) for q, z in pr]; p.mur(A, F, boucle=False); S = [A[i] for i in ((0, 1, 2, 3, 4) if not H else (0, 1, 7, 13, 14))]; _bout(p, [a[0] for a in S], F, True); _bout(p, [a[-1] for a in S], F, False)


def joues(p, H=0):
    """Deux joues brillantes en croissant de part et d'autre de la molette : bord interieur droit, bord exterieur bombe."""
    u, v = ROUE[:2]; F = "collerette"; n = 64 if H else 14; b = 13.3
    for s in (1, -1):
        y = np.linspace(-b, b, n + 1); y = y if s > 0 else y[::-1]; k = 1 - (y / b) ** 2; w = .5 + 2.15 * k; h = .45 + 1.05 * k; x0 = 3.42
        pr = [(w, 0 * h + .02), (w - .12 - .10 * k, .62 * h), (.52 * w, h), (0 * w, .80 * h), (0 * w, 0 * h - .8)] if not H else [(w, 0 * h + .02)] + [(w * (.52 + .48 * math.cos(t) ** .7), h * math.sin(t) ** .8) for t in np.linspace(.35, math.pi / 2, 7)] + [(w * .52 * (1 - t), h * (1 - .20 * t * t)) for t in np.linspace(0, 1, 6)[1:]] + [(0 * w, 0 * h - .8)]
        A = [np.stack([u + s * (x0 + a), v + y, ZG + z], 1) for a, z in pr]; p.mur(A, F, boucle=False)
        for i, deb in ((0, True), (-1, False)):
            S = [a[i] for a in ([A[0], A[1], A[2], A[3], A[4]] if not H else [A[0], A[3], A[7], A[12], A[13]])]; _bout(p, S, F, deb)


def anneaux_lum():
    """Jour lumineux au pied des boutons et a droite de la molette (photo de nuit 04e) : noir de jour, blanc la nuit avec l'eclairage du poste."""
    p = Piece(); uv = [(.5, .5)] * 4
    for c, (x, y, D, h) in BOUTONS.items():
        u, v = X_(x), V_(y); spd = c == "CEN_025"; a, b, z, n = (9.4, 10.93, .75, 48) if spd else (8.02, 8.93, 1.7, 40); A, B = rond(u, v, b, n), rond(u, v, a, n); V = np.vstack([en3(A, ZG + z), en3(B, ZG + z)]); p.ajoute(V, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], [uv] * n, "CKP_VOYANTS")
    u, v = ROUE[:2]; y = np.linspace(-9.8, 9.8, 13); V = np.vstack([np.stack([np.full(13, u + 3.40), v + y, np.full(13, ZG + .25)], 1), np.stack([np.full(13, u + 3.12), v + y, np.full(13, ZG + .25)], 1)]); return p.ajoute(V, [(i, i + 1, 14 + i, 13 + i) for i in range(12)], [uv] * 12, "CKP_VOYANTS")


def gmc(H=0):
'''),
('p.fond(b, za - 17.4, "fond_joint"); return p\n\n\ndef touche_gmc', '''p.fond(b, za - 17.4, "fond_joint")
    for c, (x, y, D, h_) in BOUTONS.items(): collerette(p, X_(x), V_(y), COL_SPD if c == "CEN_025" else COL_R, H, OUV_SPD if c == "CEN_025" else 0)
    joues(p, H); return p


def touche_gmc'''),
('b = cadre(u - 6.6, u + 6.6, v - 18, v + 18, .5, kt, dr=[v - 5, v + 5], ga=[v + 5, v - 5])', 'b = cadre(u - 4.6, u + 4.6, v - 18, v + 18, .5, kt, dr=[v - 5, v + 5], ga=[v + 5, v - 5])'),
])

t = open(S + "bandeau.py", encoding="utf-8").read(); a = t.index("def tete(n, prof, fin, H"); b = t.index("# ------------------------------------------------------------------ MD302 : plan officiel")
neuf = '''def _entaille(t, r, e, rho=4.2, k=3):
    """Rayon a l'angle t d'un cylindre de rayon r entame par k gouges de rayon rho dont le fond est a e de l'axe."""
    d = (t - math.pi / 2 + math.pi / k) % (2 * math.pi / k) - math.pi / k; c = e + rho; s = c * math.sin(d)
    if abs(s) >= rho or math.cos(d) <= 0: return r
    return min(r, max(c * math.cos(d) - math.sqrt(rho * rho - s * s), .5))


def bouton_gmc(code, H=0):
    """Boutons du GMC, 15 mm de haut, 15,9 mm au pied et 15 au bout (photos 01b, 01c). CRS lisses ; HDG a trois gouges en cuillere ; ALT SEL a dix petites cannelures. Le pied tourne dans la collerette fixe."""
    h = BOUTONS[code][3]; F = "bouton_gmc"; hdg, alt = code == "CEN_022", code == "CEN_024"; cote = lambda z: 7.95 - .45 * max(0.0, (z - 4.0) / (h - 4.8)); c = 1.0
    if not H: Z_ = [1.0] + ([4.2, 5.4, 7.4, 10.4] if hdg else [4.0]) + [h - .8]; q = [(cote(z), z, 0.0) for z in Z_] + [(6.75, h, .35)]
    else: Z_ = [1.0] + (list(np.linspace(4.0, h - c, 26)) if hdg else [3.2, 3.6, h - c] if alt else [4.0, h - c]); q = [(cote(z), z, 0.0) for z in Z_] + [(7.5 - c + c * math.cos(t), h - c + c * math.sin(t), .55 * (1 - math.cos(t))) for t in np.linspace(0, math.pi / 2, 7)[1:]]
    if hdg: q += [(2.3, h + (.06 if H else .03), 0.0)]
    elif H: q += [(4.0, h + .08, 0.0), (1.6, h + .11, 0.0)]
    z0 = 4.3; fond = lambda z: 8.2 - 4.1 * math.sin(math.pi / 2 * min(1.0, max(0.0, (z - z0) / (h - z0))) ** .7)

    def ray(t, i, r):
        _, z, x = q[min(i, len(q) - 1)]
        if hdg and z > z0 and r > 3.0: return _entaille(t, r, fond(min(z, h)) - x)
        if alt and z > 3.3 and r > 5.0:
            d = ((t + math.pi / 10) % (math.pi / 5) - math.pi / 10) * 7.6; return r - (.62 * math.sqrt(max(0.0, 1 - (d / 1.2) ** 2)) if H else .62 * (abs(d) < .1))
        return r
    n = (180 if hdg else 240 if alt else 112) if H else (36 if hdg else 40 if alt else 32); return P.tour([(a, z) for a, z, _ in q], n, F, a0=math.pi / 2 * 0 if hdg or alt else None, rayon=ray)


H_COUR, H_SPD = 14.5, 29.0                             # hauteurs de la couronne et du bouton SPD au-dessus de la platine (photo 01b, de cote)


def spd_couronne(H=0):
    """Couronne FMS / MAN : embase plate de 18,4 mm avec un bec qui porte l'index, puis corps de 14,4 mm sur 14,5 de haut."""
    F = "bouton_gmc"; h = H_COUR; B = 11.9 - 9.2
    q = [(9.2, 1.0, 0), (9.2, 1.75, 1), (9.2, 2.3, 1), (8.85, 2.65, 1), (7.75, 2.65, 0), (7.25, 3.1, 0), (7.15, h - .8, 0), (6.45, h, 0), (5.45, h, 0), (5.45, 11.0, 0)] if not H else [(9.2, 1.0, 0), (9.2, 1.7, 1)] + [(9.2 - d, z, 1) for d, z in conge(0, 2.2, .45, 2.65, 5)] + [(7.95, 2.65, 0)] + [(7.95 - .7 * math.sin(t), 2.65 + .7 * (1 - math.cos(t)), 0) for t in np.linspace(0, math.pi / 2, 6)[1:]] + [(7.15, h - .9, 0)] + [(7.15 - d, z, 0) for d, z in conge(0, h - .9, .9, h, 6)][1:] + [(5.65, h, 0), (5.45, h - .2, 0), (5.45, 11.0, 0)]
    demi = lambda d: 1.0 if d < 2.35 else 0.0 if d > (3.0 if H else 2.6) else (3.0 - d) / .65

    def ray(t, i, r):
        a = abs((t - math.pi / 2 + math.pi) % (2 * math.pi) - math.pi)
        if not q[min(i, len(q) - 1)][2]: return r
        return r + B * (demi(a * 10.6) if H else (1.0 if a < math.radians(8) else 0.0))
    p = P.tour([(a, z) for a, z, _ in q], 48 if not H else 288, F, dessus=False, a0=0, rayon=ray); t = math.radians(ANGLE_SPD); R_ = np.eye(4); R_[:2, :2] = [[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]; return p.T(R_)      # livree sur FMS : l'index vise la gauche


ANGLE_SPD = 25.0                                       # de chaque cote du haut : FMS a gauche, MAN a droite


def spd_bouton(H=0):
    h = H_SPD; F = "bouton_gmc"; q = [(5.0, 12.7), (5.0, h - .8), (4.3, h)] if not H else [(5.0, 12.7), (5.0, h - 1.0)] + [(5.0 - d, z) for d, z in conge(0, h - 1.0, 1.0, h, 6)][1:] + [(2.4, h + .08)]; return P.tour(q, 28 if not H else 112, F)


def roue(H=0):
    """Molette DN / UP, autour de l'axe X local (l'axe passe par l'origine). Bande de 6,1 mm striee, avec une rainure tous les 4,5 mm (photo 04a) ; flancs droits."""
    r = ROUE[4]; w = 3.05; q = [(w, 5.0), (w, r - .35), (w - .35, r), (-w + .35, r), (-w, r - .35), (-w, 5.0)]; n = 48 if not H else 660; K = 22; N = 110
    V, F, U, M = [], [], [], []; A = np.linspace(0, 2 * np.pi, n, endpoint=False); g_ = lambda a: .13 * abs(math.cos(a * N / 2)) ** .7 + .42 * math.exp(-((((a + math.pi / K) % (2 * math.pi / K)) - math.pi / K) * r / .30) ** 2)
    for i_, (x, z) in enumerate(q):
        for a in A: d = g_(a) if H and i_ in (2, 3) else 0; V.append((x, (z - d) * math.sin(a), (z - d) * math.cos(a)))
    for i in range(5):
        for s in range(n):
            t = (s + 1) % n; g = (i * n + s, i * n + t, (i + 1) * n + t, (i + 1) * n + s); F.append(g); l0, l1 = s * 2 * math.pi * r / n, (s + 1) * 2 * math.pi * r / n; M.append("molette")
            if i in (0, 4): o = 100.0 + 50 * i; e = 1 if i else -1; U.append([(o + e * V[a][2], V[a][1]) for a in g])            # flancs : projetes de cote
            else: o = 40.0 + [0, 0, .5, 6.0][i]; e = [0, .5, 5.5, .5][i]; U.append([(o, l0), (o, l1), (o + e, l1), (o + e, l0)])
    return Piece().ajoute(V, F, U, M)


'''
t = t[:a] + neuf + t[b:]; open(S + "bandeau.py.neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(S + "bandeau.py.neuf", S + "bandeau.py"); print("boutons refaits")

change("bandeau.py", [
# --- vis du MD302 : vrai six pans dans la forme basse
('p.region([rond(x, y, 2.3, 12)], zp + 1.0, "vis_acier", 0, (p.ilot(), 0)); continue', 'hx = rond(x, y, 1.35, 6, .3 + i); p.region([rond(x, y, 2.3, 12), hx], zp + 1.0, "vis_acier", 0, (p.ilot(), 0)); p.trou(hx, zp + 1.0, zp - .1, "noir_mat"); continue'),
# --- LVL : embase de 18 mm, cube noir de 15,8 mm sur 5 mm, liseret clair, face grise en retrait
('LV = (X_(5.56), V_(18.75), 17.0)\n', 'LV = (X_(5.56), V_(18.75), 18.0)                       # u, v, cote de l\'embase\nLV_C, LV_Z, LV_F = 15.8, 5.0, 4.62                     # cote du cabochon, hauteur du liseret, hauteur de la face (photo 04a)\n'),
])
t = open(S + "bandeau.py", encoding="utf-8").read(); a = t.index("def lvl_cadre(H=0):"); b = t.index("# ------------------------------------------------------------------ plaquettes et micro")
neuf = '''def lvl_cadre(H=0):
    """Embase noire du bouton LVL, posee sur la tole ; puits de 16,2 mm ou coulisse le cabochon."""
    p = Fab(); k = 6 if H else 2; a = LV[2] / 2; c = lambda d: cadre(-a + d, a - d, -a + d, a - d, max(1.3 - d, .3), k); pr = [(0, 0), (0, .7), (.25, .95), (.9, .95), (.9, -1.6)] if not H else [(0, 0)] + conge(0, .65, .3, .95, 5) + [(.8, .95), (.9, .85), (.9, -1.6)]; p.mur([en3(c(d), z) for d, z in pr], ["noir_satin"] * (len(pr) - 2) + ["fond_joint"]); return p.fond(c(.9), -1.6, "fond_joint")


def lvl_touche(H=0):
    """Cabochon : flancs noirs, liseret gris clair de 1 mm, face gris fonce en retrait de 0,4 mm."""
    p = Fab(); k = 8 if H else 2; a = LV_C / 2; z = LV_Z; f = LV_F; c = lambda d: cadre(-a + d, a - d, -a + d, a - d, max(1.1 - d, .25), k); B = "bague_lvl"
    if not H: p.mur([en3(c(0), -.6), en3(c(0), z - .25)], "noir_satin"); p.mur([en3(c(d), y) for d, y in [(0, z - .25), (.25, z), (1.1, z), (1.25, f)]], [B, B, "fond_joint"])
    else: p.mur([en3(c(0), -.6), en3(c(0), z - .3)], "noir_satin"); q = conge(0, z - .3, .3, z, 5) + [(1.0, z), (1.1, z - .08), (1.25, f)]; p.mur([en3(c(d), y) for d, y in q], [B] * (len(q) - 2) + ["fond_joint"])
    return p.region([c(1.25)], f, "touche_lvl", 0, (p.ilot(), 0))


def lvl_lettres():
    """Lettres LVL allumees : la maille suit les lettres, aucun rectangle autour. Capitales de 3,4 mm, mot de 5 mm de large, dans la moitie haute."""
    z = LV_F + .05; b, h = 1.7, 5.1; L = lambda x: [[(x, b), (x + .72, b), (x + .72, h), (x, h)], [(x + .72, b), (x + 1.38, b), (x + 1.38, b + .66), (x + .72, b + .66)]]; V = [[(-.97, h), (-.36, b), (0, b + 1.05), (-.27, h)], [(-.36, b), (.36, b), (0, b + 1.05)], [(.27, h), (0, b + 1.05), (.36, b), (.97, h)]]; p = Piece()
    for q in L(-2.55) + V + L(1.17): p.ajoute([(x, y, z) for x, y in q], [tuple(range(len(q)))], [[(.5 + x / 40, .5 + y / 40) for x, y in q]], "CKP_VOYANTS")
    return p


'''
t = t[:a] + neuf + t[b:]
t = t.replace('    if H: h = [tuple(q) for q in lisse(h + [(-9, h[-2][1])], 5)][:36]\n', '    m = 5 if H else 2; h = [tuple(q) for q in lisse(h + [(-9, h[-2][1])], m)][:7 * m + 1]\n'); assert "[:7 * m + 1]" in t
open(S + "bandeau.py.neuf", "w", encoding="utf-8", newline="\n").write(t); os.replace(S + "bandeau.py.neuf", S + "bandeau.py"); print("LVL refait")
