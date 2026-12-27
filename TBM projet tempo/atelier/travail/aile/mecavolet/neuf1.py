def _lac(C0, z0, C1, z1, sens, fin, suite=None):
    """ruban entre deux contours de meme longueur, z0 < z1 ; sens +1 : bord exterieur, -1 : bord d'un trou ou d'une poche ; fin : une finition, ou une par segment"""
    n = len(C0); assert n == len(C1), (n, len(C1)); V_ = [(x * K, y * K, z0 * K) for x, y in C0] + [(x * K, y * K, z1 * K) for x, y in C1]; F, U = [], []; _nl[0] += 1; dec = 1000.0 + 50 * _nl[0]; a = 0.0; w = max(math.hypot(z1 - z0, math.dist(C0[0], C1[0])), .3) * K
    for i in range(n):
        j = (i + 1) % n; l = math.dist(C1[i], C1[j]) * K
        if a > 8.0: a = 0.0; dec += 13.0
        q, u = (i, j, n + j, n + i), [(dec + a, 0), (dec + a + l, 0), (dec + a + l, w), (dec + a, w)]
        if sens < 0: q, u = q[::-1], u[::-1]
        F.append(q); U.append(u); a += l
    if isinstance(fin, str): return Piece().ajoute(V_, F, U, fin)
    p = Piece()
    for g in dict.fromkeys(fin): z = [i for i in range(n) if fin[i] == g]; p = p + Piece().ajoute(V_, [F[i] for i in z], [U[i] for i in z], g)
    return p


def plaque(C, z0, z1, trous=(), poches=(), bandes=(), fin=CREME, ch=.7, fin_bande="rail_nu", conge=2.4, fin_chant=None):
    """C : contour direct (mm). trous : (contour, finition, liste de finitions par segment ou None) ; sous 7,2 mm un trou a le bord vif. poches : (contour, cote +1/-1, z du fond, [trous qu'elle contient]). bandes : (contour, numero du trou) : anneau nu autour d'une glissiere, sur les deux faces."""
    p = Piece(); haut, bas = [_dec(C, -ch)], [_dec(C, -ch)]; dans = {i: q for q in poches for i in q[3]}; anneaux = {i: B for B, i in bandes}; bords = {}
    p = p + _lac(C, z0 + ch, C, z1 - ch, 1, fin_chant or fin) + _lac(C, z1 - ch, haut[0], z1, 1, fin) + _lac(bas[0], z0, C, z0 + ch, 1, fin)
    for i, (H, f) in enumerate(trous):
        f = f or fin; q = dans.get(i); a = q[2] if q and q[1] < 0 else z0; b = q[2] if q and q[1] > 0 else z1; c = min(ch, .5); vif = max(x for x, _ in H) - min(x for x, _ in H) < 7.2; E = bords[i] = list(H) if vif else _dec(H, c)
        p = p + (_lac(H, a, H, b, -1, f) if vif else _lac(H, a + c, H, b - c, -1, f) + _lac(H, b - c, E, b, -1, f) + _lac(E, a, H, a + c, -1, f))
        for z, L, s in ((b, haut, 1), (a, bas, -1)):
            if q and q[1] == s: continue
            if i in anneaux: L.append(anneaux[i]); p = p + _face([anneaux[i], E], z, s, fin_bande, 60.0)
            else: L.append(E)
    for P, s, zf, idx in poches:
        E = _dec(P, .7); D = _dec(P, -conge); L = haut if s > 0 else bas; L.append(E); ze = z1 if s > 0 else z0; N = [(zf, D), (zf + s * conge * .8, P), (ze - s * .7, P), (ze, E)]
        for (za, A), (zb, B) in zip(N[:-1], N[1:]): p = p + (_lac(A, za, B, zb, -1, fin) if s > 0 else _lac(B, zb, A, za, -1, fin))
        p = p + _face([D] + [bords[i] for i in idx], zf, s, fin, 90.0)
    return p + _face(haut, z1, 1, fin) + _face(bas, z0, -1, fin)


