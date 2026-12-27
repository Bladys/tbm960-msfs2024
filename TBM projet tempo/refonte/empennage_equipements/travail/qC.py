def prise(c):
    """disque affleurant : face brossée, large biseau poli, deux trous percés de travers [P N14NX]."""
    k = PL.lisse(TR.carte_stat(c)); a, y = TR.STATIQUE[c]; co = 1 if c == "g" else -1; M = T.reperes(k, k.flanc([(a, y)], co))[0]; h = -co; t = [(.025, .26 * h), (-.045, -.28 * h)]; n, R, r, z = 40, .90, .815, .050
    K = Coque("alu_brosse"); L = [rond_de(q, .062, 10) for q in t] + [rond_de((0, 0), r, n)]; D = np.concatenate(L); I_ = K.pts(np.c_[D, np.full(len(D), z)]); K.dessus(D, I_, np.tile(K.UP, (len(D), 1)), [list(range(10)), list(range(10, 20)), list(range(20, 20 + n))])
    for i, q in enumerate(t): K.puits(I_[10 * i:10 * i + 10], q, .062, -.09, (4 + 2 * i, 0), fond="interieur_noir")
    K.fin = "alu_poli_ext"; K.tourne([(R, -.045), (R, .012), (r, z)], n, (0, 4)); return K.objet("EQ_STATIQUE_" + c.upper(), M), M


def trappe_elt():
    """panneau affleurant, loquet en deux parties, fond sombre de la fente et du loquet ; aucun dos : personne ne le voit."""
    k = TR.carte_elt(); q = lambda L_, R, e=0.0: T.decale(T.direct(T.arrondi(k.flanc(L_, -1), R, .08)), e); ar = [(-307.95, 17.80), (-306.93, 17.745), (-306.93, 18.395), (-307.95, 18.45)]; av = [(-306.87, 17.74), (-306.03, 17.69), (-306.03, 18.345), (-306.87, 18.39)]      # deux moities de meme hauteur sur les 960 (N14NX, N961PG, F-HAHF) ; en marche d'escalier sur les 900 et 940
    tr = [(-307.997, 17.763), (-305.985, 17.652), (-305.985, 18.383), (-307.997, 18.497)]
    o = T.tole("EQ_TRAPPE_ELT", k, TR.contour_elt(-TR.JEU), [q(tr, .21)], d0=-.06, d1=0.0, maille=(2.6, 3.2), biseau=.010, fin_chant="joint_noir", dos=False, bord=(1.6, 1.8)); f = T.moulure(k, TR.contour_elt(), [(-.12, -.055), (.16, -.055)], "joint_noir", boucle=False, bord=(1.6, 1.8)); f.sens = True; L = []      # chants noirs : la fente est un trait fin et sombre sur F-HAHF
    L.append(T.tole("EQ_LOQUET_AR", k, q(ar, [.17, .04, .04, .17]), d0=-.055, d1=.006, maille=(1.2, 1.4), biseau=.014, fin="inox_poli", dos=False)); L.append(T.tole("EQ_LOQUET_AV", k, q(av, [.04, .17, .17, .04]), d0=-.055, d1=.010, maille=(1.2, 1.4), biseau=.018, fin="inox_poli", dos=False))
    b = T.tole("EQ_LOQUET_FOND", k, q([(-308.16, 17.62), (-305.83, 17.49), (-305.83, 18.54), (-308.16, 18.66)], .10), d0=-.10, d1=-.058, maille=(3.0, 3.0), biseau=.01, fin="interieur_noir", dos=False); return o, f, L, b


# @apres doux
def bord_grille(e=0.0, pas=.42):
    """contour de la plaque à ouïes : celui du trou de la peau, moins serré."""
    return T.decale(T.direct(T.arrondi(TR.carte_grille().flanc(TR.GRILLE, -1), TR.R_GRILLE, pas)), e)




