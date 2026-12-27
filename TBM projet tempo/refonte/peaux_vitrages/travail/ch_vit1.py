# -*- coding: utf-8 -*-
# pieces_fus_vitrage : ma partie (pare-brise, glaces laterales, hublots) ; issue_* intacts
L = []
def r(a, b): L.append((a, b))

r('''Mesures : photos redressees dans la carte de chaque ouverture (N330KT, F-HAHF, N961PG calees ; TBM 960 et 980 de face, calees par moi). Profondeurs des encadrements : parallaxe entre deux photos. Vis du cadre au pas de 50 mm (1,97 in)."""
''', '''Mesures : photos redressees dans la carte de chaque ouverture (N330KT, F-HAHF, N961PG calees ; TBM 960 et 980 de face, calees par moi). Profondeurs des encadrements : parallaxe entre deux photos. Vis du cadre au pas de 50 mm (1,97 in).
Vis et mastic du cadre : decalcomanies de relief (planche commun/tole, lettre H), donc de la couleur de la peinture dessous. Joints des glaces et filets des hublots : bandes opaques nettes (planche commun/bandes, lettre R), les memes dans toutes les livrees."""
''')
r('''import cotes_fuselage as F

J = F.JEU; G_, D_ = 1, -1
K0 = T.Carte(0)                                   # carte du toit et du pare-brise : u vers la droite de l'avion (u = -x pres de l'axe)
''', '''import cotes_fuselage as F
import maille_peau as MP
import bandes_lisses as BL
import rubans as RB

J = F.JEU; G_, D_ = 1, -1
K0 = BL.Carte(0)                                  # carte du toit et du pare-brise : u vers la droite de l'avion (u = -x pres de l'axe) ; elle suit la surface lisse, celle des toles maillees
''')
# ------------------------------------------------------------------ outils
r('''# ================================================================== outils : contours
def leger(''', '''# ================================================================== outils : contours
def contour(nom, e=0.0):
    """contour commun d'une ouverture de la peau avant, dans sa carte posee sur la surface lisse"""
    k, c = F.contour(nom, e); return BL.lisse(k), c


def leger(''')
r('''# ================================================================== outils : vis posees sur la tole maillee
_TOLES = {}


def _arbre(quoi):
    """facettes reelles de la tole sur laquelle on pose vis et mastic : "peau" (troncon avant), "porte" (porte pilote) ou un objet garde par garde(). Les facettes de la peau s'ecartent de la surface exacte (jusqu'a .12 in dans le creux de la couture) : sans cela les vis y seraient noyees."""
    if quoi not in _TOLES:
        try:
            import bpy
            if quoi == "peau": m = importlib.import_module("pieces_fus_peau"); O = [m.panneau_peau("_essai_vitrage_" + c, "AV", c) for c in "GD"]
            else: m = importlib.import_module("pieces_fus_porte_pilote"); O = [d["p"] for d in m.porte_tole()]
            _TOLES[quoi] = _bvh(O)
            for o in O: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        except Exception as x:
            print("  tole", quoi, "non lue, vis posees sur la surface exacte :", repr(x)[:160]); _TOLES[quoi] = None
    return _TOLES[quoi]


def _bvh(O):
    from mathutils.bvhtree import BVHTree
    V, Q, n = [], [], 0
    for o in O:
        me = o.data; v = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) / F.IN; V.append(np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)); Q += [tuple(i + n for i in p.vertices) for p in me.polygons]; n += len(v)
    return BVHTree.FromPolygons(np.concatenate(V).tolist(), Q)


def hauteur(quoi, P, N, l=.8):
    """hauteur de la tole maillee au-dessus des points P de la surface exacte (normales N)"""
    A = _arbre(quoi); z = np.zeros(len(P))
    if A is not None:
        for i, (p, n) in enumerate(zip(P, N)):
            h = A.ray_cast((p + n * l).tolist(), (-n).tolist(), 2 * l)
            if h[0] is not None: z[i] = l - h[3]
    return z


def vis(d=.40, h=.011, n=12, fin="vis_peinte"):
    """Tete fraisee affleurante, de la couleur de la tole : un fin cerne gris (jeu de la fraisure, .02 in), la tete, puis l'empreinte cruciforme peu contrastee ; 2 n triangles. La tole n'est pas percee sous les vis : la tete n'en depasse que de .3 mm [P] N330KT, F-HAHF, 960 et 980 de face"""
    A = 2 * math.pi * (np.arange(n) + .5) / n; rond = lambda r, z: [(r * math.cos(t), r * math.sin(t), z) for t in A]; a, b = .29 * d, .062 * d; bras = lambda p, q, z: [(-p, -q, z), (p, -q, z), (p, q, z), (-p, q, z)]
    E = rond(d / 2, h - .007) + rond(d / 2 - .02, h) + bras(a, b, h + .002) + bras(b, a, h + .003); Q = [tuple(range(n)), tuple(range(n, 2 * n)), tuple(range(2 * n, 2 * n + 4)), tuple(range(2 * n + 4, 2 * n + 8))]
    return Piece().ajoute(E, Q, [[E[p][:2] for p in f] for f in Q], ["gris_boitier", fin, "soute_gris", "soute_gris"])


def seme(K, P, d=.40, quoi="peau", n=12):
    """vis aux points (u, a) de la carte K, couchees sur les facettes de la tole ; empreintes tournees au hasard, toujours pareil"""
    P = np.asarray(P, float).reshape(-1, 2); g = np.random.RandomState(960 + len(P)).uniform(0, 90, len(P)); v = vis(d, n=n); M = T.reperes(K, P, 0.0); w = np.arange(8) * math.pi / 4; o = np.c_[np.r_[0, .52 * d * np.cos(w)], np.r_[0, .52 * d * np.sin(w)], np.zeros(9)]
    Q = M[:, None, :3, 3] + np.einsum("kij,lj->kli", M[:, :3, :3], o); N = np.repeat(M[:, None, :3, 2], 9, 1); z = hauteur(quoi, Q.reshape(-1, 3), N.reshape(-1, 3)).reshape(-1, 9); A = np.c_[np.ones(9), o[:, :2]]; c = np.linalg.lstsq(A, z.T, rcond=None)[0]; r = (z.T - A @ c).max(0); L = []
    for i, m in enumerate(M):
        n = np.array([-c[1, i], -c[2, i], 1.0]); n /= np.linalg.norm(n); x = np.array([1.0, 0, 0]) - n[0] * n; x /= np.linalg.norm(x); q = np.eye(4); q[:3, 0], q[:3, 1], q[:3, 2] = x, np.cross(n, x), n; q[2, 3] = c[0, i] + r[i]; L.append(v.T(m @ q @ rot("Z", g[i])))
    return somme(L)


def coque(p, nom):
    """objet Blender d'un maillage sans fond (tetes de vis) : le recalcul des normales de geo.en_maillage retourne au hasard des coques ouvertes (17 vis du pare-brise sur 150) ; le sens ecrit par seme est le bon, on le garde"""
    return objet(p, nom, recalcul=False)


def filet(K, C, l=.06, h=.014, plat=True, fin="gris_boitier", quoi="peau", ecart=.009, lmax=3.4):
    """trait de joint gris fonce (ou cordon de mastic : plat=False) le long de la ligne ouverte C, coins vifs gardes, couche sur les facettes de la tole avec le moins de stations possible : la corde reste a moins de ecart de la ligne, son dos au-dessus de la tole et son pied dedans. l : demi-largeur (nombre, ou une valeur par point de C) ; h : hauteur ; plat : simple ruban a flancs rentrants, pour les joints fins"""
    C = np.asarray(C, float); L = T.longueur(C, False); t = np.diff(C, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); an = np.abs(np.arctan2(t[:-1, 0] * t[1:, 1] - t[:-1, 1] * t[1:, 0], (t[:-1] * t[1:]).sum(1))); co = [0] + (1 + np.nonzero(an > .22)[0]).tolist() + [len(C) - 1]; s, vif = [], [0]
    for i, j in zip(co[:-1], co[1:]): n = max(1, int((L[j] - L[i]) / .12)); s.append(L[i] + (L[j] - L[i]) * np.arange(n) / n); vif.append(vif[-1] + n)
    s = np.r_[np.concatenate(s), L[-1]]; Q = T.au_long(C, s, False); lo = np.interp(s, L, np.broadcast_to(np.asarray(l, float), len(C))); t = np.diff(Q, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.stack([t[:, 1], -t[:, 0]], 1); n0, n1 = np.r_[n[:1], n], np.r_[n, n[-1:]]; W = (n0 + n1) / np.maximum(1 + (n0 * n1).sum(1), .5)[:, None]
    N = K.normale(Q); P = K.point(Q); z = np.stack([hauteur(quoi, K.point(Q + (e * lo)[:, None] * W), K.normale(Q + (e * lo)[:, None] * W)) for e in (-1, 0, 1)]); hi, ba = z.max(0), z.min(0); X_ = P + hi[:, None] * N; B = K.point(Q + .05 * W) - P; B /= np.linalg.norm(B, axis=1, keepdims=True); I = [0]
    while I[-1] < len(Q) - 1:
        i = I[-1]; j = i + 1; fin_ = min(v for v in vif if v > i)
        while j < fin_ and s[j + 1] - s[i] <= lmax:
            k = np.arange(i + 1, j + 1); f = ((s[k] - s[i]) / (s[j + 1] - s[i]))[:, None]; v = X_[i] + f * (X_[j + 1] - X_[i]) - P[k]; d = (v * N[k]).sum(1)
            if np.abs((v * B[k]).sum(1)).max() > ecart or (d - hi[k]).min() < -.55 * h or (d - ba[k]).max() > .038: break
            j += 1
        I.append(j)
    e, d = ((-1, 1, 0), (h, h, -.05)) if plat else ((-1, -.62, .62, 1), (-.05, h, h, -.05)); I = np.array(I); return couronne(K, Q[I][:, None] + (lo[I][:, None] * [e])[..., None] * W[I][:, None], hi[I][:, None] + [d], fin, ferme=False)      # flancs raides : largeur vue constante malgre les facettes
''', '''# ================================================================== outils : tole reelle, vis et mastic en relief, joints en bandes opaques
_TOLES = {}


def _sol(quoi):
    """facettes du dehors de la tole qui porte vis, mastic et levres : "peau" (troncon avant), "porte" (porte pilote) ou un objet garde sous ce nom"""
    if quoi not in _TOLES:
        import bpy
        if quoi == "peau": m = importlib.import_module("pieces_fus_peau"); O = [m.panneau_peau("_essai_vitrage_" + c, "AV", c) for c in "GD"]
        else: m = importlib.import_module("pieces_fus_porte_pilote"); O = [d["p"] for d in m.porte_tole()]
        _TOLES[quoi] = BL.Sol(O)
        for o in O: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    return _TOLES[quoi]


def hauteur(quoi, P, N, l=.8):
    """hauteur de la tole maillee au-dessus des points P de la surface exacte (normales N)"""
    A = _sol(quoi).t; z = np.zeros(len(P))
    for i, (p, n) in enumerate(zip(P, N)):
        h = A.ray_cast((p + n * l).tolist(), (-n).tolist(), 2 * l)
        if h[0] is not None: z[i] = l - h[3]
    return z


def pose(quoi):
    """chantier de decalcomanies de relief sur une tole (bandes_lisses.Pose). La porte pilote est posee par son auteur sur la surface d'origine : ses normales aussi"""
    return BL.Pose(_sol(quoi), *([lambda P: S.normale(*BL.angle_de(P))] if quoi == "porte" else []))


def coque(p, nom):
    """objet Blender d'un maillage sans fond : le recalcul des normales de geo.en_maillage retourne au hasard des coques ouvertes ; on garde le sens ecrit"""
    return objet(p, nom, recalcul=False)


def filet_net(k, c, pr, garde, bande):
    """joint ou filet d'une glace : les nappes visibles (rangs `garde` du profil pr) d'un anneau pose sur le contour c, prises dans une bande opaque de commun/bandes : trait net a 30 cm (6 a 8 pixels par mm, au lieu de 1 sur la planche du fuselage) et sans peinture. Sens : la premiere nappe regarde dehors"""
    p = bandes(anneau(k, c, pr, "bande"), np.shape(pr)[-2], garde, len(c)); V = p.v; f = p.f[0]
    if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ k.normale(c[:1])[0] < 0: p.f, p.uv = [tuple(q[::-1]) for q in p.f], [u[::-1] for u in p.uv]
    b = RB.B[bande]; y = np.array([q[1] for u in p.uv for q in u]); m, h = (y.min() + y.max()) / 2, b["haut_mm"] / 25.4; p.uv = [[((x - 500 * math.floor(x / 500)) * 25.4 / b["tuile_mm"], b["v0"] + (b["v1"] - b["v0"]) * (.5 + (z - m) / h)) for x, z in u] for u in p.uv]; return p
''')
r('def lames(nom, L):\n    """Objet verre : L = [(K, C, d0, d1, maille, finition), ...] ; deux faces a normales exactes et une ceinture chacune. La premiere lame est dessinee d\'abord (la plus a l\'interieur)."""\n    VV, FF, NN, UU, MM = [], [], [], [], []; o = 0\n    for z, (K, C, d0, d1, maille, fin) in enumerate(L):\n        P, Tr, bo, _ = T.triangule(C, (), maille); A, N = K.point(P), K.normale(P); b = np.array(bo[0]); n, k = len(P), len(b); r = Tr[:, ::-1]; VV += [A + d1 * N, A + d0 * N]\n        FF += [tuple(t) for t in (Tr + o).tolist()] + [tuple(t) for t in (r + o + n).tolist()]; NN += [N[Tr].reshape(-1, 3), -N[r].reshape(-1, 3)]; UU += [P[Tr].reshape(-1, 2) + [z * 300, 0], (P[r] * [-1, 1]).reshape(-1, 2) + [2000 + z * 300, 0]]\n        t = A[np.roll(b, -1)] - A[np.roll(b, 1)]; X_ = np.cross(t, N[b]); X_ /= np.linalg.norm(X_, axis=1, keepdims=True); s = T.longueur(P[b]); q, qn, qu = [], [], []\n        for i in range(k):\n            l = (i + 1) % k; q.append((int(b[i]) + o, int(b[i]) + o + n, int(b[l]) + o + n, int(b[l]) + o)); qn += [X_[i], X_[i], X_[l], X_[l]]; f = 4000 + z * 300 + math.floor(s[i] / 90) * 500; qu += [(f + s[i], d1), (f + s[i], d0), (f + s[i + 1], d0), (f + s[i + 1], d1)]\n        FF += q; NN.append(np.array(qn)); UU.append(np.array(qu)); MM += [fin] * (2 * len(Tr) + k); o += 2 * n\n    return T._objet(nom, np.concatenate(VV), FF, np.concatenate(NN), np.concatenate(UU), MM)\n\n\n', '')
r('''def verre(k, C, d0, d1, maille, z):
''', '''def verre(k, C, d0, d1, maille, z, fin="vitre_cabine"):
''')
r('''["vitre_cabine"] * (2 * len(Tr))''', '''[fin] * (2 * len(Tr))''')
# ------------------------------------------------------------------ joints
r('''#   joints : filet noir etroit qui couvre la tranche du verre et mord de .02 in sur la tole (premier point : levre, posee par levre() sur les facettes ; dessous, la section rentre vers le verre : un flanc tourne vers la tole depasserait en biais partout ou une facette est plus basse que la surface exacte) ; l'encadrement commence dessous [M] profondeurs deduites de deux photos chacune
JOINT_PB = [(.060, .008), (-.11, -.009), (-.13, -.09)]; JOINT_PB_MONTANT = [(.052, .008), (-.11, -.009), (-.18, -.42)]
JOINT_PILOTE = [(.060, .008), (-.15, -.009), (-.165, -.37)]; JOINT_DROITE = [(.060, .008), (-.15, -.009), (-.155, -.12)]
JOINT_H = [(.16, -.085), (-.15, -.010), (-.175, -.42)]                                                         # filet noir de .15 in en surface ; sa tranche, vue a travers la glace, est grise [M] N961PG, F-HAHF
''', '''#   joints : filet noir de 3 mm qui couvre la tranche du verre et mord de .03 in sur la tole (premier point : levre, posee par levre() sur les facettes ; dessous, la section rentre vers le verre) ; l'encadrement commence dessous. Largeur [M] N330KT en grand (.57 pixel par mm) : trait noir de 3 mm tout autour, puis la levre claire a l'arriere et en haut
JOINT_PB = [(.032, .006), (-.085, -.010), (-.105, -.09)]; JOINT_PB_MONTANT = [(.052, .008), (-.085, -.010), (-.155, -.42)]; E_PB = -.050
JOINT_PILOTE = [(.032, .006), (-.100, -.010), (-.122, -.37)]; JOINT_DROITE = [(.032, .006), (-.100, -.010), (-.112, -.12)]; E_LAT = -.066
#   hublots : de la tole vers la glace, un filet clair de 3 mm a peine bombe, puis, vue a travers la glace, une tranche grise de 10 mm de profondeur, puis un second filet clair de 2,5 mm au bord de l'encadrement ; au-dela tout est sombre [M] N330KT (filets beiges, reflet d'horizon sans coupure) et N961PG (filet argente, tranche grise)
FILET_H = [(.020, -.024), (-.040, .000), (-.120, -.017), (-.10, -.06)]; LEVRE_H = [(-.138, -.440), (-.236, -.514), (-.20, -.56)]; TRANCHE_H = [(-.120, -.017), (-.141, -.448)]
''')
r('''        k, c = F.contour(nom, -.09); o = lames("VITRE_PB_" + cote, [(k, leger(k, c, .016, 3.4), -.47, -.02, (3.2, 4.4), "vitre")])''', '''        k, c = contour(nom, E_PB); o = reunit("VITRE_PB_" + cote, [verre(k, leger(k, c, .010, 2.6), -.47, -.02, (2.3, 2.7), 0, "vitre")])''')
r('''    j = Piece()
    for nom in ("pare_brise_g", "pare_brise_d"):
        k, c = F.contour(nom); c = leger''', '''    j = Piece(); _TOLES.pop("couvre", None)
    for nom in ("pare_brise_g", "pare_brise_d"):
        k, c = contour(nom); c = leger''')