def _sans_faces_cachees(bm, portee=3.0):
    """retire les faces qu'aucun rayon ne relie au dehors de l'objet (base des vis, dessous des rondelles, bouts enfonces) : elles ne se voient jamais, l'objet est rigide. Les quadrilateres gauches sont d'abord coupes en triangles : leur centre serait sous la surface et ils passeraient a tort pour caches. Chaque triangle est eprouve en son centre, pres de ses coins et de ses milieux."""
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="BEAUTY", ngon_method="BEAUTY"); bm.normal_update(); t = BVHTree.FromBMesh(bm); D = [Vector(d) for d in _DIR]; mort = []; L = portee * IN
    for f in bm.faces:
        n = f.normal
        if n.length < .5: continue
        q = n.to_track_quat("Z", "Y"); R = [q @ d for d in D]; c = f.calc_center_median(); vu = False
        for p in [c] + [v.co * .86 + c * .14 for v in f.verts] + [(e.verts[0].co + e.verts[1].co) * .43 + c * .14 for e in f.edges]:
            for d in R:
                if t.ray_cast(p + n * 2e-6, d, L)[0] is None: vu = True; break
            if vu: break
        if not vu: mort.append(f)
    if mort: bmesh.ops.delete(bm, geom=mort, context="FACES")
    return len(mort)


def _nr(r): return 8 if r < 3 else 10 if r < 5 else 14 if r < 9 else 18 if r < 15 else 30      # cotes d'un trou, selon son rayon


def _rail(R, k, z0, z1, cote, fond, contient):
    """plaque d'un rail : la glissiere est le trou 0, puis la liste R["trous"] ; contient : {nom de poche : genres ou indices des trous qu'elle entoure} ; parois de la glissiere noires, brunes de graisse aux deux bouts seulement"""
    g0, g1 = V.GLISSE[k]; gl = R["glissiere"]; w = [math.degrees(math.atan2(p[0] + q[0], p[1] + q[1])) for p, q in zip(gl, gl[1:] + gl[:1])]
    trous = [(gl, ["graisse" if a < g0 - .3 or a > g1 + .3 else "rail_nu" for a in w])] + [(rond(s, h, r, _nr(r)), None) for g, s, h, r in R["trous"]]; poches = [(_dec(c, 1.0) if k == "E" else c, cote, fond, contient.get(n, [])) for n, c in R["poches"].items()]
    return plaque(R["contour"], z0, z1, trous, poches, [(R["bande"], 0)])


def rail_c():
    R = V.RC; g0, g1 = V.GLISSE["C"]; gl = R["glissiere"]; w = [math.degrees(math.atan2(p[0] + q[0], p[1] + q[1])) for p, q in zip(gl, gl[1:] + gl[:1])]
    trous = [(gl, ["graisse" if a < g0 - .5 or a > g1 + .5 else "rail_nu" for a in w])] + [(rond(s, h, r, _nr(r)), None) for g, s, h, r in R["trous"]]; po = [(c, 1, 1.5, []) for c in R["poches"].values()] + [(c, -1, -1.5, []) for c in R["poches"].values()]
    return plaque(R["contour"], -6.0, 6.0, trous, po, [(R["bande"], 0)], conge=2.0).T(MR["C"])