def grille(ep=.05, d1=.055):
    """plaque et dix ouïes d'un seul tenant : domaine plat triangulé autour de dix fenêtres, petite grille régulière dans chaque fenêtre, tranche de la tôle le long des fentes et du bord. Pas de dos, sauf un voile noir sous chaque ouïe : on l'aperçoit en regardant par la fente."""
    k = PL.lisse(TR.carte_grille()); C = T.serre(T.propre(bord_grille()), 2.4, 2.4); Ci = T.decale(C, -.022); c0 = Ci.mean(0); Ci = c0 + (Ci - c0) * (1 + 8e-6 * ((Ci - c0) ** 2).sum(1, keepdims=True)); U0, U1 = k.flanc(HAUTS, -1), k.flanc(BASF, -1); q = OUIE; G = []; LV = []
    for g in (slice(0, 5), slice(5, 10)):
        A, B = U0[g], U1[g]; E = np.polyfit(np.arange(5), A, 1)[0] / 2 + np.polyfit(np.arange(5), B, 1)[0] / 2; v = (B - A).mean(0); o = (A - np.arange(5)[:, None] * E).mean(0); l = np.linalg.norm(v); ev = v / l; es = np.array([ev[1], -ev[0]]); es = es * np.sign(es @ E)      # chaque ouie est un rectangle, decale le long de la fente
        pas = np.array([0, .28, .60, 1]); lignes = np.r_[q["b0"] * pas, [(q["b0"] + l - q["b1"]) / 2], l - q["b1"] * pas[::-1]]; w = q["pied"] - q["plat"]; cols = q["plat"] + w * np.array([0, .36, .68, 1])
        H = lambda s, z, w=w, l=l: q["h"] * (sum(np.maximum(doux(u), 1e-5) ** -5 for u in ((q["pied"] - s) / w, z / q["b0"], (l - z) / q["b1"])) - 2) ** -.2      # dos, bout haut, bout bas : raccords adoucis
        lip = q["fente"] + (q["lip"] - q["fente"]) * H(np.full(len(lignes), q["lip"]), lignes) / q["h"]; r = q["fente"] / 2; an = np.linspace(PI, 0, 5)[1:-1]
        for i in range(5):                                                      # fenetre de l'ouie dans la plaque, puis ses noeuds (lignes, colonnes)
            pt = lambda s, z, oi=o + i * E, es=es, ev=ev: oi + np.asarray(s, float)[..., None] * es + np.asarray(z, float)[..., None] * ev
            cz = lambda c, l=l: .0012 * 4 * (c - q["fente"]) * (q["pied"] - c) / (q["pied"] - q["fente"]) ** 2; cs = lambda z, l=l: .0012 * 4 * z * (l - z) / l ** 2      # cotes cintres d'un millieme vers la plaque : pas de triangle plat entre points alignes
            G.append(np.array([pt(0.0, 0.0)] + [pt(r + r * math.cos(x), -r * math.sin(x)) for x in an] + [pt(c, -cz(c)) for c in np.r_[q["fente"], cols]] + [pt(cols[-1] + cs(z), z) for z in lignes[1:-1]] + [pt(c, l + cz(c)) for c in np.r_[q["fente"], cols][::-1]] + [pt(r + r * math.cos(x), l + r * math.sin(x)) for x in an[::-1]] + [pt(-cs(z), z) for z in np.linspace(l, 0, 4)[:-1]]))
            S_ = np.c_[lip, np.tile(cols, (len(lignes), 1))]; Z = np.tile(lignes[:, None], (1, S_.shape[1])); h = H(S_, Z); h[0] = h[-1] = 0; h[:, -1] = 0; e = 1e-3; dn = [(H(S_ + e, Z) - H(S_ - e, Z)) / (2 * e), (H(S_, Z + e) - H(S_, Z - e)) / (2 * e)]; LV.append((pt(S_, Z), h, dn, es, ev))
    V2, Tr, bo, _ = T.triangule(Ci - c0, [w_ - c0 for w_ in G], (3.0, 3.6)); V2 = V2 + c0; UV2 = np.zeros((len(V2) + 2000, 2)) + 1e6; UV2[:len(V2)] = V2; nu = len(V2); hh = [0.0] * len(V2); FA = [tuple(int(i) for i in f) for f in Tr]; ND = {}; VO = []      # ND : pente (u, a) au noeud, par face d'ouie
    for P, h, (hs, hz), es, ev in LV:
        det = es[0] * ev[1] - es[1] * ev[0]; I = np.empty(h.shape, int); n0, n1 = h.shape
        for i in range(n0):
            for j in range(n1):
                e_ = np.abs(UV2[:nu] - P[i, j]).max(1); x = int(np.argmin(e_))                 # couture par proximite : la triangulation rend des points en simple precision
                if e_[x] > .004: x = nu; UV2[nu] = P[i, j]; nu += 1; hh.append(float(h[i, j]))
                I[i, j] = x; gu = (hs[i, j] * ev[1] - hz[i, j] * es[1]) / det, (-hs[i, j] * ev[0] + hz[i, j] * es[0]) / det; ND[x] = gu
        VO.append((I, det))
        for i in range(n0 - 1):
            for j in range(n1 - 1):
                a, b, c, d_ = I[i, j], I[i, j + 1], I[i + 1, j + 1], I[i + 1, j]; m = [(a, b, c), (a, c, d_)] if i >= n0 // 2 else [(a, b, d_), (b, c, d_)]
                if det < 0: m = [x[::-1] for x in m]
                FA += [tuple(int(z) for z in x) for x in m]
    UV2 = UV2[:nu]; hh = np.array(hh); X0, N0 = k.point(UV2), k.normale(UV2); eu = k.point(UV2 + (.02, 0)) - X0; ea = k.point(UV2 + (0, .02)) - X0; eu /= np.linalg.norm(eu, axis=1, keepdims=True); ea /= np.linalg.norm(ea, axis=1, keepdims=True); NL = N0.copy()
    for i, (gu, ga) in ND.items(): NL[i] = N0[i] - gu * eu[i] - ga * ea[i]
    NL /= np.linalg.norm(NL, axis=1, keepdims=True); plat = len(Tr); n = nu; haut = X0 + (d1 + hh)[:, None] * N0; b0 = [int(i) for i in bo[0]]; K = Coque("alu_poli_ext"); K.pts(haut)
    for t_, f in enumerate(FA): K.face(f, [N0[i] if t_ < plat else NL[i] for i in f], [UV2[i] + (20, 300) for i in f])
    # ---- tranche : le long du bord, arete cassee puis flanc ; le long des fentes, epaisseur de la tole
    cote = {}
    for f in FA:
        for i in range(3): cote[(f[i], f[(i + 1) % 3])] = cote.get((f[i], f[(i + 1) % 3]), 0) + 1
    libre = [(a, b) for (a, b) in cote if (b, a) not in cote]; suiv = dict(libre)
    if len(suiv) != len(libre) or max(cote.values()) > 1: raise RuntimeError("grille : couture ratee (%d aretes libres, %d departs, %d aretes doublees)" % (len(libre), len(suiv), sum(v > 1 for v in cote.values())))
    ext = np.array(T.decale(UV2[b0], .022)); Xe, Ne = k.point(ext), k.normale(ext); ie = {b: i for i, b in enumerate(b0)}; e1, e2 = K.pts(Xe + (d1 - .022) * Ne), K.pts(Xe - .012 * Ne); W = np.array(haut) - ep * NL; bas = {}; vus = set(); dec = 60.0
    for d0 in list(suiv):
        if d0 in vus: continue
        L_ = [d0]; vus.add(d0)
        while suiv[L_[-1]] != d0: L_.append(suiv[L_[-1]]); vus.add(L_[-1])
        s = 0.0; ex = L_[0] in ie
        if not ex:
            for a in L_: bas[a] = K.pts([W[a]])[0]
        for a, b in zip(L_, L_[1:] + L_[:1]):
            lg = float(np.linalg.norm(haut[b] - haut[a])); B_ = [((a, b), (e1[ie[a]], e1[ie[b]])), ((e1[ie[a]], e1[ie[b]]), (e2[ie[a]], e2[ie[b]]))] if ex else [((a, b), (bas[a], bas[b]))]
            for r_, ((i, j), (i2, j2)) in enumerate(B_):
                no = np.cross(K.v[i] - K.v[j], K.v[i2] - K.v[i]); no = no / max(np.linalg.norm(no), 1e-9); K.face((j, i, i2, j2), [no] * 4, [(20 + s + lg, 300 + dec + .05 * r_), (20 + s, 300 + dec + .05 * r_), (20 + s, 300 + dec + .05 * r_ + .05), (20 + s + lg, 300 + dec + .05 * r_ + .05)])
            s += lg
        dec += .2
    # ---- voile noir sous les ouies, tourne vers la fente
    K.fin = "interieur_noir"
    for q_, (I, det) in enumerate(VO):
        g = I[np.ix_(range(9), [0, 2, 4])]; J = [K.pts(np.array(haut)[r] - .92 * ep * NL[r]) for r in g]
        for i in range(8):
            for j in range(2): f = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; f = f[::-1] if det < 0 else f; K.face([J[a][b] for a, b in f], [-NL[g[a, b]] for a, b in f], [UV2[g[a, b]] * (-1, 1) + (80 + 2 * q_, 300) for a, b in f])
    return K.objet("EQ_GRILLE"), k



