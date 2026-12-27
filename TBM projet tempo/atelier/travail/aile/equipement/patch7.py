import os
FD = os.environ["FDW"]
f = FD + "/pieces_aile_equipement.py"; s = open(f, encoding="utf8").read()
def rempl(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
# 1. cordon : stations choisies d'après la courbure (Douglas-Peucker), au plus 1,6 in
rempl("""def cordon():
""", """def stations(P, tol, dmax):
    \"\"\"indices des points à garder d'une ligne 3D : écart à la corde au plus tol, pas au plus dmax\"\"\"
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; G = [(0, len(P) - 1)]; K = {0, len(P) - 1}
    while G:
        a, b = G.pop()
        if b - a < 2: continue
        t = norme(P[b] - P[a]); d = P[a:b + 1] - P[a]; e = np.linalg.norm(d - (d @ t)[:, None] * t, axis=1); i = a + int(e.argmax())
        if e.max() <= tol:
            if s[b] - s[a] <= dmax: continue
            i = int(np.clip(np.searchsorted(s, (s[a] + s[b]) / 2), a + 1, b - 1))
        K.add(i); G += [(a, i), (i, b)]
    return np.array(sorted(K))


def cordon():
""")
rempl("""C1 = contour_mastic(H); s = T.longueur(C, False); g = [0.0]
    while g[-1] < s[-1]: v = np.interp(g[-1], s, C[:, 1]); g.append(g[-1] + (.8 if v < -2 else .40 if v < 1.6 else 1.7 if v < 15 else .95 if v < 20 else .32))
    i = np.unique(np.searchsorted(s, np.array(g) * s[-1] / g[-1]).clip(0, len(s) - 1)); t = np.gradient""", """C1 = contour_mastic(H); i = stations(PEAU.point(C1, H), .010, 1.6); t = np.gradient""")
# 2. radome à 48 facettes
rempl('R = revolution(prof, 40, "antenne_noire"', 'R = revolution(prof, 48, "antenne_noire"')
# 3. purges allégées
rempl('cuv = T.moulure(PEAU, D(cercle(0, 0, 1.16, 20)), [(-.14, -.04), (.12, -.04), (.10, .012), (-.14, .016)], "anodise_noir"); br = revolution([(-.05, 1.06), (.012, 1.06), (.030, 1.03), (.030, .64), (.018, .40)], 20, "alu_noir_fond"); jo = revolution([(.02, .580), (.066, .560), (.066, .525), (.02, .49)], 16, "joint_noir")',
      'cuv = T.moulure(PEAU, D(cercle(0, 0, 1.16, 20)), [(.12, -.04), (.10, .012), (-.14, .016)], "anodise_noir"); br = revolution([(-.05, 1.06), (.026, 1.04), (.030, .64), (.018, .40)], 20, "alu_noir_fond"); jo = revolution([(.02, .580), (.066, .545), (.02, .49)], 16, "joint_noir")')
rempl('vis = T.seme(revolution([(.02, .088), (.046, .070), (.036, 0)], 7, "visserie", seuil=60)', 'vis = T.seme(revolution([(.02, .088), (.046, .070), (.036, 0)], 6, "visserie", seuil=60)')
# 4. joint du bouchon, plaque de terre
rempl('joint = revolution([(-.18, rt - .24), (-.065, rt - .24), (-.065, rt - .015), (-.18, rt - .015)], 28, "gris_boitier", ferme=True)', 'joint = revolution([(-.18, rt - .20), (-.065, rt - .24), (-.065, rt - .015)], 28, "gris_boitier", ferme=True)')
rempl("[0, .30, .30, 0], 18), -.05, .05, .02, \"alu_brosse\", bas=.02, trous=[cercle(l / 2 - .62, h * .55, .14, 14)])", "[0, .30, .30, 0], 23), -.05, .05, .02, \"alu_brosse\", bas=.02, trous=[cercle(l / 2 - .62, h * .55, .14, 12)])")
rempl('prise = tube(-.075, .075, .10, .185, 14, "inox", .015)', 'prise = tube(-.075, .075, .10, .185, 12, "inox", .015)')
# 5. pitot : tube coudé par sections, reflets propres sur le chrome
rempl("""def pitot():
""", """def tube_pitot(prof, r, tip, z0=.90, conge=.28, coude=1.15, xc=3.20, m=8):
    \"\"\"tube AN5812 par sections : profil d'aile en haut, section qui pivote autour du congé avant et devient ronde, tube, nez conique percé. Rend la pièce et la ligne du dessous (dos du coude)\"\"\"
    px, pz = .9575 + conge, prof - r - conge; q = np.radians(np.linspace(0, 90, 60)); O = np.array([(-.9575, -9.0)] + [(-.9575 + coude * (1 - math.cos(a)), prof + r - coude * (1 - math.sin(a))) for a in q] + [(9.0, prof + r)]); t = (1 - np.cos(np.linspace(0, PI, m + 1))) / 2; e0 = np.interp(t, PROFIL_AN[:, 0] / PROFIL_AN[-1, 0], PROFIL_AN[:, 1] / 2); e1 = r * 2 * np.sqrt(np.clip(t * (1 - t), 0, None)); S, fi = [], []
    def sec(o, d, a, b, k):      # points d'une section : o + d.rho (plan de symétrie), demi-épaisseur en Y ; aller par +Y, retour par -Y
        w = (1 - k) * e0 + k * e1; c = o + d * (a + (b - a) * t)[:, None]; return np.vstack([np.stack([c[:, 0], w, c[:, 1]], 1), np.stack([c[1:-1, 0], -w[1:-1], c[1:-1, 1]], 1)[::-1]])
    def dehors(d):      # distance du pivot au contour extérieur du coude, dans la direction d
        for A, B in zip(O[:-1], O[1:]):
            M2 = np.stack([d, A - B], 1); D_ = np.linalg.det(M2)
            if abs(D_) < 1e-9: continue
            u, v = np.linalg.solve(M2, A - np.array([px, pz]))
            if u > 0 and -1e-9 <= v <= 1 + 1e-9: return u
    S.append(sec(np.array([px, z0]), np.array([-1.0, 0.0]), conge, conge + 1.915, 0.0))
    for g in (0, 14, 28, 42, 56, 73, 90): a = math.radians(g); d = np.array([-math.cos(a), math.sin(a)]); k = g / 90; S.append(sec(np.array([px, pz]), d, conge, dehors(d), k * k * (3 - 2 * k)))
    rond = lambda x, R: np.vstack([np.stack([np.full(m + 1, x), R * np.sin(np.linspace(0, PI, m + 1)), prof - R * np.cos(np.linspace(0, PI, m + 1))], 1), np.stack([np.full(m - 1, x), -R * np.sin(np.linspace(0, PI, m + 1))[1:-1], prof - R * np.cos(np.linspace(0, PI, m + 1))[1:-1]], 1)[::-1]])
    S += [rond(xc, r), rond(tip - .625, r), rond(tip - .02, .165), rond(tip, .145), rond(tip - .01, .118), rond(tip - .42, .118)]; X = np.array(S); n, c_ = X.shape[:2]; V = np.vstack([X.reshape(-1, 3), X[0].mean(0)[None], X[-1].mean(0)[None]]); dec = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=2).mean(1))]; FA, U = [], []
    for i in range(n - 1):
        ab = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([X[1], X[1][:1]]), axis=0), axis=1))]; mat = "chrome" if i < 8 else "acier_chaud" if i < n - 2 else "interieur_noir"
        for j in range(c_): l = (j + 1) % c_; FA.append((i * c_ + j, i * c_ + l, (i + 1) * c_ + l, (i + 1) * c_ + j)); U.append([(ab[j], dec[i]), (ab[j + 1], dec[i]), (ab[j + 1], dec[i + 1]), (ab[j], dec[i + 1])]); fi.append(mat)
    for j in range(c_): l = (j + 1) % c_; FA.append((n * c_, l, j)); U.append([(9.0, 0), (9 + X[0][l, 1], X[0][l, 0]), (9 + X[0][j, 1], X[0][j, 0])]); fi.append("chrome"); FA.append((n * c_ + 1, (n - 1) * c_ + j, (n - 1) * c_ + l)); U.append([(9.0, 4), (9 + X[-1][j, 1], 4 + X[-1][j, 2] - prof), (9 + X[-1][l, 1], 4 + X[-1][l, 2] - prof)]); fi.append("interieur_noir")
    return garde_sens(lisse(Piece().ajoute(V, FA, U, fi), 38)), X[:, m]


def pitot():
""")
a = s.index("    mt = c.inter(c.prisme(profil_mat(1.0)"); b = s.index("    trous = somme([revolution([(0, .055), (.004, 0)]")
s = s[:a] + "    tb, dos = tube_pitot(prof, r, tip); tb = tb.T(M); pc = (dos[4] + dos[5]) / 2; nc = norme(np.cross((0, 1, 0), dos[5] - dos[4])); nc = nc * np.sign(nc[2])\n" + s[b:]
rempl("cote_ = F.adouci([(-.95, .6), (.96, .6), (.96, prof + r), (-.95, prof + r)], [.02, .02, .02, 1.15], 12)\n", "\n")
rempl("Mxz = np.eye(4); Mxz[:3, 0], Mxz[:3, 1], Mxz[:3, 2] = (1, 0, 0), (0, 0, 1), (0, -1, 0); r = PI_", "r = PI_")
rempl("(((1.9, 0, prof + r - .001), (0, 0, 1)), ((-.40, 0, prof + r - 1.15 + 1.15 * math.cos(math.asin(.60 / 1.15)) - .002), (-.60, 0, .98)))", "(((1.9, 0, prof + r - .001), (0, 0, 1)), (tuple(pc - .001 * nc), tuple(nc)))")
rempl('fond = extrusion(cercle(0, 0, .112, 10), 0, .02, fin="interieur_noir").T(M @ F.repere((tip - .40, 0, prof), (1, 0, 0), (0, 1, 0)))', 'fond = Piece()')
rempl("dict(p=trous + fond, nom", "dict(p=trous, nom"); rempl("; fond = Piece()", "")
# 6. étiquettes coupées en bandes planes : la peau est assez plate sur la largeur d'une bande
rempl("""    e("eq_jet_arriere", bx, ba - 3.42, "h", (1, 0, 0), 5.6, 1.50, "Marquage « JET FUEL ONLY » autour du bouchon", "[O] dessin du manuel, redessiné"); e("eq_jet_avant", bx, ba + 3.42, "h", (1, 0, 0), 5.6, 1.50, "Marquage « JET A1 - JP4 » autour du bouchon", "[O] dessin du manuel, redessiné")
    e("eq_placard_carburant", 208.65, -149.1, "h", (1, 0, 0), 5.5, 2.10, "Plaquette du carburant : type, capacité, additif", "[O] manuel, redessinée")
""", """    # bandes de moins de 1,1 in de corde : la peau y est plane à .002 in près, chaque bande tient en un seul carreau (« _1 » vers l'arrière)
    for k, da in ((1, -1), (2, 1)):
        e("eq_jet_arriere_%d" % k, bx, ba - 3.42 + da * .37, "h", (1, 0, 0), 5.6, .76, "Marquage « JET FUEL ONLY » autour du bouchon, bande %d" % k, "[O] dessin du manuel, redessiné"); e("eq_jet_avant_%d" % k, bx, ba + 3.42 + da * .37, "h", (1, 0, 0), 5.6, .76, "Marquage « JET A1 - JP4 » autour du bouchon, bande %d" % k, "[O] dessin du manuel, redessiné")
        e("eq_placard_carburant_%d" % k, 208.65, -149.1 + da * .52, "h", (1, 0, 0), 5.5, 1.06, "Plaquette du carburant : type, capacité, additif, bande %d" % k, "[O] manuel, redessinée")
""")
open(f, "w", encoding="utf8").write(s)
f = FD + "/dessins_aile_equipement.py"; s = open(f, encoding="utf8").read()
rempl("""def lettre(i, x, y, t, p""", """def bandes(i, dossier, nom, teinte, h):
    \"\"\"coupe une toile en deux bandes de h pouces, la première en haut (vers l'arrière de l'avion) ; elles se recouvrent un peu au milieu\"\"\"
    k = round(h * PPP) * E; fini(i.crop((0, 0, i.width, k)), dossier, nom + "_1", teinte); fini(i.crop((0, i.height - k, i.width, i.height)), dossier, nom + "_2", teinte)


def lettre(i, x, y, t, p""")
rempl('fini(i, dossier, "eq_jet_arriere", NOIR)', 'bandes(i, dossier, "eq_jet_arriere", NOIR, .76)'); rempl('fini(i, dossier, "eq_jet_avant", NOIR)', 'bandes(i, dossier, "eq_jet_avant", NOIR, .76)'); rempl('fini(i, dossier, "eq_placard_carburant", BLANC)', 'bandes(i, dossier, "eq_placard_carburant", BLANC, 1.06)')
open(f, "w", encoding="utf8").write(s)
