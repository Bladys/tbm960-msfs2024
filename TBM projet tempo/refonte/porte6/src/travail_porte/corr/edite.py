import re; S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/"
t=open(S+"travail_porte/pieces6_porte.avant_corrections_14h.txt",encoding="utf-8").read()
def r(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:90]); t=t.replace(a,b)
# --- listes de remplacement, grain
r('RET = 10.0 ','''REMPLACE_VITRAGE = ("VITRE_PILOTE_CADRE_INT", "VITRE_PILOTE_AERATEUR", "VITRE_DROITE_CADRE_INT", "VITRE_DROITE_AERATEUR")          # pieces de pieces_fus_vitrage.py a ne plus prendre (l'ebrasement, son joint et la fente d'air les remplacent) ; VITRE_PB_CADRE_INT : a couper, voir retire_vitrage(). JOINT et VIS restent : ils sont dehors
GRAIN = dict(GARNITURE=dict(force=.45, cote_mm=44.0))                                 # a mettre a l'identique dans jeux_fus.DETAILS (force) et details.json (cote_mm) ; grains.py lit la meme table. Meme image : motif dominant 1,45 mm -> 1,0 mm, force divisee par deux
COINS = 3.7                                                                           # rayon (mm) des coins ou la ceinture croise le tour de porte : le plus petit que permet un bord roule de 2,5 + 1 mm
RET = 10.0 ''')
# --- coins et profondeur des joints de ceinture
r('ext, _ = K.decoupe("porte_haut"); fa','ext, _ = K.decoupe("porte_haut", 1.5, COINS); fa')
r('cr], _vers_q(6, -130), 1.5, 5.0)','cr], _vers_q(6, -130), 1.5, [COINS, COINS, 5.0, 5.0])')
r('x = "_g" if cote > 0 else "_d"; ext, tr = K.decoupe("poste_haut" + x); m','x = "_g" if cote > 0 else "_d"; ext, tr = K.decoupe("poste_haut" + x, 1.5, [5.0] * 6 + [COINS, COINS, 5.0] if cote > 0 else 5.0); fa = [fente_air(-1)] if cote < 0 else []; m')
r('panneau_(ext, tr, 2.5 if cote > 0 else 1.5, pas_mm=30, pas_trous=[24] * len(tr)).etiquette(HAUT)','panneau_(ext, tr + fa, 2.5 if cote > 0 else 1.5, pas_mm=30, pas_trous=[24] * len(tr) + [6] * len(fa)).etiquette(HAUT)')
r('bord_mm=9.0, rangs=11, pas_mm=24).etiquette(HAUT)\n','bord_mm=9.0, rangs=11, pas_mm=24).etiquette(HAUT) + poche_fente(fa[0])\n')
r('"bas_paroi_g"], (64, -125), 1.5, 5.0)','"bas_paroi_g"], (64, -125), 1.5, [5.0, COINS, 5.0, 5.0, COINS] + [5.0] * 5)')
r('1.5, 2.2, 1.6, .1, 25)','1.5, PJ, 1.6, .1, 25)',2)
r('JOINT = [(-1.07','PJ = 1.6                                                                              # profondeur des joints fins : sous 2 mm, le trait reste noir et fin, sans creuser le croisement avec le jeu de porte\nJOINT = [(-1.07')
# --- fente des deux cotes
r('''def fente_air():
    """fente courbe de desembuage au coin avant de la glace, dans la garniture claire : 62 x 9 mm, a 17 mm de l'ouverture"""
    c = K.C("vitre_porte"); l = float(c.proche(_vers_q(12.3, -117.0))[0][0])''','''def fente_air(cote=1):
    """fente courbe de desembuage au coin avant de la glace, dans la garniture claire : 62 x 9 mm, a 17 mm de l'ouverture ; a droite la meme (elle remplace VITRE_DROITE_AERATEUR)"""
    c = K.C("vitre_porte" if cote > 0 else "vitre_droite"); l = float(c.proche(_vers_q(12.3, -117.0, cote))[0][0])''')