def _chariot(k, triangles):
    """plaque a nervures et bossages, coulee par champ de distances (pouces, repere du rail) : ame de 27 a 30 mm du plan du rail, nervures et bossages du cote du rail ; nervures relevees sur les photos des faces cote rail (2148563 et 2148581)"""
    D = V.CHARIOT_I if k == "I" else V.CHARIOT_E; sg = 1 if k == "I" else -1; g0, g1 = [np.array(q) for q in V.GAL[k]]; B = [np.array(q[:2]) for q in D["bloc"]]; bo = [np.array(q[:2]) for q in D["boulons"]]
    Z = lambda a, b: (min(sg * a, sg * b) * K, max(sg * a, sg * b) * K); cyl = lambda c, r, a, b, ch=.7: FT.cylindre((c[0] * K, c[1] * K, Z(a, b)[0]), (c[0] * K, c[1] * K, Z(a, b)[1]), r * K, ch * K)

    def nerv(P, e, a, b=28.0, r=1.0):
        """nervure le long d'une ligne brisee, epaisseur e, de |t| = a a b"""
        F = []
        for p, q in zip(P[:-1], P[1:]): p, q = np.array(p), np.array(q); u = (q - p) / np.linalg.norm(q - p); n = np.array([-u[1], u[0]]) * e / 2; F.append(FT.prisme(mil([p - n - u * e * .3, q - n + u * e * .3, q + n + u * e * .3, p + n - u * e * .3]), I4, *Z(a, b), r * K))
        return FT.union(*F) if len(F) > 1 else F[0]
    ame = FT.prisme(mil(D["contour"]), I4, *Z(V.T_AME, V.T_FACE), .5 * K); px = lambda *P: [q[:2] for q in V._ce(P)]
    if k == "I":
        N = [nerv([g1, (-1, 407), (-37, 388.5)], 7.5, 14.5), nerv([g0, g1], 7.5, 14.5), nerv([g0, B[2] + (-2, 4)], 7.0, 14.5), nerv([g1, (64, 412)], 6.0, 17), nerv([g1, (40, 457)], 6.5, 18), nerv([g0, (-77.5, 452.5)], 6.5, 18), nerv([(-76, 408), (-105, 419)], 4.0, 23.6), nerv([(62, 397), (24, 413)], 4.0, 23.6)]
        ch, rb = [bo[1], bo[2]], 12.0
    else:
        N = [nerv(px((350, 700), (384, 545)), 5.4, 14.5), nerv(px((360, 735), (985, 735)), 5.8, 14.5), nerv(px((626, 530), (985, 668)), 7.0, 14.5), nerv(px((1010, 680), (1036, 560)), 5.5, 20), nerv(px((300, 700), (225, 625)), 6.0, 21), nerv(px((384, 512), (626, 518)), 9.0, 14.5), nerv(px((880, 560), (995, 486)), 3.6, 23.6)]
        ch, rb = [], 9.8
    bos = [cyl(g0, rb, 11.9, 28.5), cyl(g1, rb, 11.9, 28.5)] + [cyl(b, 6.0, 19.0, 28.5) for b in ch] + [cyl(b, 5.4, 6.2, 28.5, .3) for b in B]      # bossages des axes, des boulons, piliers du bloc
    f = FT.union(FT.union(ame, *N, *bos[:2 + len(ch)], r=3.0 * K), *bos[2 + len(ch):], r=1.4 * K); tr = V.ECR[k]
    f = FT.moins(f, *[cyl(b, 2.9, 5, 32, .0) for b in bo], cyl(tr, 4.9, 24, 32, 0.0), *[cyl(b, 2.5, 25.0, 32, 0.0) for b in B])
    P = np.array(D["contour"]); lo, hi = np.r_[P.min(0) - 2, min(sg * 5, sg * 32)] * K, np.r_[P.max(0) + 2, max(sg * 5, sg * 32)] * K
    return FT.coule(f, lo, hi, "MVOLET_CHARIOT_" + k, triangles, CREME, M=MR[k], pas=.030)


