# ================================================================== rangs du dessus arrondi, pose des bandes sur les vraies faces, cône, emplanture, feu
# @avant x_haut
def Y_HAUT(a): a = np.asarray(a, float); return np.where(a > -368.3333, 53.2 - (a + 316) / 1.0626, Y_SOMMET(a) + .0163 * np.clip((a + 370) / 1.6667, 0, 1))      # sommet, raccordé sans marche au bord d'attaque droit
# @avant x_haut
def r_haut(a): a = np.asarray(a, float); return x_derive(Y_HAUT(a), a)      # rayon du dessus : la demi-épaisseur au sommet ; nulle au bord d'attaque, dont le nez est déjà rond
def x_haut(y, a):
    """demi-épaisseur avec le dessus arrondi en demi-cercle (saumon et haut de la direction) : le flanc y entre sans pli."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); t, R = Y_HAUT(a), r_haut(a); k = np.clip((y - (t - R)) / np.maximum(R, 1e-6), 0, 1); return x_derive(np.minimum(y, t), a) * np.where(R < 1e-3, 1, np.sqrt(np.maximum(1 - k * k, 0)))
# @avant nez_dir
def y_rond(a, s, r0=.42):
    """hauteur du rang s de la corne de direction : de 0 à 1, à plat, du dessous au départ exact de l'arrondi ; de 1 à 2, sur l'arrondi, à angles égaux."""
    a = np.asarray(a, float); b, t = Y_CORNE(a), Y_SOMMET(a); R = np.maximum(r_haut(a), r0); return np.where(np.asarray(s) <= 1, b + (t - R - b) * s, t - R * (1 - sn(90 * (np.clip(s, 1, 2) - 1))))
# @apres rond_bout
def x_rond(a, s, r0=.42):
    """abscisse du rang s de la corne de profondeur, comptée comme dans y_rond : de la nervure au bord marginal."""
    a, s = np.asarray(a, float), np.asarray(s, float); b = X_BOUT(a); R = np.maximum(np.clip(demi_plan(b - 1.6, a) * 1.12, .05, 2.3), r0); return np.where(s <= 1, X_CORNE + s * (b - R - X_CORNE), b - R * (1 - sn(90 * (np.clip(s, 1, 2) - 1))))
class Sur:
    """maillage visé par des rayons : place et normale exactes des vis, des ferrures, des bandes et des pastilles."""

    def __init__(self, *p): p = somme(p); self.b = BVHTree.FromPolygons([Vector(v) for v in p.v], p.f)

    def vise(self, O, D):
        O = np.atleast_2d(np.asarray(O, float)); D = np.broadcast_to(np.asarray(D, float), O.shape); P, N = [], []
        for o, d in zip(O, D):
            r = self.b.ray_cast(Vector(o), Vector(d)); assert r[0] is not None, ("rayon perdu", tuple(o), tuple(d)); n = np.array(r[1]); P.append(np.array(r[0])); N.append(n if n @ d < 0 else -n)
        return np.array(P), np.array(N)

    def flanc(self, y, a, cote=1): y, a = np.broadcast_arrays(np.atleast_1d(np.asarray(y, float)), np.asarray(a, float)); return self.vise(np.stack([np.full(y.shape, 60.0 * cote), y, a], 1), (-cote, 0, 0))
    def haut(self, x, a, s=1): x, a = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.asarray(a, float)); return self.vise(np.stack([x, np.full(x.shape, 160.0 * s), a], 1), (0, -s, 0))      # s = 1 : vu de dessus ; -1 : vu de dessous

    def dessous(self, q, n, l=.22):
        """hauteur, comptée depuis q suivant n, de la première face à peu près d'équerre avec n, cherchée de +l à -l ; None s'il n'y en a pas."""
        o, k = q + l * n, 2 * l; v = Vector(-n)
        while k > 0:
            r = self.b.ray_cast(Vector(o), v, k)
            if r[0] is None: return None
            if abs(np.asarray(r[1]) @ n) > .5: return float((np.asarray(r[0]) - q) @ n)
            k -= r[3] + 1e-3; o = o - (r[3] + 1e-3) * n