r('''pr[~m & (X_[:, 2] < ah + 1.2) & (np.abs(X_[:, 0]) < 5.5), 2, 1] = -.16; j = j + anneau(k, c, levre(k, c, pr), "joint_noir")''', '''pr[~m & (X_[:, 2] < ah + 1.2) & (np.abs(X_[:, 0]) < 5.5), 2, 1] = -.16; j = j + filet_net(k, c, levre(k, c, pr), (0, 1), "joint_lisse")''')
r('''    L.append(dict(p=j, nom="VITRE_PB_JOINT", os_="FUSELAGE", libelle="Joint noir des deux glaces du pare-brise, affleurant entre le verre et le cadre", ref="[M] [P]", eclate=(0, 8, 9), atlas="A"))
''', '''    L.append(dict(p=coque(j, "VITRE_PB_JOINT"), nom="VITRE_PB_JOINT", os_="FUSELAGE", libelle="Joint noir des deux glaces du pare-brise, affleurant entre le verre et le cadre", ref="[M] [P]", eclate=(0, 8, 9), atlas="R", ouvert=1, part1=.6))
''')
r('''    o = T.tole("VITRE_PB_COUVRE_JOINT", K0, q, d0=-.02, d1=.045, maille=(1.5, 3.0), biseau=.03, bord=(1.6, 3.4)); _TOLES["couvre"] = _bvh([o])
''', '''    o = BL.recale(T.tole("VITRE_PB_COUVRE_JOINT", K0, q, d0=-.02, d1=.045, maille=(1.5, 3.0), biseau=.03, bord=(1.6, 3.4))); _TOLES["couvre"] = BL.Sol([o])
''')
r('''    # traits de la couture basse, du V, des coupures et des deux bouts du montant
    CC, LL = couture(); m = somme([filet(K0, c, l, .014 if i == 0 else .011 + .001 * (i % 2)) for i, (c, l, f) in enumerate(joints_cadre())])
    for av in (a0 + .05, a1 - .05): w = float(bord(av)) - .02; m = m + filet(K0, K0.dessus([(-w, av), (0, av), (w, av)]), .045)
    ac = float(S.a_couture(np.array([0.0]))[0]); m = m + anneau(K0, K0.dessus([(0, ac + 1.25), (0, ac), (0, ac - 1.25)]), [(-.42, -.13), (.42, -.13), (.42, -.19), (-.42, -.19)], "fuselage_ext", ferme=False)      # eclisse sous le raccord des deux toles a x = 0
    L.append(dict(p=m, nom="VITRE_PB_MASTIC", os_="FUSELAGE", libelle="Joints lissés du cadre, gris foncé : couture du nez jusqu\\u0027à la pointe du V, coupures aux coins des glaces, tour du panneau de la glace droite, joint du haut, bouts du montant", ref="[P] [M]", eclate=(0, 6, 8), atlas="A"))
''', '''    # cordons de la couture basse, du V, des coupures et des deux bouts du montant : relief de 2,6 mm, de la couleur de la peinture
    CC, LL = couture(); pm = pose("peau"); sur_tole = lambda c: K0.point(MP._dense(np.asarray(c, float), .15, False))
    for c, _, _ in joints_cadre(): pm.ligne(sur_tole(c), "mastic_peint", mini=.5)
    for av in (a0 + .05, a1 - .05): w = float(bord(av)) - .02; pm.ligne(sur_tole(K0.dessus([(-w, av), (0, av), (w, av)])), "mastic_peint", mini=.5)
    print("  cadre de pare-brise :", pm.bilan()); L.append(dict(p=pm.objet("VITRE_PB_MASTIC"), nom="VITRE_PB_MASTIC", os_="FUSELAGE", libelle="Cordons de mastic du cadre, peints avec la tôle : couture du nez jusqu\\u0027à la pointe du V, coupures aux coins des glaces, tour du panneau de la glace droite, joint du haut, bouts du montant", ref="[M] N330KT : 3 mm", eclate=(0, 6, 8), atlas="H", niv=2, ouvert=1))
''')
r('''l = pouces(K0, CC); v = seme(K0, sur(T.decale(CC, e, False), l - l[-1] / 2, s), .40)
    CA, _ = arc_haut(); l = pouces(K0, CA); s = 1.0 + 2.0 * np.arange(9); s = np.r_[-s[::-1], s]; v = v + seme(K0, sur(CA + [0, .62], l - l[-1] / 2, s), .38)                               # rangee exterieure du haut, pres du joint
    a = reg(ab - 1.9, ah + 1.0, 1.9); v = v + seme(K0, np.r_[K0.dessus(np.stack([bord(a) - .41, a], 1)), K0.dessus(np.stack([-bord(a) + .41, a], 1))], .30, "couvre", 10)      # sur le couvre-joint
    k, c = F.contour("pare_brise_g", .5);''', '''l = pouces(K0, CC); Q = [sur(T.decale(CC, e, False), l - l[-1] / 2, s)]
    CA, _ = arc_haut(); l = pouces(K0, CA); s = 1.0 + 2.0 * np.arange(9); s = np.r_[-s[::-1], s]; Q.append(sur(CA + [0, .62], l - l[-1] / 2, s))                               # rangee exterieure du haut, pres du joint
    a = reg(ab - 1.9, ah + 1.0, 1.9); pc = pose("couvre"); pc.vis(K0.point(np.r_[K0.dessus(np.stack([bord(a) - .41, a], 1)), K0.dessus(np.stack([-bord(a) + .41, a], 1))], .045), "vis_peinte_4")      # sur le couvre-joint
    k, c = contour("pare_brise_g", .5);''')
