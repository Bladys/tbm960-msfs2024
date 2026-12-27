# @apres W_BL
import surface_lisse as SL, maille_peau as MP, bandes_lisses as PL, pieces_fus_empennage as QE


def sur_peau(x, a, dessous=False):
    """points et normales de la peau, toit ou ventre : la surface lisse sur laquelle la tôle est réellement maillée."""
    x, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(a, float)); t = S.theta_x(x, a, dessous); return MP.surface(t, a), SL.normale(t, a)


def sur_flanc(y, a, cote):
    y, a = np.broadcast_arrays(np.asarray(y, float), np.asarray(a, float)); t = S.theta_y(y, a, cote); return MP.surface(t, a), SL.normale(t, a)


def carte_de(M, C):
    """contour (x, y) d'une semelle -> carte locale de la peau et contour (u, a) direct."""
    C = np.asarray(C, float); P = en_h(M, np.c_[C, np.zeros(len(C))]); c = P.mean(0); k = PL.Carte(math.degrees(math.atan2(c[0], c[1] - float(S.YC(c[2]))))); return k, T.direct(k.de_points(P))


# @ote cordon joint_plat vis lofte adoucit
# @apres carte_de
def pied(M, C, bande="mastic_peint", e=.075, k=1.5, leve=.008):
    """joint au pied d'une semelle de contour C (repère local) : bande de tôlerie posée sur la peau, son milieu à e du bord. Le mastic peint n'a que du relief : sa couleur est celle de la peau, quelle que soit la livrée."""
    c, Q = carte_de(M, C); return autour(c, Q, bande, e, k, leve)


# @apres carte_de
def autour(c, Q, bande="mastic_peint", e=.075, k=1.5, leve=.008):
    """la même autour d'un contour (u, a) de la carte c."""
    Q = T.decale(T.direct(Q), e); return QE.filet((c.point(Q), c.normale(Q)), bande, k, True, leve)


# @apres carte_de
def noir(M, C, e=.035, k=.62): return pied(M, C, "joint_noir", e, k)                  # trait de mastic sombre de 2,5 mm [P N90KJ]


# @apres carte_de
def semis(P, N, d, tour=0.0, bande="vis_inox"):
    """têtes de vis de diamètre d aux points P de normales N : décalcomanies de deux triangles, posées à plat."""
    s, QE._PEAU[0] = QE._PEAU[0], None
    try: return QE.tetes((P, N), bande, d, .004, tour)
    finally: QE._PEAU[0] = s


# @apres carte_de
def tetes(M, P, d, z=0.0, tour=0.0): P = np.asarray(P, float); return semis(en_h(M, np.c_[P, np.full(len(P), z)]), np.tile(M[:3, 2], (len(P), 1)), d, tour)      # les mêmes aux points (x, y) du repère M, à la hauteur z


# @apres carte_de
def serre3(s, k=3):
    """abscisses d'un demi-contour k fois plus serrées : une sur k est d'origine. Les normales se calculent sur la pile serrée, la maille ne garde que l'origine."""
    f = np.arccos(1 - 2 * np.clip(s, 0, 1)); f = np.interp(np.arange(k * (len(f) - 1) + 1) / k, np.arange(len(f)), f); return (1 - np.cos(f)) / 2