# @avant tetes
_PEAU = [None]                                                                     # faces sur lesquelles tetes() assied ses pastilles (voir pieces)
# @avant tetes
def colle(q, sur, leve=.005, mini=.003):
    """pose une bande sur les vraies faces de sur : ses sommets suivent la tôle, puis une face qu'une arête traverserait monte juste assez. Hors de ces faces, la bande garde sa surface calculée."""
    V = np.asarray(q.v, float); _, i0, u = np.unique(np.round(V, 4), axis=0, return_index=True, return_inverse=True); u = u.reshape(-1); X = V[i0].copy(); N = np.zeros_like(X); F = [u[list(f)] for f in q.f]
    for f in F: p = X[f]; np.add.at(N, f, np.cross(p[2] - p[0], p[-1] - p[1] if len(f) > 3 else p[1] - p[2]) * (1 if len(f) > 3 else -1))
    N = unit(N)
    for i in range(len(X)):
        h = sur.dessous(X[i], N[i]); X[i] += (0 if h is None else h + leve) * N[i]
    for _ in range(2):
        H = np.zeros(len(X))
        for f in F:
            p, n = X[f], N[f]; h = [sur.dessous(c, unit(w)) for c, w in [(p.mean(0), n.mean(0))] + [(.5 * (p[k] + p[k - 1]), n[k] + n[k - 1]) for k in range(len(f))]]; h = [v for v in h if v is not None and abs(v) < .1]
            if h: H[f] = np.maximum(H[f], np.clip(max(h) + mini, 0, .03))
        X += H[:, None] * N
    q.v = X[u]; return decal(q)