r('''    for c in (1, -1): v = v + seme(K0, K0.de_points(np.r_[np.array(VIS_COIN), H, np.array(VIS_PORTE if c > 0 else VIS_POINTE_D)] * [c, 1, 1]), .38)
    L.append(dict(p=coque(v, "VITRE_PB_VIS"), nom="VITRE_PB_VIS", os_="FUSELAGE", libelle="Vis à tête fraisée du cadre de pare-brise, de 10 mm, affleurantes et peintes avec la tôle, au pas de 50 mm", ref="[M] rangées relevées sur N330KT, F-HAHF, N961PG et sur les vues de face", eclate=(0, 16, 18), atlas="A", niv=1, ouvert=1))
''', '''    for c in (1, -1): Q.append(K0.de_points(np.r_[np.array(VIS_COIN), H, np.array(VIS_PORTE if c > 0 else VIS_POINTE_D)] * [c, 1, 1]))
    pv = pose("peau"); pv.vis(K0.point(np.concatenate(Q)), "vis_peinte_4"); pv.p["H"] = pv.p["H"] + pc.p["H"]; print("  vis du cadre :", pv.bilan(), "; couvre-joint", pc.bilan())
    L.append(dict(p=pv.objet("VITRE_PB_VIS"), nom="VITRE_PB_VIS", os_="FUSELAGE", libelle="Vis à tête fraisée du cadre de pare-brise, noyées sous la peinture : seul se voit un creux de 4,5 mm ; pas de 50 mm sur la couture, 40 mm le long du verre", ref="[M] rangées relevées sur N330KT, F-HAHF, N961PG et sur les vues de face ; places vérifiées sur N330KT en grand, à 3 mm", eclate=(0, 16, 18), atlas="H", niv=1, ouvert=1))
''')
r('''def _pb():
    """contours utiles du pare-brise, cote gauche : (carte, contour, U = du coin bas interieur au coin haut interieur dans K0 (u = -x), les memes points dans H, bouts bas et haut du montant (H), demi-largeur du montant xm(a))"""
    K, C = F.contour("pare_brise_g");''', '''def _pb():
    """contours utiles du pare-brise, cote gauche : (carte, contour, U = du coin bas interieur au coin haut interieur dans K0 (u = -x), les memes points dans H, bouts bas et haut du montant (H), demi-largeur du montant xm(a))"""
    K, C = contour("pare_brise_g");''')
