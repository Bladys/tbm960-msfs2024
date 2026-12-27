# refait src/pieces6_porte.py depuis la copie d'avant (corrections du controle 2, 26/12 15 h 30)
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/"; s=open(T+"travail_porte/pieces6_porte.avant_corrections_16h.txt",encoding="utf-8").read()
def r(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# 1. stations : pas de points en trop
r('''def stations_(c, pas_mm):
    """stations d'un contour ; petit trou (moins de 260 mm de tour) : 7,5 degres au lieu de 3,8, fleche sous 0,03 mm"""
    return c.stations(pas_mm, 7.5 if c.longueur_mm > 90 else 12.0) if c.ferme and c.longueur_mm < 260 else c.stations(pas_mm)
''','''def stations_(c, pas_mm):
    """stations d'un contour ; petit trou (moins de 260 mm de tour) : 7,5 degres au lieu de 3,8, fleche sous 0,03 mm ; glaces : c.stations, partagees avec l'ebrasement ; le reste : au plus juste"""
    if c.ferme and c.longueur_mm < 260: return c.stations(pas_mm, 7.5 if c.longueur_mm > 90 else 12.0)
    return c.stations(pas_mm) if not c.ferme or (c.nom or "").startswith("vitre") else sobre(c, pas_mm)


_SO = {}


def sobre(c, pas_mm, angle=3.8, corde_mm=.07, h=.4):
    """stations d'une boucle, le moins possible : chacune va aussi loin que le permettent pas_mm, corde_mm de fleche et `angle` degres avec la precedente ; un pas ne depasse pas 2,2 fois le precedent"""
    k = (c.q.tobytes(), pas_mm, angle)
    if k in _SO: return _SO[k]
    n = int(c.longueur_mm / h); x = np.arange(n + 1) * (c.longueur_mm / n); P = c.p(x[:-1]) * IN; g = np.ones(5) / 5; P = np.stack([np.convolve(np.r_[P[-2:, a], P[:, a], P[:2, a]], g, "valid") for a in range(3)], 1); w = int(pas_mm / h); Q = np.concatenate([P, P[:w + 2]]); i, L, u, m = 0, [0], None, w
    while i < n:
        j = np.arange(1, min(m, n - i, w) + 1); D = Q[i + j] - Q[i]; l = np.linalg.norm(D, axis=1); d = D / l[:, None]; R = Q[i + 1:i + j[-1] + 1] - Q[i]; t = R @ d.T; f = np.sqrt(np.maximum((R * R).sum(1)[:, None] - t * t, 0)); f = np.where(np.arange(len(j))[:, None] <= np.arange(len(j)), f, 0).max(0); ok = f <= corde_mm
        if u is not None: ok &= np.degrees(np.arccos(np.clip(d @ u, -1, 1))) <= angle
        a = 1 if not ok[0] else (len(j) if ok.all() else int(np.argmin(ok))); i += a; L.append(i); u = d[a - 1]; m = max(3, int(a * 2.2))
    if len(L) > 3 and L[-1] - L[-2] < .4 * (L[-2] - L[-3]): L.pop(-2)
    _SO[k] = x[np.array(L[:-1])]; return _SO[k]
''')
# 2. logement du pare-soleil
r('''# ------------------------------------------------------------------ joints
PATTES''','''# ------------------------------------------------------------------ pare-soleil replie
def retouche_pare_soleil(o):
    """dans Blender, sur SUP_032_01 et SUP_032_02 (coque_plafond.blend) : le bout exterieur de la plaque teintee entrait de 9 mm dans la garniture du montant. La plaque reste a sa place ; elle est raccourcie de 29 mm au bout exterieur (elle en fait 370), le reste ne bouge pas. Rend le plus grand deplacement (mm)"""
    me = o.data; M = np.array(o.matrix_world); A, b = M[:3, :3], M[:3, 3]; co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); Y = co.reshape(-1, 3) @ A.T + b; X = np.stack([Y[:, 0], Y[:, 2], -Y[:, 1]], 1) / .0254; c = np.sign(X[:, 0].mean()); x = np.abs(X[:, 0]); x0, x1 = 10.6, 15.49
    k = (14.33 - x0) / (x1 - x0); d = np.where(x > x0, (x - x0) * (k - 1), 0.0); Z = X + d[:, None] * np.array([c, -.01, -.145]); Y = np.stack([Z[:, 0], -Z[:, 2], Z[:, 1]], 1) * .0254; me.vertices.foreach_set("co", ((Y - b) @ np.linalg.inv(A).T).astype(np.float32).ravel()); me.update(); return float(np.abs(d).max() * IN)


def retouche_pied_soleil(o):
    """dans Blender, sur SUP_032_01_FIXE et SUP_032_02_FIXE (coque_plafond.blend) : la platine ronde, ses deux vis et l'embase etaient de travers dans le plafond neuf (un croissant gris en sortait) ; elles se posent a plat dessus, a 1,2 mm. Bras, axe et plaque teintee ne bougent pas. Rend le plus grand deplacement (mm)"""
    me = o.data; M = np.array(o.matrix_world); A, b = M[:3, :3], M[:3, 3]; co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); Y = co.reshape(-1, 3) @ A.T + b; X = np.stack([Y[:, 0], Y[:, 2], -Y[:, 1]], 1) / .0254
    p = list(range(len(X)))
    def r(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for e in me.edges: p[r(e.vertices[0])] = r(e.vertices[1])
    g = np.array([r(i) for i in range(len(X))]); C = {k: np.flatnonzero(g == k) for k in set(g.tolist())}; pl = max(C.values(), key=lambda i: X[i][:, 1].min() if len(i) > 80 else -99); c = X[pl].mean(0); u, s, v = np.linalg.svd(X[pl] - c); n = v[2] * (1 if (K.normale(K.vers_carte(c[None])[0])[0] @ v[2]) > 0 else -1); h = (X - c) @ n * IN; ht = float(h[pl].max()); q0 = K.vers_carte(X - (h[:, None] / IN) * n)[0]; base = [i for i in C.values() if h[i].min() < ht + 1.5]; w = np.zeros(len(X))
    for i in base: w[i] = 1 - _s(h[i], ht + 3, ht + 16)
    Z = X + w[:, None] * (K.point(q0, h - ht + 1.2) - X); D = np.linalg.norm(Z - X, axis=1) * IN; Y = np.stack([Z[:, 0], -Z[:, 2], Z[:, 1]], 1) * .0254; me.vertices.foreach_set("co", ((Y - b) @ np.linalg.inv(A).T).astype(np.float32).ravel()); me.update(); return float(D.max())


# ------------------------------------------------------------------ joints
PATTES''')
# 3. joints fixes arretes au bord de la matiere
r('''def joint_fixe(nom, q0, q1):''','''def joint_bord(nom, garde, bord, d_mm):
    """joint fin du cote ou garde(a) est vrai, arrete a d_mm au dela de la courbe `bord` : il ne depasse ni sur la glace ni dans le jeu de la porte"""
    c = K.C(nom); l = np.arange(0, c.longueur_mm, .25); q = c.a(l); i = l[garde(q[:, 1]) & (K.C(bord).proche(q)[1] > d_mm)]; return K.gorge(c.portion(i[0], i[-1]), 1.5, PJ, 1.6, .1, 25).etiquette(NOIR)


def joint_fixe(nom, q0, q1):''')
r('''joint_fixe("plafond" + s, K.dessus(c * 13.8, -122.3)[0], K.dessus(c * 11.6, -151.6)[0])''','''joint_bord("plafond" + s, lambda a: (a > K.vers_carte(K.point(K.dessus(c * 11.6, -151.6)))[0][0, 1]) & (a < -124), "pare_brise" + s, .4)''')
r('''(joint_fixe("ceinture_g", f(-151.6), f(-145.3)) + joint_fixe("ceinture_g", f(-115.5), f(-111.8)) if c > 0''','''(joint_bord("ceinture_g", lambda a: (a > -151.6) & (a < -140), "porte_pilote", 2.2) + joint_bord("ceinture_g", lambda a: (a > -120) & (a < -111.8), "porte_pilote", 2.2) if c > 0''')
# 4. voyants : lentille bombee, lisere de metal, hachures plus serrees, disque plus au fond
i=s.index("    def pose(p, M, Q, z, fin):"); j=s.index('    L.append(dict(p=garde_sens(ve), nom="PP_REPERES"'); s=s[:i]+'''    def pose(p, M, Q, z, fin): p.ajoute(np.array([(M @ [*v, z, 1])[:3] for v in Q]), [tuple(range(len(Q)))], [[(v[0], v[1]) for v in Q]], fin)
    def rond(p, M, pr, fin, n=20):
        """tour de profil [(rayon, z)...] en mm autour de l'axe du repere ; rayon 0 au bout : ferme en pointe"""
        w = np.arange(n) * 2 * np.pi / n; V = [np.stack([a / IN * np.cos(w), a / IN * np.sin(w), np.full(n, z / IN)], 1) for a, z in pr if a > 0]; k = len(V); V = np.concatenate(V + ([[[0, 0, pr[-1][1] / IN]]] if pr[-1][0] == 0 else [])); F = [(i * n + a, i * n + (a + 1) % n, (i + 1) * n + (a + 1) % n, (i + 1) * n + a) for i in range(k - 1) for a in range(n)]
        if pr[-1][0] == 0: F += [((k - 1) * n + a, (k - 1) * n + (a + 1) % n, k * n) for a in range(n)]
        p.ajoute((np.c_[V, np.ones(len(V))] @ M.T)[:, :3], F, [[(V[i][0], V[i][1]) for i in f] for f in F], fin)
    for M, R_ in W:                                                                   # vrai avion (refs/15) : lentille bombee dans un fin lisere de metal, hachures vertes au fond
        r = (R_ - .5) / IN; c = [(r * math.cos(v), r * math.sin(v)) for v in np.arange(24) * math.pi / 12]; s = math.sqrt(.5); w = r / 3.5; g = R_ - 1.35
        rond(ba, M, [(R_ + .45, -.12), (R_ + .30, .24), (R_ - .45, .36), (g, .10), (g, -1.6)], "visserie", max(20, int(R_ * 2.2))); rond(gl, M, [(g, .0), (g * .68, .080 * g), (g * .34, .132 * g), (0, .15 * g)], "vitre", max(20, int(R_ * 2.2)))
        for k in range(-4, 4):
            q = PO.coupe_(PO.coupe_(c, (s, s), (k + 1) * w), (-s, -s), -k * w)
            if len(q) > 2: pose(ve, M, q, -.095, "vert_vif" if k % 2 else "cadre_porte_gris"); pose(ro, M, q, -.109, "rouge_vif" if k % 2 else "cadre_porte_gris")
    L.append(dict(p=garde_sens(ba), nom="PP_VOYANTS_BAGUES", os_=PP, atlas="P", densite=1.6, ouvert=1, eclate=(-13, 0, 0), ref="REFERENCES §5, refs/15", libelle="Fins liserés de métal des quatre repères de verrouillage"))
'''+s[j:]
r("ve, ro, gl = Piece(), Piece(), Piece()","ve, ro, gl, ba = Piece(), Piece(), Piece(), Piece()")
r('libelle="Vitres des quatre repères, à fleur de la garniture"','libelle="Lentilles bombées des quatre repères"')
# 5. marchepied et grain : fonctions pour l'assemblage
r('''def couvert_pb(X):''','''MARCHEPIED = dict(acier_usine="acier_sombre", inox_poli="acier_usine", acier_nu="acier_sombre")          # finitions de l'echelle : metal satine plus sombre


def habille_marchepied(L):
    """pieces MP_* du module escalier avec un metal satine plus sombre. L'echelle reste visible porte fermee, comme sur le vrai avion (refs/15 : montants de metal nus sous l'accoudoir, devant une niche noire ; refs/04 : les memes, sous la bouche d'air)"""
    for d in L:
        if d["nom"].startswith("MP_"): d["p"].m = [MARCHEPIED.get(x, x) for x in d["p"].m]
    return L


def ecrit_grain(jeux_fus, *details):
    """porte le grain GARNITURE a GRAIN (force .45, carreau 44 mm) dans les fichiers donnes : jeux_fus.py, puis un ou plusieurs details.json. Rend [(fichier, avant, apres)]. A lancer par le coordinateur : $PY pieces6_porte.py grain <jeux_fus.py> <details.json> [...]"""
    import re, json
    g = GRAIN["GARNITURE"]; R = []; t = open(jeux_fus, encoding="utf-8", newline="").read(); m = re.findall(r'(GARNITURE=\\("TBM960_DETAIL_GARNITURE_NORM.png", )([\\d.]+)', t); assert len(m) == 1, "table GARNITURE introuvable"; open(jeux_fus, "w", encoding="utf-8", newline="").write(t.replace("".join(m[0]), m[0][0] + "%g" % g["force"])); R.append((jeux_fus, float(m[0][1]), g["force"]))
    for f in details: d = json.load(open(f, encoding="utf-8")); a = d["GARNITURE"]["cote_mm"]; d["GARNITURE"]["cote_mm"] = g["cote_mm"]; json.dump(d, open(f, "w", encoding="utf-8"), indent=1); R.append((f, a, g["cote_mm"]))
    return R


def couvert_pb(X):''')
s=s.rstrip("\n")+'''


if __name__ == "__main__" and sys.argv[1:2] == ["grain"]: print(*ecrit_grain(*sys.argv[2:]), sep="\\n")
'''
open(T+"pieces6_porte.py","w",encoding="utf-8").write(s); print("ok",len(s))