# @avant tetes
def assoit(p, n, x, y, c):
    """assied une pastille de demi-côté c sur _PEAU : elle reste plane, prend la pente des faces et se place au ras de la plus haute."""
    s = _PEAU[0]; h = s.dessous(p, n) if s else None
    if h is None: return p, n, x, y
    p = p + h * n; c = .72 * c; H = [s.dessous(p + c * (i * x + j * y), n) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if all(v is not None and abs(v) < .06 for v in H): n = unit(n - (H[1] + H[2] - H[0] - H[3]) / (4 * c) * x - (H[2] + H[3] - H[0] - H[1]) / (4 * c) * y); x = unit(x - (x @ n) * n); y = np.cross(n, x)
    H = [s.dessous(p + c * (i * x + j * y), n) for i, j in ((-1, 0), (1, 0), (0, 1), (0, -1), (-1, -1), (1, -1), (1, 1), (-1, 1))]; return p + min(max([0.0] + [v for v in H if v is not None]), .03) * n, n, x, y
def tetes(PN, bande="vis_doree", d=None, leve=.004, tour=0.0, siege=None):
    """têtes de vis en décalcomanies, deux triangles pièce, aux points PN = (points, normales) ; d : diamètre de la tête, en pouces (celui de la planche par défaut) ; siege : diamètre de la rondelle qui la porte. Comme sur l'avion, deux empreintes voisines n'ont pas la même orientation."""
    P, N = (np.atleast_2d(np.asarray(q, float)) for q in PN); N = unit(np.broadcast_to(N, P.shape)); b = RB.B[bande]; k = 1.0 if d is None else d * 25.4 / TETE_MM[bande]; c = .5 * b["haut_mm"] / 25.4 * k; du = .5 * b["haut_mm"] / b["tuile_mm"]; V, Fa, UV = [], [], []
    for i, (p, n) in enumerate(zip(P, N)):
        x = np.array([0, 0, 1.0]) if abs(n[2]) < .9 else np.array([1.0, 0, 0]); x = unit(x - (x @ n) * n); p, n, x, y = assoit(p, n, x, np.cross(n, x), .5 * (siege or 2 * c)); t = math.radians(tour + i * 137.5); x, y = x * math.cos(t) + y * math.sin(t), y * math.cos(t) - x * math.sin(t); u = (i % b["motifs"] + .5) / b["motifs"]; o = len(V); q = p + leve * n
        V += [q - (x + y) * c, q + (x - y) * c, q + (x + y) * c, q - (x - y) * c]; Fa.append((o, o + 1, o + 2, o + 3)); UV.append([(u - du, b["v0"]), (u + du, b["v0"]), (u + du, b["v1"]), (u - du, b["v1"])])
    return decal(Piece().ajoute(np.array(V), Fa, UV, RB.FIN.get(b.get("lettre")) or "couture"))
def rondes(PN, d=.60, tete=.36, bande="vis_doree"):
    """vis à tête fraisée dans sa rondelle cuvette claire : la rondelle est une tête d'inox agrandie, dont la tête posée dessus cache l'empreinte [P N14NX]."""
    return decal(tetes(PN, "vis_inox", d, .004, siege=1.3 * d), tetes(PN, bande, tete, .0085, 20.0, 1.3 * d))
def vis_arete(ad, dv):
    """arête dorsale : onze vis à rondelle claire par côté, les deux premières le long du bout du boudin ; pied de dérive : huit rivets à tête ronde par côté, en relief [M N14NX]."""
    A, D = Sur(ad), Sur(dv); o, e = BOUT_BAS[2], BOUT_BAS[0]; u = (e - o) / np.linalg.norm(e - o); y = np.array([40.3, 37.5, 34.65, 31.72]); g = np.array([o + s * u + .43 * np.array([u[1], -u[0]]) for s in (2.76, 5.15)]); b = np.array([-298.8, -286.5, -274.0, -261.2, -255.0]); y, a = np.r_[g[:, 0], y, S.toit(_PIED_DOR(b), b)[:, 1] + np.array([.55, .61, .70, .70, .70])], np.r_[g[:, 1], A_JD(y) + .66, b]; k = np.linspace(0, 1, 5); yr, ar = np.r_[33.16, 32.26, 31.37, 32.93 - 4.0 * k], np.r_[-305.68, -304.79, -303.90, -338.44 + 3.0 * k]
    return decal(*[rondes(A.flanc(y, a, c), .62, .36) for c in (1, -1)]), somme([repete(dome(), D.flanc(yr, ar, c)) for c in (1, -1)])
# ------------------------------------------------------------------ cône
# @apres nor_coque
def coque_lisse(th, a):
    """la même surface, sans la table : pour les normales et les colonnes du cône."""
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); P = _coque(np.abs(th), np.maximum(a, A_CUL)); P[..., 2] = a; P[..., 0] = np.where(th < 0, -P[..., 0], P[..., 0]); return P
CREUX = np.array([(-380.55, 17.6), (-380.60, 17.0), (-380.72, 16.5), (-381.05, 16.03), (-381.7, 15.72), (-382.6, 15.54), (-383.65, 15.50), (-384.7, 15.58), (-385.45, 15.76), (-385.95, 16.13), (-386.2, 16.7), (-386.22, 19.5)])      # bord de la cuvette emboutie autour des trois dernières vis du bas (a, y) [M N14NX, N2PD de derrière]
def prof_creux(y, a):
    """profondeur de la cuvette : .085 [E], aux parois douces, sans arête : le vrai cône n'y montre qu'un reflet clair [P N2PD, deux photos] ; elle s'efface en haut, derrière l'emplanture de la profondeur."""
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); P = np.stack([a, y], -1)[..., None, :]; A, d = CREUX[:-1], np.diff(CREUX, axis=0); t = np.clip(((P - A) * d).sum(-1) / (d * d).sum(-1), 0, 1); r = np.linalg.norm(P - A - t[..., None] * d, axis=-1).min(-1)
    m = (a < CREUX[0, 0]) & (a > CREUX[-1, 0]) & (y > np.interp(-a, -CREUX[:-1, 0], CREUX[:-1, 1])); f = lambda k: (lambda q: q * q * (3 - 2 * q))(np.clip(k, 0, 1)); return np.where(m, .085 * f(r / np.interp(-a, [380.6, 382.2, 384.4, 385.4, 386.2], [1.15, 1.25, 1.25, 1.05, .95])) * f((19.4 - y) / 1.6), 0)