class Coque:
    """maillage direct à normales exactes, dans le repère local d'une pièce : anneaux cousus, plats, puits de vis, révolutions."""
    UP = np.array([0, 0, 1.0])

    def __init__(self, fin=BL): self.v, self.f, self.n, self.u, self.m, self.fin = [], [], [], [], [], fin
    def pts(self, P): i = len(self.v); self.v += [np.asarray(p, float) for p in P]; return list(range(i, len(self.v)))
    def face(self, I_, N, U): self.f.append(tuple(int(i) for i in I_)); self.n.extend(N); self.u.extend(U); self.m.append(self.fin)

    def bande(self, A, B, Na, Nb, u0=(0, 0)):
        """quadrilatères entre l'anneau A et l'anneau B placé dessous ou dehors, tous deux dans le sens direct vu du dessus."""
        n = len(A); V = self.v; s = np.r_[0, np.cumsum([np.linalg.norm(V[B[(i + 1) % n]] - V[B[i]]) for i in range(n)])]; t = np.mean([np.linalg.norm(V[a] - V[b]) for a, b in zip(A, B)])
        for i in range(n): j = (i + 1) % n; self.face((A[i], B[i], B[j], A[j]), (Na[i], Nb[i], Nb[j], Na[j]), [(u0[0] + s[i], u0[1] + t), (u0[0] + s[i], u0[1]), (u0[0] + s[i + 1], u0[1]), (u0[0] + s[i + 1], u0[1] + t)])

    def dessus(self, D, I_, N, bords, U=None):
        """nappe triangulée : D positions dans le plan déroulé, I_ sommets, N normales, bords : boucles d'indices dans D, le contour extérieur en dernier ; l'intérieur des autres reste vide. U : positions pour l'image, D par défaut."""
        from mathutils.geometry import delaunay_2d_cdt
        E = [(b[i], b[(i + 1) % len(b)]) for b in bords for i in range(len(b))]; D = np.asarray(D, float); V2, _, F2, ov, _, _ = delaunay_2d_cdt([tuple(x) for x in D.tolist()], E, [], 1, 1e-6)
        if len(V2) != len(D) or not all(ov): raise RuntimeError("nappe : %d points pour %d, bord croise en %s" % (len(V2), len(D), [tuple(round(x, 4) for x in v) for v, o in zip(V2, ov) if not o][:4]))
        ix = [o[0] for o in ov]; F2 = [[ix[i] for i in t] for t in F2]; m = D[np.array(F2)].mean(1); vide = np.zeros(len(F2), bool)
        for b in bords[:-1]: vide |= T.dedans(m, D[b])
        for t, v in zip(F2, vide):
            if v: continue
            if np.cross(D[t[1]] - D[t[0]], D[t[2]] - D[t[0]]) < 0: t = t[::-1]
            self.face([I_[i] for i in t], [N[i] for i in t], [(D if U is None else U)[i] for i in t])

    def puits(self, A, c, r, zf, u0, paroi="alu_brosse", fond="fond_vis"):
        """trou borgne sous l'anneau A : paroi de métal nu (l'insert, vu sur l'AT575-126) et fond sombre où se pose la tête de vis."""
        m = len(A); an = np.array([math.atan2(self.v[i][1] - c[1], self.v[i][0] - c[0]) for i in A]); co = np.stack([np.cos(an), np.sin(an), 0 * an], 1); C = self.pts(np.array([c[0], c[1], zf]) + r * co); q = 2 * PI * r / m; z = max(self.v[i][2] for i in A); f = self.fin; self.fin = paroi
        for i in range(m): j = (i + 1) % m; self.face((A[i], A[j], C[j], C[i]), (-co[i], -co[j], -co[j], -co[i]), [(u0[0] - i * q, u0[1] + z), (u0[0] - (i + 1) * q, u0[1] + z), (u0[0] - (i + 1) * q, u0[1] + zf), (u0[0] - i * q, u0[1] + zf)])
        self.fin = fond; self.face(C, [self.UP] * m, [(u0[0] + x, u0[1] + 1.6 + y) for x, y in r * co[:, :2]]); self.fin = f

    def empile(self, R, g, u0, bas=None, nor=None):
        """anneaux R (n, 3) cousus du haut vers le bas ; g : direction sortante en plan ; normales d'après la pente entre anneaux voisins, celle du dernier peut être imposée, ou toutes (nor). Rend les sommets et les normales."""
        A = [self.pts(r) for r in R]; t = np.c_[-g[:, 1], g[:, 0], np.zeros(len(g))]; N = []; n = len(g); s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(R[-1], -1, 0) - R[-1], axis=1))]; y = u0[1]
        for i in range(len(R)): q = np.cross(R[min(i + 1, len(R) - 1)] - R[max(i - 1, 0)], t); N.append(q / np.linalg.norm(q, axis=1, keepdims=True))
        N[0] = np.tile(self.UP, (n, 1))
        if bas is not None: N[-1] = np.tile(np.asarray(bas, float), (n, 1)) if np.ndim(bas) == 1 else bas
        if nor is not None: N = nor
        for i in range(len(R) - 1):
            d = float(np.mean(np.linalg.norm(R[i + 1] - R[i], axis=1))); y -= d
            for j in range(n): k = (j + 1) % n; self.face((A[i][j], A[i + 1][j], A[i + 1][k], A[i][k]), (N[i][j], N[i + 1][j], N[i + 1][k], N[i][k]), [(u0[0] + s[j], y + d), (u0[0] + s[j], y), (u0[0] + s[j + 1], y), (u0[0] + s[j + 1], y + d)])
        return A, N

    def nappe(self, R, u0, bouts=(True, True), rangs=None, pas=1, ferme=True):
        """anneaux quelconques (m, n, 3) empilés du bas vers le haut, sens direct vu du dessus : normales par différences centrées sur la pile serrée, dont la maille ne garde que les rangs donnés et une colonne sur pas (ou celles de la liste pas) ; bouts fermés par un plat. ferme = False : nappe ouverte, les colonnes ne font pas le tour."""
        R = np.asarray(R, float); W = np.roll(R, -1, 1) - np.roll(R, 1, 1)
        if not ferme: W[:, 0], W[:, -1] = R[:, 1] - R[:, 0], R[:, -1] - R[:, -2]
        N = np.cross(W, np.concatenate([R[1:2] - R[:1], R[2:] - R[:-2], R[-1:] - R[-2:-1]])); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12); g = np.arange(len(R)) if rangs is None else np.asarray(rangs); p_ = np.arange(R.shape[1])[::pas] if np.ndim(pas) == 0 else np.asarray(pas); R, N = R[g][:, p_], N[g][:, p_]; m, n = R.shape[:2]; I_ = [self.pts(r) for r in R]; nc = n if ferme else n - 1
        s = np.concatenate([np.zeros((m, 1)), np.cumsum(np.linalg.norm(np.diff(np.concatenate([R, R[:, :1]], 1), axis=1), axis=2), 1)], 1); s = s - s[:, n // 2:n // 2 + 1]; y = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1))]
        for i in range(m - 1):
            for j in range(nc): k = (j + 1) % n; self.face((I_[i][j], I_[i][k], I_[i + 1][k], I_[i + 1][j]), (N[i][j], N[i][k], N[i + 1][k], N[i + 1][j]), [(u0[0] + s[i][j], u0[1] + y[i]), (u0[0] + s[i][j + 1], u0[1] + y[i]), (u0[0] + s[i + 1][j + 1], u0[1] + y[i + 1]), (u0[0] + s[i + 1][j], u0[1] + y[i + 1])])
        for i, c in ((0, -1), (m - 1, 1)):
            if bouts[0 if c < 0 else 1]:
                Q = R[i] - R[i].mean(0); z = np.cross(Q, np.roll(Q, -1, 0)).sum(0); z /= np.linalg.norm(z); e = Q[0] / np.linalg.norm(Q[0]); w = np.cross(z, e); q = list(range(n))[::c]; self.face([I_[i][j] for j in q], [z * c] * n, [(u0[0] + c * float(Q[j] @ e), u0[1] + (y[-1] + 2 if c > 0 else -2) + float(Q[j] @ w)) for j in q])
        return I_

    def tourne(self, prof, n, u0, dedans=False, fins=None, lisse=False):
        """révolution autour de Z : prof = [(rayon, hauteur), ...] du bas vers le haut ou de l'axe vers le bord ; dedans : on la voit de l'intérieur. Chaque segment garde sa normale (arêtes vives), sauf lisse. Un rayon nul ferme par un plat."""
        a = np.arange(n) * 2 * PI / n; cs = np.stack([np.cos(a), np.sin(a), 0 * a], 1); pr = np.asarray(prof, float); d = np.diff(pr, axis=0); no = np.stack([d[:, 1], -d[:, 0]], 1); no /= np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-12); no = -no if dedans else no; y = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]; I_ = [None if r < 1e-9 else self.pts(r * cs + (0, 0, z)) for r, z in pr]; f = self.fin
        nq = np.r_[no[:1], no[1:] + no[:-1], no[-1:]]; nq /= np.maximum(np.linalg.norm(nq, axis=1, keepdims=True), 1e-12); vec = lambda q: q[0] * cs + (0, 0, q[1])
        for i in range(len(d)):
            self.fin = fins[i] if fins else f; A, B = I_[i], I_[i + 1]; Na, Nb = (vec(nq[i]), vec(nq[i + 1])) if lisse else (vec(no[i]),) * 2; r = max(pr[i, 0], pr[i + 1, 0])
            if A is None or B is None:
                q, z = (B, Nb) if A is None else (A, Na); up = no[i, 1] > 0; o = range(n) if up else range(n - 1, -1, -1); self.face([q[j] for j in o], [np.array([0, 0, 1.0 if up else -1.0])] * n, [(u0[0] + 20 + (1 if up else -1) * r * cs[j, 0], u0[1] + y[i] + r * cs[j, 1]) for j in o]); continue
            for j in range(n):
                k = (j + 1) % n; q = [(A[j], Na[j], j, y[i]), (A[k], Na[k], j + 1, y[i]), (B[k], Nb[k], j + 1, y[i + 1]), (B[j], Nb[j], j, y[i + 1])]; q = q[::-1] if dedans else q; self.face([w[0] for w in q], [w[1] for w in q], [(u0[0] + (-1 if dedans else 1) * 2 * PI * r * w[2] / n, u0[1] + w[3]) for w in q])
        self.fin = f; return I_

    def fond(self, A, u0): self.face(A[::-1], [-self.UP] * len(A), [(u0[0] - self.v[i][0], u0[1] + self.v[i][1]) for i in A[::-1]])

    def avec(self, K, M=None, du=0.0):
        """ajoute une autre coque, posée par le repère M."""
        o = len(self.v); M = np.eye(4) if M is None else M; self.v += list(en_h(M, np.array(K.v))); self.f += [tuple(i + o for i in f) for f in K.f]; self.n += list(np.array(K.n, float) @ M[:3, :3].T); self.u += [(u + du, v) for u, v in K.u]; self.m += K.m; return self

    def borne(self, amax=66.0):
        """une normale de coin ne s'écarte pas de plus de amax degrés de sa face : aux pointes, la dérivée du profil dégénère et ferait une tache noire."""
        i = 0; c, s = math.cos(math.radians(amax)), math.sin(math.radians(amax)); V = np.array(self.v, float)
        for f in self.f:
            q = V[list(f)]; g = np.cross(q, np.roll(q, -1, 0)).sum(0); l = np.linalg.norm(g)
            for j in range(i, i + len(f)):
                n = np.asarray(self.n[j], float)
                if l > 1e-12 and n @ g < c * l: t = n - (n @ g) / l ** 2 * g; m = np.linalg.norm(t); self.n[j] = g / l if m < 1e-9 else c * g / l + s * t / m
            i += len(f)

    def objet(self, nom, M=None): self.borne(); M = np.eye(4) if M is None else M; return T._objet(nom, en_h(M, np.array(self.v)), self.f, np.array(self.n, float) @ M[:3, :3].T, np.array(self.u, float), self.m)


