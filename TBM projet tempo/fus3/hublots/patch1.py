# -*- coding: utf-8 -*-
"""Remplace, dans pieces_fus_vitrage.py, les fonctions des hublots (lignes entieres, le reste du fichier ne bouge pas)."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/src/pieces_fus_vitrage.py"
t = open(f, encoding="utf-8", newline="").read(); crlf = "\r\n" in t; t = t.replace("\r\n", "\n")


def change(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


change('''CADRE_H = [(-.16, -.33), (-.34, -.52), (-.33, -.92), (-.20, -1.10), (-.17, -1.52), (-.04, -1.64), (.05, -2.25), (.15, -2.47), (.40, -2.635), (.74, -2.69), (1.15, -2.58)]
''', '''CADRE_H = [(-.16, -.33), (-.34, -.52), (-.33, -.92), (-.20, -1.10), (-.17, -1.52), (-.04, -1.64), (.09, -2.175)]      # gradins, de la glace exterieure a la rainure sombre de la vitre teintee
''')
change('''D_PAVE = D_TEINTE - .022                          # face du pave tactile
''', '''D_PAVE = D_TEINTE - .022                          # face du pave tactile
#   L'embrasure est de niveau, pas suivant la normale a la peau : vitre teintee, pave et ouverture de la garniture sont .8 in plus haut et .6 in plus en arriere (.8 dans la porte) que la glace exterieure projetee suivant la normale [M] F-HAHF, N330KT, N960DH, +-.3
MONTE, RECUL = .80, {"": -.60, "F3": -.80}
#   La garniture descend jusqu'a la vitre par un conge lisse, sans bourrelet ni collerette : large en bas et devant, presque nul en haut [P] N330KT, N960TL, vue officielle de la cabine du 960. Largeurs (haut, bas, avant, arriere) relevees a +-.3 in ; R4 : l'arche commence .5 in derriere
L_CONGE = {"": (.45, 1.75, 1.50, .90), "R4": (.45, 1.75, 1.50, .65)}
CONGE = [(0, 0), (.35, .5185), (.68, .8834), (1, 1)]      # section du conge : (part de la largeur, part de la profondeur) ; pente droite pres de la vitre, puis arrondi tangent a la garniture
E_CONGE, D_CONGE = .04, D_TEINTE + .03            # depart du conge : rainure de .09 in autour de la vitre teintee (bord a e = -.05)
''')
a = t.index('def hublot(nom, base):'); b = t.index('def hublots(L):')
t = t[:a] + '''def bord_interieur(nom):
    """(carte, contour) du bord de la vitre teintee, de niveau avec la glace exterieure : 73 points, les memes pour l'encadrement et pour le trou de la garniture"""
    k, c = F.contour(nom); m = c.mean(0); y = k.point(np.array([m, m + [.5, 0]]), D_TEINTE)[:, 1]; return k, T.serre(c, 1.75, 4.9) + [.5 * MONTE / (y[1] - y[0]), RECUL.get(nom, RECUL[""])]


def largeur_conge(nom, W):
    """largeur du conge de la garniture dans la direction W, fondue d'un cote a l'autre dans les coins"""
    h, f = F.cote(nom) * W[:, 0], W[:, 1]; l = L_CONGE.get(nom, L_CONGE[""]); return (np.where(h > 0, l[0], l[1]) * h * h + np.where(f > 0, l[2], l[3]) * f * f) / (h * h + f * f)


def trou_garniture(carte, nom, b=.03):
    """trou a percer dans une garniture autour d'un hublot, dans la carte de cette garniture : apres l'arrondi de bord b de la tole, sa face vue s'arrete point pour point sur le bord du conge (cadre_hublot). `cabine` : T.tole, b = .03 ; `porte_cabine` : trou de la liste `petits` de coussin, b = .045 ; garniture de l'issue : b = .04"""
    k, C = bord_interieur(nom); W = T._dehors(C); R = C + largeur_conge(nom, W)[:, None] * W; return T.decale(T.direct(carte.de_theta(np.stack([T.tour(k.theta(R[:, 0], R[:, 1])), R[:, 1]], 1))), -b)