# @avant cone
def surf_cone(th, a):
    """surface du cône, cuvette comprise."""
    P = coque_lisse(th, a); d = prof_creux(P[..., 1], P[..., 2]); return P if not np.any(d) else P - d[..., None] * nor_s(coque_lisse, *np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)), .012, .12, P - np.stack([0 * d, _CY(np.clip(P[..., 2], A_CUL, A_CONE)), P[..., 2]], -1))
# @avant cone
def nor_cone(th, a):
    th, a = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float)); P = surf_cone(th, a); N = nor_s(surf_cone, np.clip(th, -np.pi + .012, np.pi - .012), a, .012, .12, P - np.stack([0 * a, _CY(np.clip(a, A_CUL, A_CONE)), a], -1)); m = (np.abs(th) < 1e-9) | (np.abs(th) > np.pi - 1e-6); N[..., 0] = np.where(m, 0, N[..., 0]); return unit(N)
# @avant cone
def colonnes_cone(a, n=None):
    """angles des n + 1 colonnes de la moitié gauche du cône à l'abscisse a : elles tournent toutes d'à peu près autant et se serrent sur la hauteur de la cuvette."""
    t = np.linspace(0, np.pi, 1441); P = coque_lisse(t, np.full(t.shape, a)); d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); u = d / l[:, None]; w = np.degrees(np.arccos(np.clip((u[1:] * u[:-1]).sum(1), -1, 1))); w = .5 * (np.r_[w[0], w] + np.r_[w, w[-1]]); y = .5 * (P[1:, 1] + P[:-1, 1]); b = np.exp(-((y - np.interp(-a, [376, 380.6, 383.5, 386.2], [17.6, 17.3, 16.9, 17.2])) / 1.15) ** 2) * (t[1:] > 1.5) * l; C = np.r_[0, np.cumsum(np.hypot(w / 6.4, l / 2.6) + 4.0 * b / b.sum())]; return C[-1] if n is None else np.interp(np.linspace(0, C[-1], n + 1), C, t)
