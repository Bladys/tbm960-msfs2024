f="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/pieces6_cabine.py"; s=open(f,encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('N_ROND = 48                                         # facettes des ronds du plafond : fleche de 0,1 mm','N_ROND, N_BUSE = 92, 36                             # ronds du plafond : 3,9 degres entre deux segments sur chaque contour vu (cahier : moins de 4) ; petite buse orientable, 31 mm : 10 degres, fleche de 0,06 mm')
# anneaux et diffuseurs
a=s.index("    for x, a in BOUCHES:\n        for s in (1, -1): L += _tour"); b=s.index("    return L\n\n\ndef bouche(")
s=s[:a]+'''    for x, a in BOUCHES:
        for s in (1, -1): L += _anneau_feu(pose(q_toit(s * x, a)))
    for s in (1, -1): L += _lentille(pose(q_toit(s * 6.77, -165.3), 2.6), [(1.27, -.05), (1.15, .035), (0, .055)], "eclairage")          # diffuseurs des deux plafonniers ronds du plafond du poste (SUP_028, SUP_029)
'''+s[b:]
a=s.index("def bouche(M, r"); b=s.index("def _tour(M, pr, n, fin):")
s=s[:a]+'''def _anneau_feu(M):
    """anneau de lumiere autour d'un aerateur : de sa collerette a la garniture, qu'il touche partout (son bord exterieur suit S, 0,3 mm dessous)"""
    P = _cercle(M, R_BOUCHE, .07, N_ROND), K.point(K.vers_carte(_cercle(M, R_ANNEAU, 0, N_ROND))[0], -.3); return grille(np.stack(P), "eclairage", vers=M[:3, 3] + M[:3, 2] * 200)


def bouche(M, r, fond=.06):
    """aerateur orientable, meme dessin que pieces_fus_cabine.bouche_air (anneau brosse, cuvette noire, buse inclinee a volet), sans les faces cachees derriere la garniture ; contours vus a N_ROND points, fond de cuvette a la moitie"""
    from geo import extrusion, rot
    B = M @ rot("X", 11) @ rot("Y", 8); a = "anodise_gris"; t = lambda pr: _tour(B, [(k * r, z) for k, z in pr], N_BUSE, a)
    L = _tour(M, [(r, fond), (r * .94, .15), (r * .76, .16)], N_ROND, "alu_brosse") + _lentille(M, [(r * .76, .16), (r * .72, .03), (0, .03)], "noir_satin", vive=True)
    L += t([(.36, .02), (.36, .30)]) + t([(.36, .30), (.33, .38), (.27, .38)]) + t([(.27, .38), (.25, .15)]) + _lentille(B, [(r * .25, .15), (0, .15)], "noir_mat", n=N_BUSE)
    return L + _de_piece(extrusion([(-r * .26, -.045), (r * .26, -.045), (r * .26, .045), (-r * .26, .045)], .12, .34, fin=a).T(B))


def _cercle(M, r, z, n):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)[:, None]; return M[:3, 3] + r * (np.cos(t) * M[:3, 0] + np.sin(t) * M[:3, 1]) + z * M[:3, 2]


def _lentille(M, pr, fin, n=None, vive=False):
    """disque ferme : pr = [(rayon, z)..., (0, z)]. A trois termes, la couronne passe de n points au bord a n/2 a l'interieur : le contour vu reste rond sans payer le milieu. vive : arete franche entre la couronne et le fond"""
    n = n or N_ROND; w = M[:3, 2]; L = []; k = n if len(pr) == 2 else n // 2; zc = pr[-1][1]; (r1, z1) = pr[-2]; C = _cercle(M, r1, z1, k); o = M[:3, 3] + zc * w; plan = lambda P: np.stack([(P - M[:3, 3]) @ M[:3, 0], (P - M[:3, 3]) @ M[:3, 1]], 1) * IN
    ec = lambda P, dr, dz: _u((lambda q: (q @ np.eye(3)) - (q @ w)[:, None] * w)(P - M[:3, 3]) / np.maximum(np.linalg.norm(P - M[:3, 3], axis=1), 1e-9)[:, None] * dz + w * dr)          # normale d'un cone : dz vers le dehors, dr vers la cabine
    V = np.r_[C, o[None]]; N = np.r_[ec(C, r1, zc - z1) if r1 else C, w[None]]; F = np.array([(i, (i + 1) % k, k, -1) for i in range(k)])
    L.append((K.Maille(V, N, F, plan(V)), fin))
    if len(pr) == 3:
        r0, z0 = pr[0]; A = _cercle(M, r0, z0, n); dr, dz = r0 - r1, z1 - z0; Ni = ec(C, dr, dz); Ni = Ni if vive else _u(Ni + N[:k]); V = np.r_[A, C]; F = [f for i in range(k) for f in ((2 * i, 2 * i + 1, n + i, -1), (2 * i + 1, n + (i + 1) % k, n + i, -1), (2 * i + 1, (2 * i + 2) % n, n + (i + 1) % k, -1))]
        U = plan(V); U = U / np.maximum(np.linalg.norm(U, axis=1), 1e-9)[:, None] * np.r_[np.full(n, r1 * IN + math.hypot(dr, dz) * IN), np.full(k, r1 * IN)][:, None]; L.append((K.Maille(V, np.r_[ec(A, dr, dz), Ni], np.array(F), U), fin))
    return L


def _de_piece(p):
    """geo.Piece a faces planes -> [(Maille, finition)]"""
    L = []
    for f, u, m in zip(p.f, p.uv, p.m):
        P = np.asarray(p.v, float)[list(f)]; n = _u(sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1))); F = np.array([(0, i, i + 1, -1) for i in range(1, len(P) - 1)]) if len(P) != 4 else np.array([(0, 1, 2, 3)]); L.append((K.Maille(P, np.tile(n, (len(P), 1)), F, np.asarray(u, float) * IN), m))
    return L


'''+s[b:]
# assemblage des aerateurs et lampes de soute
a=s.index("    b = None\n    for x, a in BOUCHES:"); b=s.index('    aj(objet("CABINE_PLAFONNIERS"')
s=s[:a]+'''    b = []
    for x, a in BOUCHES:
        for s in (-1, 1): b += bouche(pose(q_toit(s * x, a)), R_BOUCHE)
    for s in (-1, 1): b += bouche(pose(q_toit(s * 6.6, -242.8)), 1.70, -.03)
    S6 = [(_pose_soute(CA, s), s) for s in (1, -1)]
    for m, s in S6: b += _tour(m, [(1.35, -.03), (1.19, .15), (1.0, .04)], N_ROND, "chrome")
    disques = [x for m, s in S6 for x in _lentille(m, [(1.03, .0), (.85, .10), (0, .14)], "eclairage")]
'''+s[b:]
r('aj(b, "CABINE_BOUCHES_AIR", "Aerateurs orientables du plafond et cerclages des lampes de soute", ec=(0, 4, 0), densite=.8)','aj(objet("CABINE_BOUCHES_AIR", b), "CABINE_BOUCHES_AIR", "Aerateurs orientables du plafond et cerclages des lampes de soute", ec=(0, 4, 0), densite=.8, ouvert=1)')
# grain
r('il couvre le bout des garnitures", ec=(0, 4, -4), densite=.6)','il couvre le bout des garnitures", ec=(0, 4, -4), densite=1.0, detail="GARNITURE")          # meme grain et meme finesse que les parois : meme matiere')
a=s.index('        q = []; piece = "VITRE_HUBLOT_CADRE_" + suf'); b=s.index('    for h in HUBLOTS + ("R2",): aj(_glace(')
s=s[:a]+'''        q = []; piece = "HUBLOT_JOINTS_" + suf
        for h in noms:
            pv, qb, v = geo_pave(h); q += geo_hublot(h) + pv; c = 1 if h[0] == "F" else -1; M = pose(qb, E_VITRE - .8, haut=(0, 0, c)); M[:3, 3] += v * 20 / IN; _etiq("pave_" + h.lower(), piece, M, 2.62, .68, "Reperes du reglage d'opacite du hublot", "[M] EB237652", plat="mediane")
        cl = "VITRE_HUBLOT_CADRE_" + suf; aj(objet(cl, [x for x in q if x[1] == CREME]), cl, "Encadrement de hublot : ebrasement clair tangent a la garniture, au meme grain", os_=os_, ec=(0, -8, 0), atlas=atl, densite=1.0, **gr)
        aj(objet(piece, [x for x in q if x[1] != CREME]), piece, "Hublot : cordon noir, gradins sombres, patte de reglage de la teinte (sans grain)", os_=os_, ec=(0, -8, 0), atlas=atl, densite=.8, ouvert=1)
'''+s[b:]
open(f,"w",encoding="utf-8",newline="\n").write(s)
