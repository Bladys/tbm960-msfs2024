# ================================================================== la ligne du joint : pres de la peau partout, 1,12 in plus profonde derriere les charnieres (bas du montant avant) [M] n330kt_ml_pil, n330kt_XF
PI_ = math.pi
S0 = 12.2                                                                            # origine des boucles : l'arriere du seuil
BAS = (3.4, 12.2)                                                                    # zone du seuil
TRANS = [(102.0, 104.9), (117.6, 120.4)]; PROF = 1.12


def tr_(s): return S0 + (np.asarray(s, float) - S0) % TOUR
def ch(s): s = tr_(s); return lisse_(s, *TRANS[0]) * (1 - lisse_(s, *TRANS[1]))


def pas_s(s0=S0, s1=None, pas=3.0, tol=.014, plus=(), fin=.45):
    """abscisses utiles du contour entre s0 et s1 (tout le tour par defaut) : coins fideles a tol, pas au plus de pas, transitions plus fines, valeurs ajoutees plus."""
    b = s1 is None; s1 = s0 + TOUR if b else s1; d = np.linspace(s0, s1, max(3, int((s1 - s0) / .2))); Q = au(d)[0]; Z = epure(Q, tol, False); s = [d[np.linalg.norm(Q - z, axis=1).argmin()] for z in Z]; s[0], s[-1] = s0, s1
    for a, c in TRANS:
        for k in (-1, 0, 1): s += [v for v in np.arange(a, c + .01, fin) + k * TOUR if s0 < v < s1]
    s = np.array(sorted(s)); g = [s[0]]                                              # retire les voisins trop proches (sauf valeurs imposees)
    for v in s[1:]:
        if v - g[-1] > .22: g.append(v)
    if s1 - g[-1] < .22 and len(g) > 1: g.pop()
    g = [v for v in g if not any(abs(v - p) < .2 for p in plus)]; s = np.array(sorted(set(g + list(plus)) | {s1})); r = []
    for a, c in zip(s[:-1], s[1:]): n = max(1, math.ceil((c - a) / pas - 1e-6)); r += [a + (c - a) * i / n for i in range(n)]
    r = np.array(r + ([] if b else [s1])); return r


def file_(s, PR, fin, ferme=False, **k):
    """moulure a section variable le long des abscisses s ; PR : tableau (len(s), m, 2) de points (e, d)"""
    q, w, _ = au(s); return moulure_v(q, PR, fin, ferme, W=w, **k)


# ================================================================== porte : tole exterieure, caisson, joint
PIVOT_AY, STADE = (-132.64, 5.90), (7.72, 1.86)                                      # pivot du levier exterieur (a, y) ; longueur et hauteur de la cuvette [M] (fiche : a -131,7 a -139,5 ; y 4,9 a 6,9)


def rep_poignee(d=0.0):
    """repere de la poignee exterieure : origine sur l'axe du levier, X vers l'arriere (le bout du levier), Y vers le bas, Z dehors."""
    q = ay([PIVOT_AY])[0]; M = T.reperes(K, q[None], d, (0.0, -1.0))[0]; x = np.array([0, 0, -1.0]); z = M[:3, 2]; x = _n(x - (x @ z) * z); M[:3, 0], M[:3, 1] = x, np.cross(z, x); return M


def plat(M, P):
    """points (x, y) du plan d'un repere pose sur la peau -> (u, a)."""
    P = np.atleast_2d(np.asarray(P, float)); return K.de_points(P[:, :1] * M[:3, 0] + P[:, 1:2] * M[:3, 1] + M[:3, 3])


def stade(l, h, cx=0.0, cy=0.0, n=20):
    r = h / 2; a = np.linspace(-90, 90, n) * RAD; D = np.stack([cx + l / 2 - r + r * np.cos(a), cy + r * np.sin(a)], 1); return np.r_[D, np.stack([cx - l / 2 + r - r * np.cos(a), cy - r * np.sin(a)], 1)]


M_POI = rep_poignee(); CX_POI = STADE[0] / 2 - .94                                   # la cuvette commence .94 in devant le pivot
PHARE_H = np.array([26.0, -5.40, -128.43])                                           # phare de givre [M]
M_PH = T.reperes(K, K.de_points(PHARE_H[None]), 0.0, (0.0, 1.0))[0]; PHARE_L = (1.32, 1.50)          # fenetre du phare : X vers le nez, Y vers le haut