r('def voyants(L, base):','def poche_fente(fa): return poche(fa, 6.0, 1.2, HAUT, "noir_mat", depouille=.4, r_fond=.8, pas_mm=6, n=(3, 1))\n\n\ndef voyants(L, base):')
r('poche(fa, 6.0, 1.2, HAUT, "noir_mat", depouille=.4, r_fond=.8, pas_mm=6)\n','poche_fente(fa)\n')
r('r_fond=4.0, pas_mm=9.0):','r_fond=4.0, pas_mm=9.0, n=(3, 3)):')
r('w = np.linspace(0, math.pi / 2, 4); haut = [(-r * math.sin(x), -r * (1 - math.cos(x))) for x in w]','w = np.linspace(0, math.pi / 2, n[1] + 1); haut = [(-r * math.sin(x), -r * (1 - math.cos(x))) for x in np.linspace(0, math.pi / 2, n[0] + 1)]')
# --- petits trous : 11 degres (fleche 0,04 mm sur 8 mm de rayon), moins de rangs
r('return c.stations(pas_mm, 7.5) if c.ferme and c.longueur_mm < 260 else c.stations(pas_mm)','return c.stations(pas_mm, 7.5 if c.longueur_mm > 90 else 12.0) if c.ferme and c.longueur_mm < 260 else c.stations(pas_mm)')
r('[(0, 0), (-.22, -.06), (-.40, -.22), (-.46, -.45)]','[(0, 0), (-.32, -.13), (-.46, -.45)]')
# --- bas : relief moins maille ; poche ; niche noire et legere ; puits droit autour de la buse
r('cache=sous_accoudoir(1), grille=grille_bas(1))','cache=sous_accoudoir(1), grille=grille_bas(1), tol_mm=.6, tol_deg=13.0)')
r('cache=sous_accoudoir(-1), grille=grille_bas(-1))','cache=sous_accoudoir(-1), grille=grille_bas(-1), tol_mm=.6, tol_deg=13.0)')
r('depouille=4, r_fond=7, pas_mm=18)','depouille=4, r_fond=7, pas_mm=18, n=(3, 2))')
r('depouille=2, r_fond=8, pas_mm=18)','depouille=2, r_fond=8, pas_mm=18, n=(3, 2))')
r('l = w.stations(16); d = R','l = w.stations(40, 9.0, .2); d = R')
r('np.linspace(0, math.pi / 2, 5)[1:]]; m = tour(w, p, MOULE','np.linspace(0, math.pi / 2, 4)[1:]]; m = tour(w, p, NICHE')
r('return m + K.panneau(f, bord_mm=1.5, retombee_mm=4.0, garde_mm=1, pas_mm=30, maille_mm=(60, 60), e_mm=-34.0, n_arc=3).etiquette(MOULE)','return m + K.panneau(f, bord_mm=0, retombee_mm=0, garde_mm=0, pas_mm=60, maille_mm=(80, 80), e_mm=-34.0).etiquette(NICHE)')
r('RET = 10.0 ','NICHE = "noir_mat"                                                                     # renfoncement du marchepied : noir, porte fermee on n\'y voit que les bouts des montants (vrai TBM, refs/15 et refs/04)\nRET = 10.0 ')
r('f = lambda k, h: C + (R[:, :1] * u + R[:, 1:] * v) * (r * k) + n * h\n    G = np.stack([P0, f(.98, -.35), f(.95, -.75)]); m = nappe(G, "noir_mat", np.broadcast_to(C - f(1, 0), G.shape), True); G = np.stack([f(.95, -.75), f(.45, -.76), f(.02, -.76)])',
  'f = lambda k, h: C + (R[:, :1] * u + R[:, 1:] * v) * (r * k) + n * h          # droit : la boule de GAU_034 (rayon 1,013 po, 0,683 po derriere la bague) y tient sans le toucher\n    G = np.stack([P0, f(1.0, -.74)]); m = nappe(G, "noir_mat", np.broadcast_to(C - f(1, 0), G.shape), True); G = np.stack([f(1.0, -.74), f(.02, -.74)])')