# ------------------------------------------------------------------ glaces laterales
r('''    k, c = F.contour("vitre_droite"); b, W, _, h = bord_droite(k, c); R = b''', '''    k, c = contour("vitre_droite"); b, W, _, h = bord_droite(k, c); R = b''')
r('''np.stack([-.11 * un, -.37 * un], 1), np.stack([-lev, -.50 * un], 1)], 1)''', '''np.stack([-.060 * un, -.37 * un], 1), np.stack([-lev, -.50 * un], 1)], 1)''')
r('''def laterale(L, nom, base, lib, os_, atl, ecl, joint, cadre, ref):
    k, c = F.contour(nom); L.append(dict(p=lames(base, [(k, leger(k, T.decale(c, -.12), .014, 3.2), -.36, -.02, (3.4, 4.6), "vitre")]),''', '''def laterale(L, nom, base, lib, os_, atl, ecl, joint, cadre, ref):
    k, c = F.contour(nom) if atl == "D" else contour(nom); L.append(dict(p=reunit(base, [verre(k, leger(k, T.decale(c, E_LAT), .010, 2.8), -.36, -.02, (2.6, 3.0), 0, "vitre")]),''')
r('''L.append(dict(p=anneau(k, b, levre(k, b, joint, "porte" if atl == "D" else "peau"), "joint_noir"), nom=base + "_JOINT", os_=os_, libelle="Joint noir de la glace, affleurant entre le verre et la tôle", ref="[M] [P]", eclate=tuple(e * .6), atlas=atl))
''', '''L.append(dict(p=coque(filet_net(k, b, levre(k, b, joint, "porte" if atl == "D" else "peau"), (0, 1), "joint_lisse"), base + "_JOINT"), nom=base + "_JOINT", os_=os_, libelle="Joint noir de la glace, affleurant entre le verre et la tôle", ref="[M] [P]", eclate=tuple(e * .6), atlas="R", ouvert=1, part1=.6))
''')
r('''    L.append(dict(p=coque(seme(k, np.r_[r1, haut, ar1, ar2], .38), "VITRE_DROITE_VIS"), nom="VITRE_DROITE_VIS", os_="FUSELAGE", libelle="Vis du cadre de la glace latérale droite : une rangée devant, deux en haut et à l'arrière", ref="[M] N961PG", eclate=(-20, 4, 0), atlas="A", niv=1, ouvert=1))
''', '''    pv = pose("peau"); pv.vis(k.point(np.r_[r1, haut, ar1, ar2]), "vis_peinte_4"); L.append(dict(p=pv.objet("VITRE_DROITE_VIS"), nom="VITRE_DROITE_VIS", os_="FUSELAGE", libelle="Vis du cadre de la glace latérale droite, noyées sous la peinture : une rangée devant, deux en haut et à l'arrière", ref="[M] N961PG", eclate=(-20, 4, 0), atlas="H", niv=1, ouvert=1))
''')
r('''    P = T.le_long(T.serre(c, .3, .3), PAS, .45); L.append(dict(p=coque(seme(k, P, .30, "porte", 10), "VITRE_PILOTE_VIS"), nom="VITRE_PILOTE_VIS", os_="PORTE_PILOTE", libelle="Petites vis affleurantes tout autour de la glace de la porte pilote", ref="[M] N330KT, F-HAHF", eclate=(20, 4, 0), atlas="D", niv=1, ouvert=1))
''', '''    P = T.le_long(T.serre(c, .3, .3), PAS, .45); pv = pose("porte"); pv.vis(k.point(P), "vis_peinte_4"); L.append(dict(p=pv.objet("VITRE_PILOTE_VIS"), nom="VITRE_PILOTE_VIS", os_="PORTE_PILOTE", libelle="Petites vis noyées sous la peinture tout autour de la glace de la porte pilote", ref="[M] N330KT, F-HAHF", eclate=(20, 4, 0), atlas="H", niv=1, ouvert=1))
''')
# ------------------------------------------------------------------ hublots
r('''#   Dehors : joint noir, puis tranche grise, puis levre claire (e -.34, d -.52) [M] N330KT, N961PG, F-HAHF : le lisere clair qui double le bord ; au-dela, paroi grise. Dedans''', '''#   Dehors : filet clair, tranche grise sous la glace, second filet clair (FILET_H, TRANCHE_H, LEVRE_H) [M] N330KT, N961PG ; au-dela, gradins sombres : du dehors on ne voit qu'un bord fonce. Dedans''')
r('''CADRE_H = [(-.16, -.33), (-.34, -.52), (-.33, -.92), (-.20, -1.10), (-.17, -1.52), (-.04, -1.64), (.17, -2.09)]      # levre et gradins''', '''CADRE_H = [(-.228, -.510), (-.330, -.64), (-.330, -.92), (-.205, -1.04), (-.185, -1.46), (-.050, -1.58), (.17, -2.09)]      # bord et gradins''')
r('''[verre(k, leger(k, T.decale(C, .22), .05, 5.0, plan=.035), D_TEINTE, D_TEINTE + .10, (9.0, 9.0), 0), verre(k, leger(k, T.decale(c, -.11), .035, 5.0), -.33, -.03, (5.0, 6.0), 1)])''', '''[verre(k, leger(k, T.decale(C, .22), .05, 5.0, plan=.035), D_TEINTE, D_TEINTE + .10, (6.0, 6.0), 0), verre(k, leger(k, T.decale(c, -.10), .010, 3.5), -.33, -.030, (3.4, 3.4), 1)])''')
r('''    """encadrement d'un hublot en nappes : la levre claire vue de dehors, les gradins derriere la vitre teintee,''', '''    """encadrement d'un hublot en nappes : la tranche grise vue de dehors a travers la glace, les gradins sombres derriere la vitre teintee,''')
r('''    for g, H, fi in ((tour_hublot(nom)[1], CADRE_H[:2], [CREME]), (leger(k, c, .045, 5.0, plan=.035), [(-.30, -.54)] + CADRE_H[2:], [GRIS] * 4 + ["gris_boitier"])):''', '''    for g, H, fi in ((bord_filet(nom)[1], TRANCHE_H, [GRIS]), (leger(k, courbe(c), .045, 5.0, plan=.014), CADRE_H, ["noir_mat"] + ["cadre_porte_gris"] * 5)):''')
r('''def joint_hublot(nom):
    """joint noir d'un hublot, coins lisses ; sans sa face arriere, cachee contre la structure"""
    k, c = tour_hublot(nom); p = bandes(anneau(k, c, JOINT_H, ["joint_noir", GRIS, "joint_noir"]), 3, (0, 1), len(c)); V = p.v; f = p.f[0]
    if np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) @ k.normale(c[:1])[0] < 0: p.f, p.uv = [tuple(q[::-1]) for q in p.f], [u[::-1] for u in p.uv]          # objet ouvert, sens garde tel quel : la face noire regarde dehors et la tranche grise regarde la glace, sinon le joint ne se voit pas du dehors et le chant vert de la peau se voit du dedans
    return p
''', '''def joint_hublot(nom):
    """les deux filets clairs d'un hublot : au ras de la tole, puis au bord de l'encadrement, derriere la glace"""
    k, c = bord_filet(nom); return filet_net(k, c, FILET_H, (0, 1), "metal_brosse") + filet_net(k, c, LEVRE_H, (0,), "metal_brosse")


def bord_filet(nom):
    """(carte, contour) des filets : corde a moins de .0045 in (6 degres par pan dans les coins), que la tole recouvre de .020"""
    k, c = F.contour(nom); return k, leger(k, courbe(c), .0045, 5.0, plan=.0045)
''')
r('''    for noms, suf, g, atl in ((AV, "AV", "FUSELAGE", "A"), (AR, "AR", "FUSELAGE", "B"), (("F3",), "F3", "PORTE_CABINE", "D"), (("R2",), "R2", "ISSUE", "D")):
        p = Piece()
        for h in noms: p = p + joint_hublot(h)
        L.append(dict(p=coque(p, "VITRE_HUBLOT_JOINT_" + suf), nom="VITRE_HUBLOT_JOINT_" + suf, os_=g, libelle="Joint noir de hublot, affleurant entre la vitre et la tôle", ref="[M] [P]", eclate=(0, 9, 0) if len(noms) > 1 else (9 * F.cote(noms[0]), 2, 0), atlas=atl, ouvert=1))
''', '''    for noms, suf, g in ((AV, "AV", "FUSELAGE"), (AR, "AR", "FUSELAGE"), (("F3",), "F3", "PORTE_CABINE"), (("R2",), "R2", "ISSUE")):
        p = Piece()
        for h in noms: p = p + joint_hublot(h)
        L.append(dict(p=coque(p, "VITRE_HUBLOT_JOINT_" + suf), nom="VITRE_HUBLOT_JOINT_" + suf, os_=g, libelle="Deux filets de métal clair de hublot, de 3 et 2,5 mm : l'un au ras de la tôle, l'autre au bord de l'encadrement derrière la glace", ref="[M] N330KT, N961PG", eclate=(0, 9, 0) if len(noms) > 1 else (9 * F.cote(noms[0]), 2, 0), atlas="R", ouvert=1, part1=.6))
''')
r('''libelle="Encadrement clair de hublot : lèvre et gradins derrière la vitre teintée, rainure sombre, puis congé lisse''', '''libelle="Encadrement de hublot : tranche grise et gradins sombres derrière la glace, puis, dedans, congé clair et lisse''')
r('K, C = contour("pare_brise_g"); D = T.serre(C, .25, .25); P = K.point(D)', 'K, C = contour("pare_brise_g"); D = T.serre(courbe(C), .25, .25); P = K.point(D)')
r('leger(K0, U[(m > 26.8) & (m < 29.6)], .045, 3.6, False, plan=.02), leger(K0, U[(m > 29.6) & (LU < a - .3)], .045, 3.6, False, plan=.02)[1:]', 'leger(K0, U[(m > 26.8) & (m < 29.6)], .045, 3.6, False, plan=.006), leger(K0, U[(m > 29.6) & (LU < a - .3)], .045, 3.6, False, plan=.006)[1:]')
