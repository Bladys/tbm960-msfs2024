# --- plaques de visite : têtes plates allégées, la deuxième plaque n'existe que sur l'aile droite
rempl('''def plaques():
    D, B, S = [], [], []; n = 36; t = lin(0, 2 * np.pi, n + 1)[:-1]; c = np.stack([np.cos(t), np.sin(t)], 1); vis = tete(.165, 7, .005, "vis_peinte", "gris_radiateur", .50, .13, "cadre_porte_gris"); an = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    for k, (x, a, d, nv) in enumerate(G.TRAPPES_RONDES):
        R = d / 50.8;''', '''def tete_plate(r, n, h, fin, croix, l, w):
    """tete fraisee vue de dessus : un disque a fleur et sa croix, 11 triangles pour n = 9 (elle ne depasse pas de la plaque, il n'y a pas de flanc a voir)"""
    t = lin(0, 2 * np.pi, n + 1)[:-1]; V = [(r * math.cos(q), r * math.sin(q), h) for q in t]; F = [tuple(range(n))]; UV = [[(x, y) for x, y, z in V]]; M = [fin]
    for k, (a, b) in enumerate(((l * r, w * r), (w * r, l * r))): o = len(V); z = h + .0012 + .0008 * k; V += [(-a, -b, z), (a, -b, z), (a, b, z), (-a, b, z)]; F.append((o, o + 1, o + 2, o + 3)); UV.append([(3 + q[0], q[1]) for q in V[-4:]]); M.append(croix)
    return ouverte(Piece().ajoute(V, F, UV, M))


PLAQUE_RADAR = int(np.argmin([math.hypot(x - 177.2, a + 153.0) for x, a, d, nv in G.TRAPPES_RONDES]))      # la plaque sous la queue du radar : aucun anneau a cet endroit sur l'aile gauche de N850BN, ou les autres se voient ; elle n'existe que sur l'aile droite


def plaques():
    n = 36; t = lin(0, 2 * np.pi, n + 1)[:-1]; c = np.stack([np.cos(t), np.sin(t)], 1); vis = tete_plate(.165, 9, .005, "vis_peinte", "gris_radiateur", .50, .13); an = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; r = dict(atlas="W", eclate=(0, -15, 0), ouvert=1); K = range(len(G.TRAPPES_RONDES))
    A, B = _plaques([k for k in K if k != PLAQUE_RADAR], n, c, an, vis), _plaques([PLAQUE_RADAR], n, c, an, vis); L = []
    for (D, F, S), suf, cote, l in ((A, "", None, "Treize plaques de visite rondes, à fleur"), (B, "_D", "d", "Plaque de visite ronde de l'aile droite ; à gauche la queue du radar prend sa place")):
        k = dict(r, **({"cote": cote} if cote else {})); L += [dict(p=D, nom="AILE_PLAQUES" + suf, libelle=l, ref="[M] RIAT 2019, plaques réelles de N101NX, N850BN", niv=2, **k), dict(p=F, nom="AILE_PLAQUES_FOND" + suf, libelle="Rainure des plaques de visite", ref="[M] N101NX", niv=1, **k), dict(p=S, nom="AILE_PLAQUES_VIS" + suf, libelle="Vis des plaques de visite, tête fraisée cruciforme de 8 mm", ref="[M] N101NX : 20 ou 24 par plaque", niv=1, **k)]
    x, a, d, nv = G.TRAPPES_RONDES[PLAQUE_RADAR]; R = d / 50.8 + .075; o = uv(x, a, "b"); P = np.concatenate([o + c * R, o + c * R * .55]); w = P - o + [0, 20.0 * PLAQUE_RADAR]
    return L + [dict(p=ouverte(Piece().ajoute(PEAU.point(P, .004), an + [tuple(n + i for i in range(n))], [[tuple(w[i]) for i in f] for f in an + [tuple(n + i for i in range(n))]], PEINT)), nom="AILE_PEAU_RADAR", libelle="Peau pleine sous la queue du radar, sans plaque de visite", ref="[M] N850BN : aucun anneau visible à cet endroit de l'aile gauche", niv=2, cote="g", **r)]


def _plaques(K, n, c, an, vis):
    """disques, rainures et vis des plaques K"""
    D, B, S = [], [], []
    for k in K:
        x, a, d, nv = G.TRAPPES_RONDES[k]; R = d / 50.8;''')