r('np.array([-.42938, .27959, -.85876]), 1.0)','np.array([-.42938, .27959, -.85876]), 1.028)')
# --- accoudoir
r('np.linspace(-141.5, -116.3, 61)','np.linspace(-141.5, -116.3, 49)')
r('np.radians([90, 75, 60, 45, 30, 15, 0])','np.radians([90, 75, 60, 45, 30, 15, 0])'); r('for f in (.17, .34, .5, .67, .84)','for f in (.25, .5, .75)'); r('np.radians([0, 22.5, 45, 67.5, 90])','np.radians([0, 30, 60, 90])')
r('def couture_acc(P, r=9, cote=1)','def couture_acc(P, r=9, cote=1)')
# --- plaque : moins de lignes
r('np.linspace(l0 + 5.0, l1 - 5.0, 22)','np.linspace(l0 + 5.0, l1 - 5.0, 9)'); r('-H1 + 5,  -3, 0, 2, 4, 6, 9, 13, 18, 23, H0 - 5,','-H1 + 5,  -3, 0, 3, 6, 10, 16, H0 - 5,')
# --- joint de glace : efface sous les pattes de la tablette
i=t.index("def joint_glace("); j=t.index("PJ = 1.6"); t=t[:i]+'''PATTES = ((1355.0, 17.0, 0.0), (1446.0, 20.0, 2.4))                                    # languettes des ventouses de TAB_SUPPORT : abscisse sur K.verre("vitre_porte"), demi-largeur, recul de l'appui (mm)


def _pattes(l, k=1, fondu=16.0):
    """0 a 1 au droit des languettes ; k = 1 : effacement du cordon, k = 2 : recul de l'appui (mm)"""
    r = np.zeros(len(l))
    for c, w, d in PATTES: r = np.maximum(r, (1 - _s(np.abs(l - c), w, w + fondu)) * (1.0 if k == 1 else d))
    return r


def joint_glace(nom, d0, prof_glace, larg=6.6):
    """cordon noir d'epaisseur constante au bord de la glace : part sous le bout de l'ebrasement (a d0 mm sous la peau), bombe, et se pose sur la glace (face interieure a prof_glace mm). Sur la glace de porte, il s'aplatit et se retire au droit des deux ventouses de la tablette, qui ne bougent pas."""
    v = K.verre(nom); l = v.stations(24, 5.0); w = _pattes(l) if nom == "vitre_porte" else np.zeros(len(l)); g = _pattes(l, 2) if nom == "vitre_porte" else w
    if w.any(): l = np.unique(np.r_[l, [c + s * x for c, a, _ in PATTES for x in (0, a, a + 5, a + 11, a + 16) for s in (-1, 1)]]); l = l[np.r_[True, np.diff(l) > 2]]; w, g = _pattes(l), _pattes(l, 2)
    q, n = v.a(l), v.normale(l); la, h = larg - 4.2 * w, 3.6 - 3.5 * w; z = np.minimum(d0, prof_glace + 3.0 - 1.6 * w)
    p = [(1.4 + g, z + .1 * (1 - w))] + [(g - la * f, prof_glace + (z - prof_glace) * (1 - f) + h * math.sin(math.pi * min(1, .08 + .92 * f)) ** .75) for f in (0, .2, .5, .82)] + [(g - la, np.full(len(l), prof_glace - .3))]
    P = np.stack([K.exterieur(q + n * (np.asarray(a)[:, None] / IN), d) for a, d in p]); return nappe(P, NOIR, K.normale(q)[None].repeat(len(p), 0), True)


def appui_pattes(m):
    """recule le bas de l'ebrasement de la glace, pres du verre, au droit de la languette qui le touchait (2,4 mm, fondu sur 16 mm)"""
    q, p = K.vers_carte(m.V, "X"); v = K.verre("vitre_porte"); l, d = v.proche(q); w = _pattes(l, 2) * _s(p, 24.0, 15.0) * (np.abs(d) < 12)
    k = w > .01; m.V[k] = m.V[k] + (K.exterieur(q[k] + v.normale(l[k]) * (w[k, None] / IN), p[k]) - K.exterieur(q[k], p[k])); return m


'''+t[j:]
r('PR.ebrasement().etiquette(HAUT)','appui_pattes(PR.ebrasement()).etiquette(HAUT)')
r('# ------------------------------------------------------------------ plaque des limitations','''# ------------------------------------------------------------------ voisins a retoucher (appele au montage)
def retire_vitrage(L):
    """pieces du module vitrage sans celles que cette part remplace ; VITRE_PB_CADRE_INT ne garde que ce que PP6_PARE_BRISE ne couvre pas (sous la casquette et contre le montant central)"""
    R = []
    for d in L:
        if d["nom"] in REMPLACE_VITRAGE: continue
        if d["nom"] == "VITRE_PB_CADRE_INT":
            p = d["p"]; V = np.asarray(p.v, float); c = np.array([V[list(f)].mean(0) for f in p.f]); g = np.flatnonzero(~couvert_pb(c)); n = len(p.f)
            for k, x in list(vars(p).items()):
                if isinstance(x, list) and len(x) == n and k != "v": setattr(p, k, [x[i] for i in g])
        R.append(d)
    return R


def couvert_pb(X):
    """points (pouces H) du tour de pare-brise couverts par PP6_PARE_BRISE_G/_D"""
    q = K.vers_carte(X)[0]; s = np.abs(q[:, 0]); k = K.C("casquette_g"); j = np.argmax(k.q[:, 0] > 30); return (q[:, 1] < np.interp(s, k.q[:j, 0], k.q[:j, 1]) + .7) & (s > 13.8) | (s > 30.3)


def forme_casquette(P):
    """place (pouces H) des points de COQ_CASQUETTE pres de la porte : elle plonge sous la garniture du montant 9 mm avant le tour de porte, au lieu de passer devant la porte et son joint ; sa languette du bas (y < 14) plonge aussi"""
    P = np.asarray(P, float); R = P.copy(); g = np.flatnonzero((P[:, 0] > 15) & (P[:, 1] > 9) & (P[:, 1] < 21) & (P[:, 2] < -111) & (P[:, 2] > -123))
    if not len(g): return R
    q, e = K.vers_carte(P[g]); d = K.C("porte_pilote").proche(q)[1]; h = -2.5 + 82.0 * _s(d, 9.0, 56.0); f = np.where(np.abs(e) < 70, _smin(e, h, 6.0), e); f = np.where(d > 55, e, f); f = np.where(np.abs(e) < 70, _smin(f, -2.5 + 82.0 * _s(P[g][:, 1], 13.2, 17.6), 6.0), f); R[g] = P[g] + K.normale(q) * ((f - e) / IN)[:, None]; return R


def retouche_casquette(o):
    """dans Blender : refait la maille de COQ_CASQUETTE (objet de coque_plafond.blend) suivant forme_casquette ; cartes, finitions, matieres et normales gardees. Ce qui passe a moins de 4 mm du tour de porte, toujours cache, est retire. Rend (triangles avant, apres, retires)"""
    import bpy
    me = o.data; me.calc_loop_triangles(); nt = len(me.loop_triangles); lo, pg = np.zeros(nt * 3, int), np.zeros(nt, int); me.loop_triangles.foreach_get("loops", lo); me.loop_triangles.foreach_get("polygon_index", pg); vi = np.zeros(len(me.loops), int); me.loops.foreach_get("vertex_index", vi); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); no = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get("vector", no); no = no.reshape(-1, 3)
    M = np.array(o.matrix_world); A, b = M[:3, :3], M[:3, 3]; H = lambda X: (lambda Y: np.stack([Y[:, 0], Y[:, 2], -Y[:, 1]], 1) / .0254)(X @ A.T + b); I = lambda Y: (np.stack([Y[:, 0], -Y[:, 2], Y[:, 1]], 1) * .0254 - b) @ np.linalg.inv(A).T; hn = lambda X: _n(np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1) @ np.eye(3)) if np.allclose(A, np.eye(3)) else _n((lambda Y: np.stack([Y[:, 0], Y[:, 2], -Y[:, 1]], 1))(X @ np.linalg.inv(A)))
    V, F, N = H(co), vi[lo].reshape(-1, 3), hn(no)[lo].reshape(-1, 3, 3); us = [np.zeros(len(me.loops) * 2) for _ in me.uv_layers]; [l.data.foreach_get("uv", u) for l, u in zip(me.uv_layers, us)]; UV = np.stack([u.reshape(-1, 2)[lo].reshape(-1, 3, 2) for u in us], 2); T = pg
    z = lambda X: np.linalg.norm(forme_casquette(X) - X, axis=1) > .02
    for _ in range(4):                                                                # aretes de plus de 10 mm coupees dans la zone deplacee, des deux cotes de l'arete
        E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); U, iv = np.unique(E, axis=0, return_inverse=True); iv = iv.reshape(3, -1).T; m = (V[U[:, 0]] + V[U[:, 1]]) / 2; k = (np.linalg.norm(V[U[:, 0]] - V[U[:, 1]], axis=1) * IN > 10.0) & (z(m) | z(V[U[:, 0]]) | z(V[U[:, 1]]))
        if not k.any(): break
        w = np.where(k, len(V) + np.cumsum(k) - 1, -1); V = np.r_[V, m[k]]; mi = w[iv]; C = np.concatenate([F, mi], 1); D = np.concatenate([np.concatenate([N, UV.reshape(len(F), 3, -1)], 2), 0 * np.concatenate([N, UV.reshape(len(F), 3, -1)], 2)], 1); D[:, 3], D[:, 4], D[:, 5] = (D[:, 0] + D[:, 1]) / 2, (D[:, 1] + D[:, 2]) / 2, (D[:, 2] + D[:, 0]) / 2; G, GD, GT = [], [], []
        c = (mi >= 0) @ [1, 2, 4]
        for x, L in {0: [(0, 1, 2)], 1: [(0, 3, 2), (3, 1, 2)], 2: [(0, 1, 4), (0, 4, 2)], 4: [(0, 1, 5), (5, 1, 2)], 3: [(3, 1, 4), (0, 3, 4), (0, 4, 2)], 6: [(4, 2, 5), (0, 1, 4), (0, 4, 5)], 5: [(0, 3, 5), (3, 1, 2), (3, 2, 5)], 7: [(0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)]}.items():
            s = np.flatnonzero(c == x)
            for a in L: G.append(C[s][:, a]); GD.append(D[s][:, a]); GT.append(T[s])
        F, D, T = np.concatenate(G), np.concatenate(GD), np.concatenate(GT); N, UV = D[:, :, :3], D[:, :, 3:].reshape(len(F), 3, len(us), 2)
    W = forme_casquette(V); b_ = np.linalg.norm(W - V, axis=1) > 1e-6; i = np.flatnonzero((W[:, 0] > 15) & (W[:, 1] > 9) & (W[:, 1] < 21) & (W[:, 2] < -111) & (W[:, 2] > -123)); q, e = K.vers_carte(W[i]); d = np.full(len(V), 99.0); d[i] = np.where(np.abs(e) < 60, K.C("porte_pilote").proche(q)[1], 99.0)
    X = np.cross(W[F[:, 1]] - W[F[:, 0]], W[F[:, 2]] - W[F[:, 0]]); A2 = np.linalg.norm(X, axis=1); g = ~(d[F] < 4.0).any(1) & (A2 > 1e-7); n1 = len(F); F, N, UV, T, X, A2 = F[g], N[g], UV[g], T[g], X[g], A2[g]; X /= A2[:, None]; pr = {}
    for t, f in enumerate(F.tolist()):
        for v in f:
            if b_[v]: pr.setdefault(v, []).append(t)
    for t, f in enumerate(F.tolist()):                                                # normales refaites la ou la forme change : moyenne des faces voisines a moins de 40 degres
        for k, v in enumerate(f):
            if b_[v]: L = np.array(pr[v]); L = L[X[L] @ X[t] > .766]; N[t, k] = _n((X[L] * A2[L, None]).sum(0))
    ne = bpy.data.meshes.new(me.name); ut, fi = np.unique(F, return_inverse=True); ne.from_pydata(I(W[ut]).tolist(), [], fi.reshape(-1, 3).tolist())
    for k, l in enumerate(me.uv_layers): ne.uv_layers.new(name=l.name).data.foreach_set("uv", UV[:, :, k].astype(np.float32).ravel())
    for m in me.materials: ne.materials.append(m)
    for nom in ("material_index", "use_smooth"): x = np.zeros(len(me.polygons), int if nom == "material_index" else bool); me.polygons.foreach_get(nom, x); ne.polygons.foreach_set(nom, x[T])
    for a in me.attributes:
        if a.domain == "FACE" and a.data_type == "INT" and a.name not in ("material_index",) and not a.name.startswith("."): x = np.zeros(len(me.polygons), np.int32); a.data.foreach_get("value", x); ne.attributes.new(a.name, "INT", "FACE").data.foreach_set("value", x[T])
    for k in me.keys(): ne[k] = me[k]
    ne.update(); B = np.stack([N[..., 0], -N[..., 2], N[..., 1]], -1).reshape(-1, 3) @ A; ne.normals_split_custom_set(_n(B).tolist()); o.data = ne; return nt, len(F), n1 - len(F)


# ------------------------------------------------------------------ plaque des limitations''')
r('    r = nappe' if False else 'if ICI not in sys.path: sys.path.insert(0, ICI)\n','if ICI not in sys.path: sys.path.insert(0, ICI)\n')
open(S+"travail_porte/corr/neuf/pieces6_porte.py","w",encoding="utf-8",newline="\n").write(t); print("ok",len(t))