# @apres galette
def pastille(C0, h, re, trous=(), rt=0.0, zf=0.0, rond=None, zb=-.05, pas=3, m=10, haut=None, bout=0.0, fin=BL):
    """pastille moulée, dessous ouvert : dessus plat, arrondi elliptique large de re (plus bout aux deux extrémités) et haut de haut (re par défaut), flanc droit, puits de vis qui peuvent entamer l'arrondi. C0 : contour direct ; rond : rayon du contour s'il est circulaire."""
    C0 = np.asarray(C0, float); n = len(C0); g = dehors(C0); K = Coque(fin); hz = haut or re; large = lambda u: re + bout * u[:, :1] ** 2

    def pose(P):                                                                # points (x, y) -> domaine deroule, point 3D, normale
        if rond is None:                                                        # distance au contour, normale interpolee le long du cote le plus proche
            B = np.roll(C0, -1, 0) - C0; t = np.clip(((P[:, None] - C0) * B).sum(2) / (B * B).sum(1), 0, 1); d = np.linalg.norm(P[:, None] - C0 - t[..., None] * B, axis=2); i = d.argmin(1); a = np.arange(len(P)); t = t[a, i][:, None]; u = g[i] * (1 - t) + g[(i + 1) % n] * t; u /= np.linalg.norm(u, axis=1, keepdims=True); r = -d[a, i]; q = 0.0
        else: r = np.linalg.norm(P, axis=1); u = P / np.maximum(r, 1e-9)[:, None]; q = rond
        e = large(u); k = np.clip((r[:, None] - q + e) / e, 0, 1); f = np.arcsin(k); N = np.c_[u * k / e, np.cos(f) / hz]; return P + u * (e * (f - k)), np.c_[P, h - hz * (1 - np.cos(f))], N / np.linalg.norm(N, axis=1, keepdims=True)
    L = [pose(rond_de(t, rt, m)) for t in trous]; nt = m * len(trous); e = large(g)
    for f in np.linspace(0, PI / 2, pas + 1): N = np.c_[g * math.sin(f) / e, np.full(n, math.cos(f) / hz)]; L.append((C0 - e * g + e * f * g, np.c_[C0 - e * (1 - math.sin(f)) * g, np.full(n, h - hz * (1 - math.cos(f)))], N / np.linalg.norm(N, axis=1, keepdims=True)))
    D, X, N = (np.concatenate([q[i] for q in L]) for i in range(3)); garde = np.ones(len(D), bool)
    for t in trous: garde[nt:] &= np.linalg.norm(X[nt:, :2] - np.asarray(t), axis=1) > rt + .05
    garde[-n:] = True; D, X, N = D[garde], X[garde], N[garde]; I_ = K.pts(X); e = len(D) - n; bords = [list(range(k * m, k * m + m)) for k in range(len(trous))] + [list(range(e, e + n))]; K.dessus(D, I_, N, bords); G = np.c_[g, np.zeros(n)]; K.bande(I_[e:], K.pts(np.c_[C0, np.full(n, zb)]), G, G, (0, 8))
    for k, t in enumerate(trous): K.puits([I_[i] for i in bords[k]], t, rt, zf, (32 + 3 * k, 0))
    return K