def porte_tole():
    trous = [F.dans(K, "vitre_pilote", F.JEU), plat(M_POI, stade(*STADE, cx=CX_POI)), plat(M_PH, X.rect(*PHARE_L, .30, pas=15))]
    o = T.tole("PP_PEAU", K, F.panneau("pilote")[1], trous=trous, d0=-F.EP_PEAU, d1=0.0, maille=(2.1, 4.6), biseau=.02, fin="fuselage_ext", fin_dos="peinture_noire", fin_chant="peinture_noire", bord=(1.3, 3.6))
    return [dict(p=o, nom="PP_PEAU", os_=PP, atlas="D", densite=1.3, eclate=(16, 0, 0), ref="[M]", libelle="Tôle extérieure de la porte d'accès du pilote, percée pour la glace, la poignée et le phare de givre")]


# joint tubulaire : demi-axes .30 (vers la baie) et .28 (en profondeur) ; aile du caisson : au ras du joint a l'arriere, loin sous lui derriere les charnieres [M] bandes redressees de t980_pilote_z et n330kt_ml_pil
D_BRIDE = [(S0, -.62), (16.0, -.58), (54.0, -.58), (57.5, -.68), (72.0, -.68), (97.0, -.73), (128.0, -.75), (S0 + TOUR, -.62)]


def d_tube(s): return -.33 - PROF * ch(s)
def d_bride(s): h = ch(s); return (1 - h) * np.interp(tr_(s), *np.array(D_BRIDE).T) - 1.80 * h


VIS_DOREES = [(87.23, -.70), (98.64, -1.06), (99.79, -1.04), (101.80, -1.06), (108.82, -.86), (113.43, -.88), (118.44, -1.02), (123.56, -.86)]           # fixations dorees de l'aile du caisson, pan oblique, avant et coin du bas : (s, e) [M] n330kt_ml_pil


def caisson():
    s = pas_s(pas=3.4, tol=.024, fin=.6); h = ch(s); dc = d_tube(s); db = d_bride(s); y = K.point(au(s)[0])[:, 1]; bas = lisse_(tr_(s), 104.5, 108.5) * (1 - lisse_(tr_(s), 121.5, 126.0)); n = len(s); PR = np.zeros((n, 8, 2)); ea = -.60 + .40 * h; da = dc + .25; fi = -2.15 - .55 * bas
    for i, (e, d) in enumerate(((ea, -.056), (ea, da), (-.64, da), (-.64, db), (fi, db), (fi, db + .06), (-.86, db + .06), (-.86, -.056))): PR[:, i, 0] = e; PR[:, i, 1] = d
    L = [dict(p=file_(s, PR, "peinture_noire", True), nom="PP_CAISSON", os_=PP, atlas="D", densite=.9, eclate=(11, 0, 0), ref="[M] [P]", libelle="Caisson noir de la porte : chant et aile intérieure qui portent le joint et la garniture")]
    s = pas_s(pas=3.2, tol=.018, fin=.55); n = len(s); dc = d_tube(s); a = np.linspace(0, 2 * PI_, 8, endpoint=False) + PI_ / 8; PR = np.stack([np.broadcast_to(-.37 + .315 * np.cos(a), (n, 8)), dc[:, None] + .295 * np.sin(a)], 2)
    L.append(dict(p=X.lisse(file_(s, PR, "cadre_porte_gris", True), 60), nom="PP_JOINT_TUBE", os_=PP, atlas="D", densite=.9, eclate=(8, 0, 0), ref="[M] [P]", libelle="Joint tubulaire gris clair qui s'écrase contre l'encadrement quand la porte est fermée ; il plonge derrière les charnières"))
    return L


def fixations():
    """fixations dorees sur l'aile du caisson, visibles entre le joint et la garniture du chant avant [M] n330kt_ml_pil"""
    vis = revolution([(-.02, .185), (.014, .18), (.02, .13), (.085, .10), (.095, 0)], 8, "cadmium_jaune", seuil=50); return T.seme(vis, [rep_peau(au([v], e)[0], float(d_bride(v)), dedans=True)[0] for v, e in VIS_DOREES])
