S="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges/src/"
def edite(f,L):
    s=open(S+f,encoding="utf8").read()
    for a,b in L: assert s.count(a)==1,(f,s.count(a),a[:80]); s=s.replace(a,b)
    open(S+f,"w",encoding="utf8",newline="\n").write(s)
# ---- siege.py
edite("siege.py",[
('''    P.append(Panneau("dossier_coque", coque, ts, XC[2:-2], "coque", False, densite=.28)); P.append(Panneau("dossier_coque_bord", coque, ts, XC[-3:], "coque", False, miroir=True, densite=.70)); q = np.r_''',
'''    hc = c.flanc(ts, np.ones(len(ts)))[..., 1]; tc = ts[int(np.argmin(np.abs(hc - 563.0)))]; vus = ts[(ts <= tc) & (hc >= H_CACHE - 12)]      # au-dessus de tc : le bout d'epaule ; sous H_CACHE, le milieu du dos est entierement cache par le corps rigide : pas de faces
    P.append(Panneau("dossier_coque", coque, vus, [-.93, 0, .93], "coque", False, densite=.28)); P.append(Panneau("dossier_coque_bord", coque, ts[ts <= tc], XC[-3:], "coque", False, miroir=True, densite=.70)); q = np.r_'''),
('''xc = np.array(XC)
    def boucle(t0):
        A = c.dessus(np.full(len(q), t0), q); D = c.flanc(np.full(len(w), t0), w); return np.vstack([A, D, coque(''','''xc = np.array([-1, -.985, -.93, .93, .985, 1])
    def boucle(t0):
        A = c.dessus(np.full(len(q), t0), q); D = c.flanc(np.full(len(w), t0), w); return np.vstack([A, D, coque('''),
('''[("dossier_haut", boucle(c.L), (0, 0, -1), .7, "coque"), ("dossier_bas"''','''[bout_epaule(c, coque, ts, tc), ("dossier_bas"'''),
('''def dossier():
    c = C.dossier()''','''H_CACHE = 425.0                                           # sous cette hauteur, le corps rigide couvre tout le milieu du dos


def bout_epaule(c, coque, ts, tc, r=13.0):
    """Bout arriere du dossier : le cuir roule de la crete vers le dos en une seule surface ronde, au lieu d'un creux ferme a plat. En long : tangente au dessus, puis au dos ; en travers : quart de rond de r mm jusqu'au bout de la bande du ruban et au bord du flanc."""
    from scipy.spatial import Delaunay
    from mailles import arap
    L = c.L; qa = np.linspace(0, 2, 801); XA = c.dessus(np.full(801, L), qa)[:, 0]; X1 = XA[-1]; qd = lambda s: np.interp(np.asarray(s) * X1, XA, qa); d1 = .5
    qb = np.linspace(2, 3, 60); tb = np.linspace(L, tc, 160)[1:]; B = np.vstack([c.dessus(np.full(60, L), qb), c.flanc(tb, np.ones(159))]); lb = np.r_[0, np.cumsum(np.linalg.norm(np.diff(B, axis=0), axis=1))]; lb /= lb[-1]; bord = lambda w: np.stack([np.interp(w, lb, B[:, i]) for i in range(3)], -1)
    def H(s, w):
        A = c.dessus(np.full(s.shape, L), qd(s), 1); TA = u(A - c.dessus(np.full(s.shape, L - d1), qd(s), 0) + c.dessus(np.full(s.shape, L), qd(s), 0) - A + 0.0) if False else u(c.dessus(np.full(s.shape, L), qd(s), 0) - c.dessus(np.full(s.shape, L - d1), qd(s), 0)); D = coque(np.full(s.shape, tc), s); TD = u(coque(np.full(s.shape, tc - d1), s) - D); k = np.linalg.norm(D - A, axis=-1, keepdims=True); w = w[..., None]; return A * (1 - 3 * w ** 2 + 2 * w ** 3) + D * (3 * w ** 2 - 2 * w ** 3) + k * (TA * (w - 2 * w ** 2 + w ** 3) + TD * (w ** 3 - w ** 2))
    def F(w, s):
        w, s = np.broadcast_arrays(np.asarray(w, float), np.asarray(s, float)); a, sg = np.minimum(np.abs(s), 1.0), np.where(s < 0, -1.0, 1.0); e = np.clip((a * X1 - X1 + r) / r, 0, 1); g = 1 - np.sqrt(np.clip(1 - e * e, 0, 1)); p = H(a, w) + (bord(w) - H(np.ones(a.shape), w)) * g[..., None]; return p * np.stack([sg, np.ones(a.shape), np.ones(a.shape)], -1)
    qt = np.unique(np.r_[QC2, QB]); st = np.interp(qt, qa, XA) / X1; tf = ts[(ts >= tc - 1e-6)][::-1]; wb = np.r_[[np.interp(q_, qb, lb[:60]) for q_ in QR[1:]], np.interp(-tf[1:-1], -tb, lb[60:])]; R_ = [(0.0, s) for s in st] + [(w, 1.0) for w in wb] + [(1.0, s) for s in (0, .93, .985, 1.0)]; e_ = 1 - r / X1 * (1 - np.array([0, .45, .80, .95])); R_ += [(w, s) for w in (.22, .5, .78) for s in (0, .55, *e_)]
    pts = np.array(R_); pts = np.unique(np.round(np.vstack([pts, pts * [1, -1]]), 9), axis=0); w, s = pts.T; V = F(w, s); lw = 40.0; plan = np.stack([s * X1 * (1 + .02 * np.sin(np.pi * w)), w * lw + 1.2 * (1 - s * s) * (2 * w - 1)], 1); f = Delaunay(plan).simplices; ar = np.abs(np.cross(plan[f[:, 1]] - plan[f[:, 0]], plan[f[:, 2]] - plan[f[:, 0]])); f = f[ar > .05]      # bords un peu bombes : aucun triangle plat le long du contour
    n = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); f = np.where(((n * np.array([0, .3, -1])).sum(1) < 0)[:, None], f[:, ::-1], f)
    h = 2e-3; sn = np.sign(s) * np.minimum(np.abs(s), 1 - .004); dw = F(np.minimum(w + h, 1), sn) - F(np.maximum(w - h, 0), sn); ds = F(w, sn + h) - F(w, sn - h); N = u(np.cross(dw, ds)); N = np.where(((N * np.array([0, .3, -1])).sum(1) < 0)[:, None] & (np.abs(s) < .97)[:, None], -N, N); N = np.where((N[:, 0] * s < -.05)[:, None] & (np.abs(s) > .97)[:, None], -N, N)
    uv0 = np.stack([s * X1, -w * lw], 1); uv, sv = arap(V, f, uv0); return dict(nom="dossier_haut", V=V, f=f, N=N, uv=uv - uv.min(0), tq=np.stack([w, s], 1), densite=.7, genre="coque", surface=F)


def dossier():
    c = C.dossier()'''),
])
edite("siege.py",[('''TA = u(A - c.dessus(np.full(s.shape, L - d1), qd(s), 0) + c.dessus(np.full(s.shape, L), qd(s), 0) - A + 0.0) if False else u(''','''TA = u(''')])
# ---- mailles.py
edite("mailles.py",[('''    def fini(s, soude=.02):''','''    def fermeture(s, nom, V, f, N, uv, tq, densite, genre, surface=None):
        """Ferme une ouverture par une surface ronde deja maillee (triangles), avec ses normales et son depliage."""
        i = len(s.pan); s.pan.append(type("B", (), dict(nom=nom, genre=genre, F=None, miroir=False, densite=densite, surface=staticmethod(surface)))()); f4 = np.c_[f, np.full(len(f), -1)]; h = np.where(f4 < 0, 0, f4); g = f4.copy(); g[f4 >= 0] += s.k; s.V.append(V); s.F.append(g); s.k += len(V); s.N.append(N[h]); s.UV.append(uv[h]); s.TQ.append(tq[h]); m = len(f); s.PAN += [i] * m; s.COTE += [1] * m; s.DENS += [densite] * m; return s

    def fini(s, soude=.02):''')])
edite("export_np.py",[('''        for p in P: n.panneau(p, bavard=False)
        for b in B: n.bouchon(*b)
        n.fini(); n.controle(); n.pose = pose''','''        for p in P: n.panneau(p, bavard=False)
        for b in B: n.fermeture(**b) if isinstance(b, dict) else n.bouchon(*b)
        n.fini(); n.controle(); n.pose = pose''')])