# @ote galette
S_SEM, S_LAM = (serre3(q) for q in (tour(lambda s: .554 * goutte_x(s), 4.11, 8, .15, .6), tour(lambda s: .19 * profil(s), 2.4, 8)))      # abscisses de la semelle et de la lame, trois fois plus serrées que la maille


def transpondeur():
    """semelle en barque à bord rond, congé court devant et derrière, large sur les côtés, lame trapézoïdale : bord de fuite d'aplomb, bord d'attaque incliné de 32 degrés, coins du haut très arrondis."""
    q, h = XPDR, XPDR["h"]; x0, x1, w = q["x0"], q["x1"], q["w"]; R = [anneau((x0 + e, 0, z), (x1 - e, 0, z), w - e, goutte_x, s=S_SEM) for z, e in ((-.06, 0), (.112, 0), (.171, .017), (.220, .055), (.256, .115))]
    xa = lambda z: .741 + .622 * (z - .88); xb = lambda z: 3.673 - .003 * (z - .88); t = lambda z: np.interp(z, [.3, .9, 3.23], [.251, .196, .156]); e = .145; z0 = .2674; rond = lambda q, p: (1 - min(1, max(0, q))) ** p
    for z in (.2674, .285, .311, .344, .391, .462, .565, .719):
        g, k = rond((z - z0) / .2125, 2.2), rond((z - z0) / .513, 1.9); f = lambda s, k=k, z=z: k * (w - e) * goutte_x(s) + (1 - k) * t(z) * profil(s); R.append(anneau((xa(z) * (1 - g) + (x0 + e) * g, 0, z), (xb(z) * (1 - g) + (x1 - e) * g, 0, z), 1, f, s=k * S_SEM + (1 - k) * S_LAM))
    rz, r0, r1 = .302, .412, .432; R.append(anneau((xa(1.8), 0, 1.8), (xb(1.8), 0, 1.8), t(1.8), profil, s=S_LAM))
    for an in (0, 15, 29, 42, 54, 66, 78, 90):
        c, s_ = math.cos(math.radians(an)), math.sin(math.radians(an)); z = h - rz * (1 - s_); k = max(.22, math.sqrt(max(0, 1 - (max(0, z - (h - .13)) / .13) ** 2))); R.append(anneau((xa(z) + r0 * (1 - c), 0, z), (xb(z) - r1 * (1 - c), 0, z), t(z) * k, profil, s=S_LAM))
    K = Coque(); K.nappe(R, (0, 0), (False, True), [0, 1, 3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 21], 3); return K