def caisson_grille():
    """caisson noir derrière la grille : parois et fond, vus de l'intérieur."""
    k = TR.carte_grille(); p = T.moulure(k, bord_grille(-.36, .6), [(0, -1.60), (0, -.03)], "interieur_noir", boucle=False, bord=(2.5, 2.5)); p.sens = True; return p, T.tole("EQ_GRILLE_FOND", k, bord_grille(-.35, .6), d0=-1.64, d1=-1.60, maille=(5, 5), biseau=.01, fin="interieur_noir", dos=False, bord=(3, 3))


def ram_air():
    """toile à mailles de 6,35 mm en fil noirci de 1,2 mm, tendue sous le bord du trou, et conduit noir. Pas des mailles compté sur un TBM 850 ;
    teinte sombre : le disque est noir ou gris foncé sur les 900, 940, 960 et 980, même vu à 10 degrés du plan de la tôle (un fil couleur de peau y paraîtrait clair). Fils droits à dessus rond : la vague du tissage (0,6 mm) ne se voit pas."""
    k = PL.lisse(TR.carte_ram()); M = T.reperes(k, k.dessus([(TR.RAM["x"], TR.RAM["a"])]))[0]; R = TR.RAM["R"]; pas, r, z0, Rm = .25, .0235, -.085, R + .035; w = np.radians([-84, -28, 28, 84]); s, c = np.sin(w), np.cos(w); K = Coque("acier_phosphate")
    for d in (0, 1):
        for i in range(-4, 5):
            l = math.sqrt(Rm * Rm - (i * pas) ** 2); e = lambda x, y, z: (x, y, z) if d == 0 else (-y, x, z); L = [K.pts([e(x, i * pas + r * a, z0 + (r if d == 0 else -r) + r * b) for a, b in zip(s, c)]) for x in (-l, l)]; n = [np.array(e(0, a, b)) for a, b in zip(s, c)]
            for j in range(3): K.face((L[0][j], L[1][j], L[1][j + 1], L[0][j + 1]), (n[j], n[j], n[j + 1], n[j + 1]), [(-l + 6 * d, i + .02 * j), (l + 6 * d, i + .02 * j), (l + 6 * d, i + .02 * j + .02), (-l + 6 * d, i + .02 * j + .02)])
    q = Coque("interieur_noir"); q.tourne([(0, -1.3), (R + .04, -1.3), (R + .04, -.02)], 28, (0, 0), dedans=True); return K.objet("EQ_RAM_AIR", M), q.objet("EQ_RAM_AIR_CONDUIT", M)


