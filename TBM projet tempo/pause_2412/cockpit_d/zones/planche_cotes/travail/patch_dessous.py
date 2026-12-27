import os, re
S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/"
def une(t,a,b): assert t.count(a)==1,(t.count(a),a[:90]); return t.replace(a,b)
def ecrit(n,t): open(S+n+".neuf","w",encoding="utf-8").write(t); os.replace(S+n+".neuf",S+n)
# ---------------------------------------------------------------- structure : bord bas mesure sur quatre photos, tole inclinee sous son bord droit, retours, creux de la prise
t=open(S+"structure.py",encoding="utf-8").read()
i=t.index("ONDE = ["); j=t.index("\n",i)
t=t[:i]+'''PLI, PLI_D, PLI_T = -266.5, 1.5, .26                    # au-dessous de son bord droit, la tole de fond s'incline vers le nez : 0,26 mm par mm (14,6 degres) [M : seule pente qui remet d'accord les photos A, B, D et E]
BORD_FLANC = [(23.0, 2.62), (22.1, 2.80), (21.3, 2.95), (20.4, 3.05), (19.0, 3.07)]                                  # pouces H, derriere la garniture de paroi
U_BOSSE, BOSSE = -319.45, [(52.0, -267.0), (46.0, -267.3), (41.0, -268.1), (35.7, -270.0), (32.0, -272.0), (29.3, -274.0), (26.8, -276.0), (22.4, -280.0), (18.2, -284.0), (14.2, -288.0), (11.5, -291.0), (9.9, -292.8), (8.2, -293.8), (6.2, -294.1)]      # bossage de la prise casque, cote pilote seulement : (demi-largeur, v) en mm
BOSSE_B = [(52.0, -267.0), (42.6, -267.8), (35.7, -270.0), (29.3, -274.0), (11.5, -291.0), (9.6, -293.1), (6.4, -294.1)]                       # les memes, pour la forme basse
GOUSSET = [(180.0, -267.0), (170.0, -267.4), (161.0, -268.2), (152.0, -269.7), (142.0, -272.3), (132.0, -276.0), (122.0, -281.0), (112.0, -286.4), (CONSOLE, -290.0)]                       # la tole descend contre la joue de la console, des deux cotes
POCHE, POCHE_F = (-320.0, -279.5, 23.4, 21.4, 4.5), 4.6  # creux carre de la prise casque : centre, cotes, rayon ; profondeur (mm)'''+t[j:]
a=t.index("def tole_fond(haut=False):"); b=t.index("def fonds():")
t=t[:a]+'''def coupe_sous(p, y):
    """Coupe les faces qui descendent sous le pli par la ligne v = y (mm). Les voisines recoivent le meme point : aucun joint ouvert."""
    V = [tuple(float(q) for q in x) for x in p.v]; cle = [tuple(round(q * 1e4) for q in x) for x in V]; bas = [x[1] < PLI - PLI_D - .2 and abs(x[0]) < 400 for x in V]; s = lambda i: 0 if abs(V[i][1] - y) < 1e-5 else (1 if V[i][1] > y else -1)
    E = {frozenset((cle[f[k - 1]], cle[f[k]])) for f in p.f if any(bas[i] for i in f) for k in range(len(f)) if s(f[k - 1]) * s(f[k]) < 0}; N = {}; q = Piece(); F, U, M = [], [], []
    for f, uv, m in zip(p.f, p.uv, p.m):
        P = []; pris = any(bas[i] for i in f)
        for k in range(len(f)):
            i, j = f[k], f[(k + 1) % len(f)]; a, b = uv[k], uv[(k + 1) % len(f)]; P.append((i, a, s(i)))
            if frozenset((cle[i], cle[j])) in E:
                r = (y - V[i][1]) / (V[j][1] - V[i][1]); c = (min(i, j), max(i, j))
                if c not in N: N[c] = len(V); V.append((V[i][0] + r * (V[j][0] - V[i][0]), y, V[i][2] + r * (V[j][2] - V[i][2])))
                P.append((N[c], (a[0] + r * (b[0] - a[0]), a[1] + r * (b[1] - a[1])), 0))
        if len(P) == len(f): F.append(f); U.append(uv); M.append(m); continue
        for Q in ([[x for x in P if x[2] >= 0], [x for x in P if x[2] <= 0]] if pris else [P]):
            if len(Q) < 3: continue
            d = next((k for k, x in enumerate(Q) if x[2] == 0 and x[0] >= len(p.v)), 0); Q = Q[d:] + Q[:d]
            for k in range(1, len(Q) - 1): F.append((Q[0][0], Q[k][0], Q[k + 1][0])); U.append([Q[0][1], Q[k][1], Q[k + 1][1]]); M.append(m)
    q.v, q.f, q.uv, q.m = np.array(V), F, U, M; return q


def recul(v):
    """Retrait vers le nez (mm) du a l'inclinaison, a la hauteur v."""
    d = PLI + PLI_D - np.asarray(v, float); w = 2 * PLI_D; return PLI_T * np.where(d <= 0, 0, np.where(d < w, d * d / (2 * w), d - w / 2))


def plie(p):
    for y in (PLI + PLI_D, PLI - PLI_D): p = coupe_sous(p, y)
    p.v = np.array(p.v, float); p.v[:, 2] -= recul(p.v[:, 1]) * (np.abs(p.v[:, 0]) < 400); from formes import propre; return propre(p)


def bord_bas(s, haut):
    """Bord bas d'une moitie, du flanc vers la console : (distance a l'axe, v)."""
    f = lisse([(x * 25.4, vc(y)) for x, y in BORD_FLANC], 9.0 if not haut else 3.0); f[0] = (FLANC, f[0][1]); B = BOSSE if haut else BOSSE_B; g = lisse(GOUSSET, 60.0 if not haut else 3.0)
    b = [(-U_BOSSE + h, v) for h, v in B] + [(-U_BOSSE - h, v) for h, v in reversed(B)] if s == "G" else []; return f + (lisse(b, 2.5) if haut and b else b) + g


def retour(c, z0, e=18.0):
    """Retour de la tole vers le nez, le long du bossage et des goussets (photo E) : le bord n'est pas une lame. c : contour de la tole, sens direct."""
    n = len(c); g = [v < -267.15 and abs(u) < 400 for u, v in c]; p = Piece(); x0 = 9000.0
    for i in [i for i in range(n) if g[i] and not g[i - 1]]:
        q = [c[i]]; k = i
        while g[(k + 1) % n]: k += 1; q.append(c[k % n])
        bouts = [c[i - 1][1] < -266.8, c[(k + 1) % n][1] < -266.8]; q = ([c[i - 1]] if bouts[0] else []) + q + ([c[(k + 1) % n]] if bouts[1] else []); L = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(q, q[1:])])]; d = np.minimum(L if bouts[0] else 1e9, L[-1] - L if bouts[1] else 1e9); d = np.clip(np.asarray(d, float) / 16.0, 0, 1); z = z0 - 1.4 - (e - 1.4) * d * d * (3 - 2 * d); m = len(q)
        F = [(m + a, m + a + 1, a + 1, a) for a in range(m - 1)]; W = [(x, y, z0 - 1.4) for x, y in q] + [(x, y, float(h)) for (x, y), h in zip(q, z)]; p.ajoute(W, F, [[(x0 + L[a % m] , float(W[a][2])) for a in f] for f in F], "planche"); x0 += L[-1] + 60
    from formes import propre; return propre(p)


def tole_fond(haut=False):
    """Tole de fond des colonnes et du dessous, d'un seul tenant, dans le plan colonne (mm)."""
    pas = 9.0 if not haut else 3.0; casq = lisse([(x + 4.0, vc(y) + 2.5) for x, y in CASQ[:-1]], pas) + FLANC_HAUT(haut)
    D = [(X_BORD, vc(9.085)), (X_BORD, vc(12.2)), (X_BORD, vc(15.2)), (X_BORD, vc(18.24))] + casq + [(FLANC, vc(8.6)), (FLANC, vc(5.6))]      # moitie x > 0 : bord interieur, casquette, flanc ; puis le bord bas
    I = [(CONSOLE, vc(3.9)), (546.0, vc(3.9)), (546.0, vc(6.4)), (546.0, vc(9.085))]; r = []; g = [(-x, v) for x, v in D + bord_bas("G", haut) + I]; d = [(x, v) for x, v in D + bord_bas("D", haut) + I]
    for poly, s in ((g, "G"), (d, "D")): r.append((poly, [q for q in ouvertures("colonne") if (np.mean([a for a, _ in q]) < 0) == (s == "G")]))
    cx, cy, l, h, ray = POCHE; poche = F.anneau(l, h, ray, 2 if not haut else 10, cx, cy); trous = {"G": [F.anneau(14.4, 7.2, .5, 1, -294.8, -259.8), poche], "D": []}; p = Piece()
    for (poly, tr), s in zip(r, "GD"):
        poly = poly if aire(poly) > 0 else poly[::-1]; k = -1 if s == "G" else 1; q = np.array([z for a, b in zip(tr[0], list(tr[0][1:]) + [tr[0][0]]) for z in PL.morceaux(a, b, .25)]); q = q[np.abs(np.abs(q[:, 0]) - X_BORD) < 1.2]; v0, v1 = q[:, 1].min(), q[:, 1].max()      # l'ouverture de la platine touche presque la frontiere : on l'ouvre jusqu'au bord plutot que de laisser un filet de tole
        bande = [(k * (X_BORD - 6), v0), (k * (X_BORD + 6), v0), (k * (X_BORD + 6), v1), (k * (X_BORD - 6), v1)]; o = max(PL.reunion([tr[0], bande if aire(bande) > 0 else bande[::-1]]), key=aire); c = max(PL.difference(poly, [o]), key=aire); c = [tuple(q_) for i, q_ in enumerate(c) if math.dist(q_, c[i - 1]) > .05]; c = PL.coupe(c) if not haut else c; c = c if aire(c) > 0 else c[::-1]
        x = tole(c, trous[s], 1.4, .4, 40 if not haut else 20, "planche", z=N_COL, haut=haut) + retour(c, N_COL)
        if s == "G": x = x + F.puits(poche, N_COL - 1.4, N_COL - POCHE_F, "planche")
        p = p + plie(x)
    return p


'''+t[b:]
t=une(t,"FLANC = 594.0                                            # bord exterieur sous la casquette (mm)","FLANC = 594.0                                            # bord exterieur sous la casquette (mm)\nFLANC_HAUT = lambda haut: [(575.0, vc(11.60)), (FLANC, vc(11.45))]      # raccord entre le bout de la casquette et le flanc")
ecrit("structure.py",t)
# ---------------------------------------------------------------- familles : prise casque et tirette RAM AIR
f=open(S+"familles.py",encoding="utf-8").read()
a=f.index("def ram_air():"); b=f.index("# ---",a)
f=f[:a]+'''def ram_air():
    """Tirette RAM AIR [M, photos A, D, 05d] : boitier carre de 23,8 mm a coins coupes, pastille ronde de 19 mm (verrou) au ras de la face, tige, et patte fixe qui descend de la tole derriere lui."""
    l, h, e = 23.8, 11.5, 10.0
    def corps(kk, haut): return dalle(anneau(l, l, 2.9, 1), [cercle(0, 0, 9.75, 24 if not haut else 96)], e, 1.1 if not haut else 1.3, "plastique_gris", h, haut)
    fx = lambda haut: tole([(-10.5, 27.0), (-10.5, -7.0), (-8.0, -9.5), (6.0, -9.5), (8.0, -7.5), (8.0, 6.5), (3.0, 9.0), (3.0, 27.0)], [cercle(0, 0, 2.8, 12 if not haut else 48)], 3.0, .5, 0, "plastique_gris", z=-1.7, haut=haut); tg = lambda n: tour([(2.5, -46.0), (2.5, h - e + .3)], n, "acier", dessus=False)
    v = tour([(9.4, h - 2.6), (9.4, h - .5), (8.6, h - .05), (4.7, h + .4)], 24, "plastique_gris"); hv = tour([(9.4, h - 2.8)] + arrondi(9.4, h - .9, 8.4, h - .05, 6) + [(4.7, h + .38), (1.0, h + .5)], 96, "plastique_gris"); fd = tour([(9.8, h - 4.6), (4.0, h - 4.6)], 24, "fond_joint")
    mv = ("translation", (0, 0, 1), (0, 0, 0), {"POUSSE": 0, "TIRE": 40.0}, False)
    return Famille(("ram_air",), {"FIXE": fx(False), "MOBILE": corps(2, False) + fd + tg(12), "VERROU": v}, {"FIXE": fx(True), "MOBILE": corps(8, True) + fd + tg(48), "VERROU": hv}, None, {"MOBILE": mv, "VERROU": ("translation", (0, 0, 1), (0, 0, 0), {"RELACHE": 0, "PRESSE": -1.5, "TIRE": 40.0}, True)})


'''+f[b:]
a=f.index("def casque():"); b=f.index("# ---",a)
f=f[:a]+'''def casque():
    """Prise casque ronde (Lemo) au fond de son creux : bague noire brillante de 17,2 mm, coeur beige de 6,6 mm a cinq broches dorees, en retrait [M, photos D et E]."""
    def f(n, h):
        pr = [(8.6, 0), (8.6, 3.9), (8.1, 4.8), (7.1, 5.1), (6.2, 4.8), (5.8, 4.0), (5.7, .8)] if not h else [(8.6, 0)] + arrondi(8.6, 3.5, 7.0, 5.1, 8) + [(6.6, 5.04), (6.2, 4.82), (5.92, 4.45), (5.8, 4.0), (5.7, 3.2), (5.7, .8)]
        p = tour(pr, n, "noir_brillant", dessus=False) + tour([(5.7, .8), (3.3, .8)], n, "fond_joint", dessus=False) + tour([(3.3, .8), (3.3, 2.1), (3.05, 2.3)], n, "isolant")
        for i in range(5): a = 2 * PI * i / 5 + .2; p = p + dep(tour([(.42, 2.3), (.42, 2.75), (.2, 2.95)], 6 if not h else 16, "laiton"), 1.95 * math.cos(a), 1.95 * math.sin(a))
        return p
    return Famille(("casque",), {"FIXE": f(24, False)}, {"FIXE": f(96, True)})


'''+f[b:]
ecrit("familles.py",f)
# ---------------------------------------------------------------- places, textes, matieres
p=open(S+"places.py",encoding="utf-8").read()
p=une(p,'a("GAU_035", F.usb_a(), "fond", -12.17 * 25.4, vc(3.34)); a("GAU_036", F.casque(), "fond", -12.60 * 25.4, vc(2.50)); a("DRO_007", F.ram_air(), "fond", 12.89 * 25.4, vc(2.34),','a("GAU_035", F.usb_a(), "fond", -294.8, -259.8); a("GAU_036", F.casque(), "poche", 0, 0); a("DRO_007", F.ram_air(), "fond", 324.0, -282.3,'); ecrit("places.py",p)
x=open(S+"textes.py",encoding="utf-8").read()
i=x.index("x, y = -12.17 * 25.4 + 5.0, vc(3.32);"); j=x.index("\n",i)
x=x[:i]+"x, y = -303.8, -259.05; g.trait(D, coins([(x - .2, y - 4.75), (x - 25.7, y - 4.75), (x - 25.7, y + 4.75), (x + 25.7, y + 4.75), (x + 25.7, y - 4.75), (x + 19.0, y - 4.75)], 1.9), .55); g.dessin(D, -317.7, -259.1, pile(8.4, 4.6)); g.trait(D, [(-285.6, y + 3.5), (-285.6, y - 5.1)], .35)      # cadre de la prise USB [M, photos D et E]"+x[j:]
ecrit("textes.py",x)
c=open(S+"construit.py",encoding="utf-8").read()
i=c.index('MA.ajoute("bleu_usb"'); c=c[:i]+'MA.ajoute("isolant", (168, 150, 112), .55, libelle="isolant beige d\'une prise"); '+c[i:]; ecrit("construit.py",c)
print("ok")