rempl('''    f = lambda L: ouverte(somme(L)); r = dict(atlas="W", eclate=(0, -15, 0), ouvert=1); return [dict(p=f(D), nom="AILE_PLAQUES", libelle="Quatorze plaques de visite rondes, à fleur", ref="[M] RIAT 2019, plaques réelles de N101NX", niv=2, **r), dict(p=f(B), nom="AILE_PLAQUES_FOND", libelle="Rainure des plaques de visite", ref="[M] N101NX", niv=1, **r), dict(p=f(S), nom="AILE_PLAQUES_VIS", libelle="Vis des plaques de visite, tête cruciforme peinte", ref="[M] N101NX : tête de 8 mm, 20 ou 24 par plaque", niv=1, **r)]
''', '''    return [ouverte(somme(L)) for L in (D, B, S)]
''')
# --- bouts des boudins devant et derrière la nacelle du radar
rempl('''RADAR_G = (float(G.RADAR["collier"][0]) - 1.1, max(183.77, float(G.RADAR["collier"][1]) + (.82 if G.RADAR["collier"][1] < 183.5 else .20)));''', '''RADAR_G = (170.35, 184.42); BIAIS_G = .40;''')
rempl('''      # RADAR_G [M] F-HEGM : bout du boudin exterieur droit, a coins vifs, .82 in devant le pied du collier ; il suit la cote commune du collier
''', '''      # RADAR_G : bouts des boudins a coins vifs de part et d'autre du radar. Bout exterieur [M] F-HEGM 184,42 au nez, deux calages de camera a .03 in pres ; N694PB 184,3 a 184,8. Bout interieur [M] TBM 980 en vol 170,3 a 170,5 (+-.3). BIAIS_G : le coin d'extrados se rapproche du radar [M] F-HEGM .3 a .8, TBM 980 .5
''')
rempl('''def boudin(x0, x1, coin0=None, coin1=None, pas=9.0, entaille=None):
    """caoutchouc colle autour du bord d'attaque entre x0 et x1. coin0, coin1 : (rayon haut, rayon bas) des coins arrondis aux deux bouts. entaille : (xa, xb, va, vb) fenetre de la palette"""
''', '''def boudin(x0, x1, coin0=None, coin1=None, pas=9.0, entaille=None, biais=(0.0, 0.0)):
    """caoutchouc colle autour du bord d'attaque entre x0 et x1. coin0, coin1 : (rayon haut, rayon bas) des coins arrondis aux deux bouts. entaille : (xa, xb, va, vb) fenetre de la palette. biais : decalage en x du coin d'extrados de chaque bout"""
''')
rempl('''        s = Vv[0 if sens > 0 else -1]; s = s - s[0]; L = s[-1]; rr = np.where(s < L / 2, coin[0], coin[1]); d = np.minimum(s, L - s); e = np.where(d < rr, rr - np.sqrt(np.maximum(rr * rr - (rr - d) ** 2, 0)), 0); k = np.clip(1 - np.abs(X - xb) / (max(coin) * 1.4), 0, 1); Xg = Xg + sens * k[:, None] * e[None]
''', '''        s = Vv[0 if sens > 0 else -1]; s = s - s[0]; L = s[-1]; rr = np.where(s < L / 2, coin[0], coin[1]); d = np.minimum(s, L - s); e = np.where(d < rr, rr - np.sqrt(np.maximum(rr * rr - (rr - d) ** 2, 0)), 0); k = np.clip(1 - np.abs(X - xb) / (max(coin) * 1.4), 0, 1); Xg = Xg + sens * k[:, None] * e[None]
    for dx, xb in zip(biais, (x0, x1)):
        if dx: Xg = Xg + dx * np.interp(np.abs(X - xb), [.84, 2.0], [1, 0])[:, None] * np.clip((-Vv - 2.2) / (-Vv[:, :1] - 2.2), 0, 1) ** 1.4
''')
rempl('''("AILE_BOUDIN_2G", boudin(b2[0] + j, RADAR_G[0]), "g",''', '''("AILE_BOUDIN_2G", boudin(b2[0] + j, RADAR_G[0], biais=(0, BIAIS_G)), "g",''')
rempl('''("AILE_BOUDIN_3G", boudin(RADAR_G[1], b3[1] - j), "g",''', '''("AILE_BOUDIN_3G", boudin(RADAR_G[1], b3[1] - j, biais=(-BIAIS_G, 0)), "g",''')
rempl('''PHASE_B = (139.97, 185.72)                             # une vis du bord bas des troncons 2 et 3 [M] F-HEGM (camera calee sur 13 vis hautes, ecart .06 in)''', '''PHASE_B = (140.72, 186.22)                             # une vis du bord bas des troncons 2 et 3 [M] F-HEGM (camera calee a la fois sur 13 vis hautes, 11 vis basses et le radome, ecart .03 in)''')
# --- joint du karman tourné vers l'extérieur sur tout le tour
rempl('''return [dict(p=nappe(P, PEINT, vers=(0, 1, 0)), nom="AILE_JOINT_KARMAN",''', '''return [dict(p=nappe(P, PEINT, vers=(0, 0, 1)), nom="AILE_JOINT_KARMAN",''')