def _axes(k):
    """axes de galets (tete bronze cote volet, ecrou crenele de l'autre cote), bloc d'ecrou et sa bague d'acier sombre, vis fendues, boulons vers la nervure du volet, temoins rouges"""
    D = V.CHARIOT_I if k == "I" else V.CHARIOT_E; sg = 1 if k == "I" else -1; p = Piece(); m = lambda s, h, t, z=1, x=None: loc(k, s, h, sg * t, (0, 0, sg * z), x)
    for i, (s, h) in enumerate(V.GAL[k]):
        p = p + rev([(-14.2, 0), (-14.2, 5.4), (-13.8, 5.9), (26.0, 5.9), (26.0, 7.9), (30.7, 7.9), (31.1, 7.4), (31.1, 0)], 16, "bronze").T(m(s, h, 0)) + crenele(15.0, 6.6, 4.6).T(m(s, h, -12.4, -1, (math.cos(i + .3), math.sin(i + .3), 0)))
    B = np.array([q[:2] for q in D["bloc"]]); c = B.mean(0); u = B[1] - B[0]; u /= np.linalg.norm(u); v = np.array([-u[1], u[0]]); l = (B - c) @ np.stack([u, v], 1); x1, y0, y1 = abs(l[:, 0]).mean(), l[:2, 1].mean(), l[2:, 1].mean(); r = 6.2
    C = coins([(-x1 - r, y0 - r, r), (x1 + r, y0 - r, r), (x1 + r, y0 + r + 1, 5), (x1 + 2.6, y0 + r + 6, 5), (x1 + 2.6, y1 - r - 6, 5), (x1 + r, y1 - r - 1, 5), (x1 + r, y1 + r, r), (-x1 - r, y1 + r, r), (-x1 - r, y1 - r - 1, 5), (-x1 - 2.6, y1 - r - 6, 5), (-x1 - 2.6, y0 + r + 6, 5), (-x1 - r, y0 + r + 1, 5)], 30)
    tr = (np.array(V.ECR[k][:2]) - c) @ np.stack([u, v], 1); q = plaque(C, -6.4, .4, [(rond(*tr, 4.3, 14), None)], ch=.9) + rev([(-7.0, 3.6), (-7.0, 6.0), (-6.2, 6.0), (-6.2, 4.9), (.65, 4.9), (.65, 3.6)], 16, "rail_nu", ferme=True).T(tra(tr[0] * K, tr[1] * K, 0))      # bloc : z = -t local ; bague d'acier sombre des tourillons, a fleur cote rail
    for i, (x, y) in enumerate(l): q = q + fendue(5.0, .35, 1.5, "visserie", (35, -60, 10, 80)[i], n=14).T(tra(x * K, y * K, .4 * K)) + (ext([(x + 3, y + 5.2), (x + 5.8, y + 7.2), (x + 5.0, y + 8.4), (x + 2.2, y + 6)] if y > 0 else [(x - 1, y + 5.2), (x + 1, y + 5.2), (x + .8, y + 8.6), (x - .8, y + 8.6)], .1, .62, fin="pion_raye") if i % 2 == 0 else Piece())
    M = I4.copy(); M[:2, 0], M[:2, 1], M[2, 2] = u, v, 1; M[:3, 3] = (*(c * K), 0); q = q.T(M); S = np.diag([1, 1, -sg, 1.0]); S[2, 3] = 0; p = p + q.T(MR[k] @ S)      # le dessus du bloc regarde le rail
    for i, b in enumerate(D["boulons"]):
        p = p + rev([(26.9, 0), (26.9, 4.6), (27.6, 4.6), (27.6, 2.8), (30.2, 2.8), (30.2, 6.0), (34.6, 6.0), (34.6, 0)], 14, "visserie").T(m(b[0], b[1], 0)) if k == "I" and i == 3 else p + rev([(29.9, 0), (29.9, 6.0), (34.6, 6.0), (34.6, 0)], 14, "visserie").T(m(b[0], b[1], 0)) + hexa(9.5, 4.2, 0, "cadmium_jaune", 6.2).T(m(b[0], b[1], 27.0 if not (k == "I" and i in (1, 2)) else 19.0, -1))
    return p


def galet(k, n=20):
    """galet et ses deux joues, d'une piece : il roule sur la paroi haute de la glissiere"""
    c, r, a = ("C", 18.5, 9.6) if k == "C" else (k[0], 21.0, 11.5); i = 0 if k == "C" else int(k[1]) - 1; b = 6.4 if k == "C" else 7.4; s, h = V.GAL[c][i]
    p = rev([(-a, 6.1), (-a, r - .8), (-a + .8, r), (-b, r), (-b, V.RG), (b, V.RG), (b, r), (a - .8, r), (a, r - .8), (a, 6.1)], n, "rail_nu", ferme=True, fins=["acier_usine"] * 4 + ["rail_nu"] + ["acier_usine"] * 5)
    for q in (0, 120, 240): p = p + rev([(a - .5, 0), (a - .5, 1.9), (a + .3, 1.7), (a + .3, 0)], 6, "vis_noire").T(tra(13.4 * math.cos(q * RAD) * K, 13.4 * math.sin(q * RAD) * K, 0))      # trois ergots : la rotation se voit
    return p.T(loc(c, s, h))