def contour_gps(e=0.0, pas=20):
    """longs côtés droits, bouts bombés à coins ronds."""
    l, w = 2.355 - e, 1.5 - e; R = 3.0; y = np.array([-.42, 0, .42]); x = l - R + np.sqrt(R * R - y * y); xc = l - R + math.sqrt(R * R - w * w); D = [(-xc, -w), (xc, -w)] + list(zip(x, y)) + [(xc, w), (-xc, w)] + [(-a, b) for a, b in zip(x[::-1], y[::-1])]
    r = [.95, .95] + [0] * 3 + [.95, .95] + [0] * 3; return np.array(adouci(D, r, pas))


def gps(nom, M, h):
    """galette d'épaisseur h, arête supérieure très arrondie : .42 po sur les flancs (photo d'une AT575-126 vue de dessus), .58 po aux bouts (profil de N90KJ, F-HAHF et N960DH)."""
    return pastille(contour_gps(), h, .42, VIS_GPS, .205, h - .46, haut=.52, bout=.16).objet(nom, M)


def contour_tas(pas=20):
    """côtés droits, bouts bombés, coins très ronds ; nez en x = 0."""
    l, w, f = TAS["l"], TAS["w"] / 2, .47; y = np.array([-1.05, 0, 1.05]); b = f * (1 - (y / w) ** 2); D = [(f, -w), (l - f, -w)] + list(zip(l - f + b, y)) + [(l - f, w), (f, w)] + list(zip((f - b)[::-1], y[::-1])); return np.array(adouci(D, ([.785] * 2 + [0] * 3) * 2, pas))