def nappe_boucle(P, N, L, H, fins):
    """bandes de quadrangles entre des boucles de points P (rangs, n, 3), normales N donnees par bande et par coin : (rangs - 1, 2, n, 3). L : abscisses le long de la boucle (n + 1), H : abscisses en travers"""
    r, n = P.shape[:2]; Fa, NN, U, M = [], [], [], []; j = (np.arange(n) + 1) % n
    for q in range(r - 1):
        g = np.cross(P[q][j] - P[q], P[q + 1] - P[q]); s = float((g * N[q, 0]).sum()) > 0
        for i in range(n):
            l = int(j[i]); f = [(q * n + i, N[q, 0, i], (L[i], H[q])), (q * n + l, N[q, 0, l], (L[i + 1], H[q])), (q * n + n + l, N[q, 1, l], (L[i + 1], H[q + 1])), (q * n + n + i, N[q, 1, i], (L[i], H[q + 1]))]; f = f if s else f[::-1]
            Fa.append(tuple(x[0] for x in f)); NN += [x[1] for x in f]; U += [x[2] for x in f]; M.append(fins[q])
    return P.reshape(-1, 3), Fa, np.array(NN), np.array(U, float), M


def facettes(p):
    """solide a faces planes (Piece) -> sommets, faces, normales et UV par coin, finitions ; faces tournees vers le dehors"""
    V = p.v; n = [sum(np.cross(V[f[i]] - V[f[0]], V[f[i + 1]] - V[f[0]]) for i in range(1, len(f) - 1)) for f in p.f]; s = sum(float(a @ (V[f[0]] - V[0])) for a, f in zip(n, p.f)) > 0; F_ = [f if s else f[::-1] for f in p.f]
    return V, F_, np.array([(a if s else -a) for a, f in zip(n, p.f) for _ in f]), np.array([c for u in p.uv for c in (u if s else u[::-1])], float), list(p.m)


def reunit(nom, G):
    """objet Blender d'une liste de morceaux (sommets, faces, normales, UV, finitions)"""
    Fa, o = [], 0
    for g in G: Fa += [tuple(int(i) + o for i in f) for f in g[1]]; o += len(g[0])
    return T._objet(nom, np.concatenate([g[0] for g in G]), Fa, np.concatenate([g[2] for g in G]), np.concatenate([g[3] for g in G]), [m for g in G for m in g[4]])


def hublot(nom, base):
    """glace d'un hublot : vitre exterieure bombee, et vitre interieure teintee a opacite reglable, presque au ras de la garniture"""
    k, c = F.contour(nom); C = bord_interieur(nom)[1]; return lames(base, [(k, leger(k, T.decale(C, -.05), .05, 3.8, plan=.014), D_TEINTE, D_TEINTE + .10, (9.0, 9.0), "vitre_cabine"), (k, leger(k, T.decale(c, -.11), .028, 3.8), -.33, -.03, (4.0, 5.0), "vitre_cabine")])