def rivet(r=.1165):
    """rivet aveugle de 3,2 mm : collerette bombée de 5,9 mm, trou de tige sombre [M] plaque de N14NX vue de près."""
    K = Coque("alu_brosse"); K.tourne([(r, 0), (r * .77, .030), (r * .40, .037)], 10, (0, 0), lisse=True); K.fin = "fond_vis"; K.tourne([(r * .40, .037), (0, .037)], 10, (0, 1)); return K


def plaque(nom, theta0, a, y, l, h, cote, r=.10, fin="plaque_alu", ep=.040, bx=.20, by=.19):
    """plaque mince rectangulaire posée sur la peau du flanc, bords horizontaux ; rivets à bx et by des bords. Rend l'objet et les repères de ses quatre rivets."""
    k = PL.Carte(theta0); M = lisible(y, a, cote); q = lambda C: k.de_points(en_h(M, np.c_[C, np.zeros(len(C))])); p = T.tole(nom, k, T.direct(q(np.array(rect(l, h, r, pas=30)))), d0=-.022, d1=ep, maille=(1.8, 2.4), biseau=.012, fin=fin, dos=False, bord=(1.4, 2.2)); PL.recale(p)
    return p, list(T.reperes(k, q(np.array([(sx * (l / 2 - bx), sy * (h / 2 - by)) for sx in (1, -1) for sy in (1, -1)])), ep))