def tas(nom, M):
    """embase à lisière mince et bord très rond, deux lames en trapèze à congés ; les quatre vis sont posées par pieces()."""
    K = Coque(); C0 = contour_tas(); g = dehors(C0); n = len(C0); h, hp, hw, r = TAS["h"], .39, .118, .165; aq = np.radians([0, 45, 90]); co, si = np.r_[np.cos(aq), -np.sin(aq), -np.cos(aq), np.sin(aq)], np.r_[np.sin(aq), np.cos(aq), -np.sin(aq), -np.cos(aq)]; gl = np.stack([co, si], 1); sx, sy = np.repeat([1, -1, -1, 1], 3), np.repeat([1, 1, -1, -1], 3)

    def section(z, dx, dy, y0):                                                 # rectangle à coins ronds : bords inclinés de 9 degrés, retrait dx en long et dy en large
        xa = .728 + (z - .55) * .1574 + dx; b = hw - dy; c = max(.095 - dy, .012); return np.stack([np.where(sx > 0, TAS["l"] - xa - c, xa + c) + c * co, y0 + sy * (b - c) + c * si, np.full(12, z)], 1)
    ro = lambda z, q: q - math.sqrt(max(0, q * q - max(0, z - h + q) ** 2)); bords, D, I_ = [], [], []; o = 0
    for s in (1, -1):
        R = [section(z, ro(z, .115), ro(z, .075), s * TAS["y"]) for z in (h, h - .018, h - .060, h - .115)] + [section(hp + r * (1 - math.cos(f)), -r * (1 - math.sin(f)), -r * (1 - math.sin(f)), s * TAS["y"]) for f in np.radians([90, 45, 0])]
        A, _ = K.empile(R, gl, (0 if s > 0 else 14, -8), K.UP); K.face(A[0], [K.UP] * 12, [(x, y * 1.0 - 12 * s) for x, y, _ in R[0]]); I_ += A[-1]; D.append(R[-1][:, :2]); bords.append(list(range(o, o + 12))); o += 12
    P = [(.245 - .190 * math.sin(f), hp - .22 * (1 - math.cos(f))) for f in np.radians([0, 38, 90])] + [(.050, .105), (.015, .080), (0, .052), (0, -.12)]; R = [np.c_[C0 - e * g, np.full(n, z)] for e, z in P]; A, _ = K.empile(R, g, (0, -2), np.c_[g, np.zeros(n)]); D.append(R[0][:, :2]); I_ += A[0]; bords.append(list(range(o, o + n))); D = np.concatenate(D); K.dessus(D, I_, np.tile(K.UP, (len(D), 1)), bords)
    return K.objet(nom, M)


def iridium(nom, M, h=.87, R=1.77):
    """dessus plat et très grand arrondi (.60 po) entamé par les quatre puits : profil lu sur N90KJ ; hauteur hors tout .91 po avec le dessus du toit bombé, soit 23 mm (fiche du fabricant : 20 à 23) [O]."""
    return pastille(cercle(0, 0, R, 26), h, .60, VIS_IRI, .222, .35, rond=R).objet(nom, M)