def cadre_hublot(nom, fond=-F.GARNI):
    """encadrement d'un hublot en deux nappes sans dos (il est cache derriere la garniture) : les gradins derriere la vitre teintee, puis le conge lisse qui va de la rainure a la garniture, a la profondeur fond, avec la normale de la garniture au raccord"""
    k, c = F.contour(nom); C = bord_interieur(nom)[1]; g = leger(k, c, .045, 5.0, plan=.024); W = T._dehors(g); v = C[0] - T.serre(c, 1.75, 4.9)[0]; m = len(CADRE_H); e, d = np.array(CADRE_H).T; s = np.clip((-.52 - d) / (-.52 - CADRE_H[-1][1]), 0, 1)
    P = k.point((g[None] + s[:, None, None] * v + e[:, None, None] * W[None]).reshape(-1, 2), np.repeat(d, len(g))).reshape(m, -1, 3); t = np.roll(P, -1, 1) - np.roll(P, 1, 1); N = np.array([[np.cross(t[q + z], P[q + 1] - P[q]) for z in (0, 1)] for q in range(m - 1)]); ax = P.mean((0, 1)); N *= np.sign(((ax - P[1]) * N[1, 0]).sum())
    G = [nappe_boucle(P, N, T.longueur(g), np.r_[0, np.cumsum(np.hypot(np.diff(e), np.diff(d)))], [CREME] + [GRIS] * (m - 3) + ["gris_boitier"])]
    W = T._dehors(C); l = largeur_conge(nom, W); x, z = np.array(CONGE).T; r, n = len(x), len(C); X_ = np.r_[x, np.clip(x - .02, 0, 1), np.clip(x + .02, 0, 1)]; Z_ = np.interp(X_, np.linspace(0, 1, 101), [2 * u / 1.35 if u < .35 else 1 - (1 - u) ** 2 / (.65 * 1.35) for u in np.linspace(0, 1, 101)]); Z_[:r] = z
    Q = k.point((C[None] + (E_CONGE + X_[:, None] * (l - E_CONGE))[..., None] * W[None]).reshape(-1, 2), np.repeat(D_CONGE + (fond - D_CONGE) * Z_, n)).reshape(3, r, n, 3); P = Q[0]; N = np.cross(np.roll(P, -1, 1) - np.roll(P, 1, 1), Q[2] - Q[1]); S_ = k.normale(C + l[:, None] * W); N *= -np.sign((N[0] * S_).sum()); N[-1] = -S_
    return G + [nappe_boucle(P, np.stack([N[:-1], N[1:]], 1), T.longueur(C), x * float(l.mean()) + 500, [CREME] * (r - 1))]


def pave(nom):
    """pave tactile noir au bas du hublot (opacite de la vitre), imprime sur la vitre teintee : trapeze a coins hauts tres arrondis, 3,85 in a la base, 1,3 in de haut [M] EB237652"""
    k, c = bord_interieur(nom); P = k.point(c); b = c[P[:, 1] < P[:, 1].min() + .25].mean(0); s = 1 if F.cote(nom) > 0 else -1; q = T.arrondi([(1.93, .07), (1.43, 1.37), (-1.43, 1.37), (-1.93, .07)], [.0, .50, .50, .0], .22); return k, np.stack([b[0] + s * q[:, 1], b[1] + q[:, 0]], 1), b, s


def etiquette_pave(nom, piece, k, b, s):
    c = F.cote(nom); q = np.array([[b[0] + s * .58, b[1]]]); DECORS.append(dict(nom="pave_" + nom.lower(), sur=piece, o=tuple(k.point(q, D_PAVE)[0]), n=tuple(-k.normale(q)[0]), x=(0, 0, c), l=2.62, h=.68, plat="mediane", libelle="Repères du réglage d'opacité du hublot", ref="[M] EB237652"))


def joint_hublot(nom):
    """joint noir d'un hublot, coins lisses (corde a moins de .005 in) ; sans sa face arriere, cachee contre la structure"""
    k, c = F.contour(nom); p = anneau(k, leger(k, c, .005, 3.8), JOINT_H, ["joint_noir", GRIS, "joint_noir"]); g = [i for i in range(len(p.f)) if i % 3 != 2]; p.f, p.uv, p.m = ([L[i] for i in g] for L in (p.f, p.uv, p.m)); return p


''' + t[b:]
change('''        for h in noms: k, c = F.contour(h); p = p + anneau(k, leger(k, c, .020, 3.8), JOINT_H, ["joint_noir", GRIS, "joint_noir"])
        L.append(dict(p=p, nom="VITRE_HUBLOT_JOINT_" + suf, os_=g, libelle="Joint noir de hublot, affleurant entre la vitre et la tôle", ref="[M] [P]", eclate=(0, 9, 0) if len(noms) > 1 else (9 * F.cote(noms[0]), 2, 0), atlas=atl))