def cone():
    """coque en composite, du dernier cadre du fuselage au bout coupé en biais, aux bords arrondis ; cuvette douce autour des vis, sous l'emplanture. Son premier rang est exactement le bord arrière de la peau."""
    a, z = np.array([(A_CONE, 3), (-365.4, 3), (-367.5, 3), (-370.0, 3), (-373.0, 3), (-376.2, 3), (-379.4, 3), (-380.8, 1), (-381.6, 1), (-382.4, 3), (-383.3, 1), (-384.2, 1), (-385.0, 1), (-385.65, 1), (A_FIN, 3), (-388.6, 3), (-391.4, 3), (-394, 3)]).T      # rangs, et leur portée : 1, la cuvette seule ; 3, le tour complet
    n = int(np.ceil(max(colonnes_cone(v) for v in (A_CONE, -372.0, -383.2, -394.0)))); h = np.array([colonnes_cone(v, n) for v in a]); th = np.concatenate([-h[:, ::-1], h[:, 1:]], 1); P = surf_cone(th, a[:, None]); N = nor_cone(th, np.broadcast_to(a[:, None], th.shape)); e, C, r = th[-1], np.array([0, 20.25]), .24

    def bout(z):
        """points de la coque à la distance z devant le plan du bout."""
        u = np.full(len(e), -402.5)
        for _ in range(30): u = .5 * u + .5 * (A_BOUT(coque_lisse(e, u)[:, 1]) + z)
        return coque_lisse(e, u)

    def rentre(q, z, d): v = q[:, :2] - C; q = q.copy(); q[:, :2] -= v * (d / np.linalg.norm(v, axis=1))[:, None]; q[:, 2] = A_BOUT(q[:, 1]) + z; return q
    q = bout(r); nb = np.array([0, -.36, -1.0]) / math.hypot(1, .36); L = [coque_lisse(e, a[-1] + (q[:, 2] - a[-1]) * t) for t in (.36, .70)] + [q]; M = [nor_cone(e, v[:, 2]) for v in L]; f = np.array([22.5, 45, 67.5, 90]); L += [rentre(bout(r * (1 - sn(g))), r * (1 - sn(g)), r * (1 - cs(g))) for g in f]; M += [unit(cs(g) * M[2] + sn(g) * nb) for g in f]; P, N = np.concatenate([P, np.array(L)]), np.concatenate([N, np.array(M)]); P[:, -1] = P[:, 0]; N[:, -1] = N[:, 0]; note(P, N)
    tz = anneau_peau(); Z = S.point(tz, A_CONE); Z[-1] = Z[0]; note(Z, nor_cone(tz, np.full(len(tz), A_CONE))); s = arc(Z[None], 1)[0]; s -= s[len(Z) // 2]
    z = np.r_[z, np.full(len(P) - len(z), 3)]; y = np.abs(P[10, :, 1] - 17.3); k = np.where((y < 2.35) & (np.abs(P[10, :, 0]) > .5) & (P[10, :, 1] < 19.6), 1, 3); L = arc(P, 1); L -= L[:, n:n + 1]
    return tresse(P[1:], np.stack([L, -P[..., 2]], -1)[1:], [np.where(z[1:] >= i)[0] for i in k], EXT, (Z, np.c_[s, -Z[:, 2]])) + bouche(P[-1, :-1], EXT)
# ------------------------------------------------------------------ emplanture
# @avant collet
def grille_collet(u):
    """profil du congé en travers, pour chaque u : bride, congé concave, lèvre ; et ses normales là où elles sont connues d'avance."""
    f, p, C, Nf, D = coin(u, 0, 0, 0, 0, 0); wf, tf, wl = W_BRIDE(u), W_CONGE(u), W_LEVRE(u); wp = np.maximum(wl - .32, .45 * wl); A, Bp = f(tf, .055), p(wp, .10); K = C + .06 * Nf; k = np.array([.18, .38, .60, .81]); wm = .5 * (wf + tf)
    G = np.stack([f(wf, -.03), f(wf - .014, .040), f(wf - .060, .055), f(wm, .055), A] + [(1 - q) ** 2 * A + 2 * q * (1 - q) * K + q ** 2 * Bp for q in k] + [Bp, p(wl - .08, .10), p(wl - .014, .072), p(wl, -.03)], 1); nf = [unit(f(w, .9) - f(w, .1)) for w in (wf - .014, wf - .060, wm, tf)]; np_ = [unit(p(w, .9) - p(w, .1)) for w in (wp, wl - .08, wl - .014)]; dk = [2 * (1 - q) * (K - A) + 2 * q * (Bp - K) for q in k]
    return G, C, Nf, D, nf, np_, dk
def collet():
    """congé d'emplanture gauche : bride vissée sur la coque, congé concave, lèvre arrondie sur le plan ; il contourne le bord d'attaque. Dessous ouvert, noyé."""
    r = np.linspace(-1, 1, 421) * math.sqrt(12.4); q = lambda r: r * np.abs(r); g = grille_collet(q(r))[0]; c = np.zeros(420)
    for j, ang in ((2, 9.0), (7, 8.0), (10, 11.0)): d = np.diff(g[:, j], axis=0); l = np.linalg.norm(d, axis=1); v = d / np.maximum(l, 1e-9)[:, None]; w = np.degrees(np.arccos(np.clip((v[1:] * v[:-1]).sum(1), -1, 1))); w = np.convolve(np.pad(.5 * (np.r_[w[0], w] + np.r_[w, w[-1]]), 3, mode="edge"), np.ones(7) / 7, "valid"); c = np.maximum(c, np.hypot(w / ang, l / 2.3))
    c = np.r_[0, np.cumsum(c)]; m = int(np.ceil(c[-1])); r = np.interp(np.linspace(0, c[-1], m + 1), c, r); r[np.argmin(np.abs(r))] = 0.0; u = q(r); G, C, Nf, D, nf, np_, dk = grille_collet(u); e = .02; du = (grille_collet(np.clip(q(r + e), -12.4, 12.4))[0] - grille_collet(np.clip(q(r - e), -12.4, 12.4))[0]); N = np.full(G.shape, np.nan); N[:, 1] = unit(nf[0] + .8 * D); N[:, 2:5] = np.stack(nf[1:], 1)
    for i in range(4): n = unit(np.cross(dk[i], du[:, 5 + i])); N[:, 5 + i] = np.where(((nf[3] + np_[0]) * n).sum(1)[:, None] < 0, -n, n)
    N[:, 9], N[:, 10] = np_[0], np_[1]; t = unit(G[:, 11] - G[:, 9]); N[:, 11] = unit(np_[2] + .8 * unit(t - (t * np_[2]).sum(1)[:, None] * np_[2])); O = C - .12 * Nf
    for i in (0, -1): d = A_JOINT + .02 - G[i, :, 2]; G[i, :, 2] += d; G[i, :, 0] += .165 * d; O[i] += [.165 * (A_JOINT + .02 - O[i, 2]), 0, A_JOINT + .02 - O[i, 2]]      # bouts droits, contre le joint avant du cône
    note(G, N); return nappe(G, EXT, ref=4) + bouche(np.vstack([G[0], O[:1]]), NOIR) + bouche(np.vstack([G[-1], O[-1:]]), NOIR)      # les bouts, sombres, sont la fente du joint [M N2PD]
def joint_cone(s):
    """joint de caoutchouc entre le cône et le plan, derrière le congé d'emplanture (s = -1 dessus, 1 dessous) : bande noire un peu bombée, aux deux bouts coupés ; devant, dessous, un filet mince rejoint le congé. Dessous ouvert, noyé."""
    u = lie(12.46, 13.42, 13.65, 13.87, 15.3, 17.3, 20, 23, 25.2, 26.4) if s > 0 else lie(13.8, 14.6, 15.8, 17.6, 20.2, 23, 25.2, 26.4); f, p, C, Nf, D = coin(s * u, 0, 0, 0, 0, 0); g = np.interp(u, *H_JOINT[s]); lo, hi = np.zeros(len(u)), np.full(len(u), 1.6)
    for _ in range(30): w = .5 * (lo + hi); Q = f(w, 0); m = -s * (Q[:, 1] - y_plan(Q[:, 0], Q[:, 2], -s)) < g; lo, hi = np.where(m, w, lo), np.where(m, hi, w)
    G = np.stack([f(w, -.03), f(.93 * w, .055), f(.50 * w, .088), p(.085, 0), p(.075, -.05)], 1); O = C - .12 * Nf; return nappe(G, "joint_caoutchouc", ref=2) + somme([bouche(np.vstack([G[i], O[i][None]]), "joint_caoutchouc") for i in (0, -1)])
def joint_pied():
    """joint noir au pied de la dérive, à gauche. Dessous ouvert, noyé."""
    a = np.r_[-302.15, np.linspace(-304, -341, 11), -343.6]; x, y = pied_derive(a); h = np.interp(-a, [302.1, 306, 335, 343.8], [.22, .46, .42, .24]); F1, F2, F3 = sur_derive(y + h, a, -.03), sur_derive(y + h - .02, a, .035), sur_derive(y + .35 * h, a, .10); R1, R2 = S.toit(x + .12 + .45 * h, a, .03), S.toit(x + .14 + .45 * h, a, -.03); G = np.stack([F1, F2, F3, R1, R2], 1); return nappe(G, "joint_noir", ref=2) + bouche(G[0], "joint_noir") + bouche(G[-1], "joint_noir")
def bouchons_pied():
    """obturateur rond et petit trou de purge au pied de la dérive, à gauche [M N14NX]."""
    return somme([revolution([(-.05, r), (.018, r), (.03, r - .035), (.03, .72 * r), (.012, .64 * r), (.012, 0)] if n > 12 else [(-.04, r), (.012, r - .01), (.012, 0)], n, "caoutchouc_noir").T(repere(tuple(sur_derive(y, a)), tuple(nor_derive(y, a)), (0, 0, 1))) for y, a, r, n in ((31.32, -339.9, .44, 20), (29.35, -341.08, .09, 8))])
# ------------------------------------------------------------------ feu
def feu():
    """feu arrière blanc, au bout biais du cône : bague de métal claire et bombée, à deux encoches de démontage, fond sombre, diodes en « I » (deux rangées de part et d'autre d'un bloc central) au phosphore jaune, deux blocs noirs, glace en dôme [M 960 vu de derrière, guide Daher p. 45 ; N2PD]. Dos ouverts, enterrés dans le cône."""
    M = repere(tuple(C_FEU), tuple(N_FEU), (0, 1, 0)); q = revolution([(-.40, .985), (.095, .985), (.140, .962), (.156, .915), (.153, .850), (.125, .800), (-.03, .790)], 32, "alu_brosse", seuil=70) + revolution([(-.03, .790), (-.03, .62), (-.05, 0)], 24, "phare_fond", seuil=20)

    def bloc(x, y, lx, ly, z, fin, zb=-.05, c=0.0):
        """boîtier sans dessous, x vers le haut, y en travers."""
        s = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]) * .5; R = np.stack([np.c_[x + (lx - 2 * d) * s[:, 0], y + (ly - 2 * d) * s[:, 1], np.full(5, w)] for d, w in (((0, zb), (0, z - c), (c, z)) if c else ((0, zb), (0, z)))]); return nappe(R, fin) + nappe(np.stack([R[-1][[0, 1]], R[-1][[3, 2]]]), fin)
    puce = lambda x, y, lx, ly, z: nappe(np.array([[(x - lx / 2, y - ly / 2, z), (x - lx / 2, y + ly / 2, z)], [(x + lx / 2, y - ly / 2, z), (x + lx / 2, y + ly / 2, z)]]), "diode_blanche")      # tournée vers l'arrière par construction
    q = q + bloc(0, 0, .52, .34, .39, "phare_diode"); e = somme([puce(i * .085, j * .080, .125, .115, .396) for i in (-1, 1) for j in (-1, 1)])      # bloc central : feu de position (centres entre y 19,76 et 20,24 : l'export les reconnaît ainsi)
    for s in (1, -1): q = q + bloc(0, s * .385, .36, .27, .43, "noir_brillant", c=.02) + bloc(0, s * .870, .105, .075, .162, "noir_satin", .08)
    for x, n in ((.455, 6), (-.458, 5)): l = .128 * n; q = q + bloc(x, 0, .32, l + .05, .37, "phare_diode") + bloc(x + math.copysign(.185, x), 0, .035, l + .05, .44, "phare_optique"); e = e + somme([puce(x + i * .066, (k - (n - 1) / 2) * l / n, .092, .094, .376) for i in (1, -1) for k in range(n)])      # rangées : éclats, chacune sous sa réglette réfléchissante
    g = revolution([(1.155, 0)] + [(.38 + .775 * sn(a), .775 * cs(a)) for a in (72, 54, 36, 18, 0)] + [(.02, .775)], 28, "verre_feu", seuil=80); return q.T(M), g.T(M), decal(e.T(M))