''', '''        for h in noms: p = p + joint_hublot(h)
        L.append(dict(p=coque(p, "VITRE_HUBLOT_JOINT_" + suf), nom="VITRE_HUBLOT_JOINT_" + suf, os_=g, libelle="Joint noir de hublot, affleurant entre la vitre et la tôle", ref="[M] [P]", eclate=(0, 9, 0) if len(noms) > 1 else (9 * F.cote(noms[0]), 2, 0), atlas=atl, ouvert=1))
''')
change('''        p = Piece(); piece = "VITRE_HUBLOT_CADRE_" + suf
        for h in noms: k, C, b, s = pave(h); p = p + cadre_hublot(h, -.12 if h == "R2" else 0.0) + plaque(k, C, D_PAVE, D_TEINTE + .03, .015, "ecran"); etiquette_pave(h, piece, k, b, s)
        L.append(dict(p=p, nom=piece, os_=g, libelle="Encadrement clair de hublot : lèvre et gradins derrière la vitre teintée, rainure noire, embrasure lisse et collerette sur la garniture ; pavé tactile qui règle l'opacité", ref="[M] EB237652 et guide officiel, profondeurs [M] par parallaxe", eclate=(0, -8, 0) if len(noms) > 1 else (-8 * F.cote(noms[0]), 0, 0), atlas=atl, densite=.8))
''', '''        q = []; piece = "VITRE_HUBLOT_CADRE_" + suf
        for h in noms: k, C, b, s = pave(h); q += cadre_hublot(h, D_GARNI if h == "R2" else -F.GARNI) + [facettes(plaque(k, C, D_PAVE, D_TEINTE + .03, .015, "ecran"))]; etiquette_pave(h, piece, k, b, s)
        L.append(dict(p=reunit(piece, q), nom=piece, os_=g, libelle="Encadrement clair de hublot : lèvre et gradins derrière la vitre teintée, rainure sombre, puis congé lisse qui rejoint la garniture sans bourrelet ; pavé tactile qui règle l'opacité", ref="[M] EB237652 et guide officiel, hauteur [M] F-HAHF, N330KT et N960DH, profondeurs [M] par parallaxe, largeur du congé [P]", eclate=(0, -8, 0) if len(noms) > 1 else (-8 * F.cote(noms[0]), 0, 0), atlas=atl, densite=.8, ouvert=1))
''')
# issue
change('''AXE_Y, AXE_Z = 1.10, -1.95                        # axe de la poignee interieure
''', '''AXE_Y, AXE_Z = 1.10, -1.95                        # axe de la poignee interieure
D_GARNI = -2.73                                   # face vue de la garniture mobile ; le conge du hublot R2 s'y raccorde
''')
change('''    c = _ci(.025, 3.6); n = np''', '''    c = _ci(.005, 3.6); n = np''')
change('''[.15, .15, .25, .25], .1), .02, 1.7)''', '''[.15, .15, .25, .25], .1), .005, 1.7)''')
change('''trous=[leger(KI, F.dans(KI, "R2", J), .020, 3.8), T.decale(v, .03)]''', '''trous=[leger(KI, F.dans(KI, "R2", J), .005, 3.8), T.decale(v, .006)]''')
change('''trous=[leger(KI, F.dans(KI, "R2", F.BORD_GARNI), .07, 4.6), leger(KI, lo, .035, 3.0)], d0=-2.73, d1=-2.64,''', '''trous=[trou_garniture(KI, "R2", .04), leger(KI, lo, .035, 3.0)], d0=D_GARNI, d1=-2.64,''')
change('''    c = T.decale(v, -.012); t = np.linspace(-1.62, 1.62, 11)''', '''    c = T.decale(v, -.006); t = np.linspace(-1.62, 1.62, 11)''')
change('''-20.42 - .012 - .60 * np.cos(t) + .02''', '''-20.42 - .006 - .60 * np.cos(t) + .02''')
open(f, "w", encoding="utf-8", newline="").write(t.replace("\n", "\r\n") if crlf else t); print("ok", crlf, len(t.split("\n")))
