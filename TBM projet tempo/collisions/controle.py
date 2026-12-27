# -*- coding: utf-8 -*-
"""Controle mesure des volumes de collision, sur les copies faites par ajoute.py (dossier essai).

  python controle.py vues ETAT ...     calcule et garde les vues de l'avion visible (26 directions, 2 a 4 minutes par etat)
  python controle.py peau ETAT ...     ecart a la peau, trous, murs invisibles
  python controle.py clics [TITRE]     zones a cliquer cachees par un volume, vues de loin tout autour (titres : "portes fermees", "portes ouvertes", "cable sorti")
  python controle.py yeux              portes vues d'un oeil assis dedans, debout dedans ou debout dehors : part cachee par un volume
  python controle.py passages          encadrements des portes ouvertes et escalier

ETAT : sol (portes fermees), ouvert (tout ouvert, groupe de parc arrive), vol (train rentre, volets sortis, gouvernes braquees), milieu (portes, train et volets a mi-course).
Unites : pouces dans le calcul, centimetres dans le compte rendu."""
import itertools, os, subprocess, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "outils"), "H:/TBM 980/TBM 960/TBM projet tempo/allege"]
import numpy as np
from vue import prof, RAY, TRAV
import dessin
CM = 2.54; W = H = 900; DEMI = 262.; CENTRE = (0., 24., -190.); GARDE = os.path.join(ICI, "travail", "vues")
G = lambda a, b: {**a, **b}
ETATS = {"sol": dessin.FERME, "ouvert": dessin.OUVERT,
         "vol": {"TBM960_HELICE": dict(PROPELLER_PITCH=1.9), "TBM960_FUSELAGE": dict(GOUVERNE_DIRECTION=0, GOUVERNE_PROFONDEUR=0), "TBM960_TRAIN": dict(TRAIN_AVANT=0), "TBM960_TRAIN_GAUCHE": dict(TRAIN_PRINCIPAL_G=1e3), "TBM960_TRAIN_DROIT": dict(TRAIN_PRINCIPAL_D=1e3), "TBM960_AILE_GAUCHE": dict(VOLET_G=1e3, AILERON_G=0), "TBM960_AILE_DROITE": dict(VOLET_D=1e3, AILERON_D=0)},
         "milieu": {"TBM960_HELICE": dict(PROPELLER_PITCH=1.), "TBM960_FUSELAGE": dict(PORTE_CABINE=3.3, PORTE_PILOTE=2.6, PORTE_COFFRE=1.7, ISSUE_SECOURS=2, GOUVERNE_DIRECTION=1e3, GOUVERNE_PROFONDEUR=1e3), "TBM960_CAPOT": dict(CAPOT_PORTE_G=1.7, CAPOT_PORTE_D=1.7), "TBM960_TRAIN": dict(TRAIN_AVANT=6), "TBM960_TRAIN_GAUCHE": dict(TRAIN_PRINCIPAL_G=6), "TBM960_TRAIN_DROIT": dict(TRAIN_PRINCIPAL_D=6), "TBM960_AILE_GAUCHE": dict(VOLET_G=5, AILERON_G=1e3), "TBM960_AILE_DROITE": dict(VOLET_D=5, AILERON_D=1e3), "TBM960_GROUPE_PARC": dict(GPU_APPROCHE=6, GPU_PORTE=1.7)}}
MOD = lambda e: dessin.AVION + (("TBM960_GROUPE_PARC",) if e in ("ouvert", "milieu") else ())
DIRS = [np.array(d, float) / np.linalg.norm(d) for d in itertools.product((-1, 0, 1), repeat=3) if any(d)]


def regard(d):
    """Direction de vue et vecteur haut pour une vue prise du cote d."""
    return (tuple(-d), (0, 1, 0) if abs(d[1]) < .9 else (0, 0, 1))


def points(D, v, centre=CENTRE, demi=DEMI):
    """Point 3D de chaque pixel, en pouces (meme projection que outils/vue.py)."""
    d, h = (np.asarray(x, float) for x in v); d = d / np.linalg.norm(d); r = np.cross(d, h); r /= np.linalg.norm(r); u = np.cross(r, d); hh, ww = D.shape; L = 4000.; g = demi / L; yy, xx = np.mgrid[0:hh, 0:ww]
    sx = ((xx + .5) / ww * 2 - 1) * g * ww / hh; sy = (1 - (yy + .5) / hh * 2) * g; z = D + L; return np.asarray(centre) - d * L + (z[..., None] * (d + sx[..., None] * r + sy[..., None] * u))


# ---------------------------------------------------------------- distance point - triangles
def pt(P, T):
    """Distance de chaque point (n x 3) au plus proche des triangles (m x 3 x 3), sans tri prealable."""
    A, B, C = T[:, 0], T[:, 1], T[:, 2]; b = np.full(len(P), 1e30); n = np.cross(B - A, C - A); nn = np.einsum("ij,ij->i", n, n); ok = nn > 1e-14
    for i in range(0, len(P), 4096):
        p = P[i:i + 4096, None]; d2 = np.full((p.shape[0], len(T)), 1e30)
        for a, e in ((A, B - A), (B, C - B), (C, A - C)):
            w = p - a; t = np.clip(np.einsum("ijk,jk->ij", w, e) / np.maximum(np.einsum("ij,ij->i", e, e), 1e-20), 0, 1); q = w - t[..., None] * e; d2 = np.minimum(d2, np.einsum("ijk,ijk->ij", q, q))
        w = p - A; h = np.einsum("ijk,jk->ij", w, n); dedans = ok[None].repeat(p.shape[0], 0)
        for a, e in ((A, B - A), (B, C - B), (C, A - C)): dedans &= np.einsum("ijk,jk->ij", np.cross(e[None], p - a), n) >= 0
        d2 = np.where(dedans, np.minimum(d2, h * h / np.maximum(nn, 1e-20)), d2); b[i:i + 4096] = d2.min(1)
    return np.sqrt(b)


def proche(P, T, maxi=12., pas=10.):
    """Distance au plus proche triangle, plafonnee a maxi."""
    R = np.full(len(P), maxi); K = np.floor(P / pas).astype(int); lo, hi = T.min(1), T.max(1); o = np.lexsort(K.T[::-1]); K = K[o]; c = np.flatnonzero(np.r_[True, (K[1:] != K[:-1]).any(1), True]); X0 = None
    for a, b in zip(c[:-1], c[1:]):
        k = K[a] * pas
        if X0 is None or k[0] != X0: X0 = k[0]; s0 = np.flatnonzero((lo[:, 0] < k[0] + pas + maxi) & (hi[:, 0] > k[0] - maxi)); l0, h0 = lo[s0], hi[s0]
        q = P[o[a:b]]; q0, q1 = q.min(0) - maxi, q.max(0) + maxi; s = s0[((l0 < q1) & (h0 > q0)).all(1)]
        if not len(s): continue
        # premier rayon court pour limiter les candidats
        d = np.full(b - a, maxi)
        for r in (1.5, 4., maxi):
            f = np.flatnonzero(d >= min(r / 2, maxi) if r > 1.5 else np.ones(b - a, bool)); f = f if r == 1.5 else np.flatnonzero(d >= prec)
            if not len(f): break
            q = P[o[a:b][f]]; t = s[((lo[s] < q.max(0) + r) & (hi[s] > q.min(0) - r)).all(1)]; prec = r
            if len(t): d[f] = np.minimum(d[f], pt(q, T[t]))
        R[o[a:b]] = np.minimum(d, maxi)
    return R


def disque(M, pas):
    """Diametre (pouces) du plus grand disque contenu dans le masque, et son centre en pixels."""
    if not M.any(): return 0., (0, 0)
    n = 2 ** int(np.ceil(np.log2(max(M.shape) + 80))); F = np.fft.rfft2(M.astype(float), (n, n)); bas, c = 0, tuple(np.argwhere(M)[0]); r = 1
    while True:
        y, x = np.mgrid[-r:r + 1, -r:r + 1]; d = (x * x + y * y <= r * r).astype(float); z = np.fft.irfft2(F * np.fft.rfft2(d, (n, n)), (n, n))[r:r + M.shape[0], r:r + M.shape[1]]; k = z > d.sum() - .5
        if not k.any(): return (2 * bas + 1) * pas, c
        bas, c = r, tuple(np.argwhere(k)[0]); r += 1 if r < 12 else 2 if r < 30 else 6
        if r > 120: return (2 * bas + 1) * pas, c


# ---------------------------------------------------------------- vues de l'avion visible, gardees
def date(): return max(os.path.getmtime(os.path.join(dessin.ESSAI, f)) for f in os.listdir(dessin.ESSAI) if "LOD0.bin" in f)


def sources(): return "|".join("%s:%d:%d" % (m, os.path.getsize(f), int(os.path.getmtime(f))) for m in dessin.AVION + ("TBM960_GROUPE_PARC",) for f in ["H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model/%s_LOD0.bin" % m])


def garde_vues(e):
    os.makedirs(GARDE, exist_ok=True); (P, N, L), _ = dessin.assemble(MOD(e), ETATS[e]); t0 = time.time(); Q = P.reshape(-1, 9); D = np.zeros((26, H, W), np.float32); I = np.zeros((26, H, W), np.int16)
    for i, d in enumerate(DIRS): x, t = prof(Q, regard(d), CENTRE, DEMI, W, H, True, "g" + e); D[i] = x; I[i] = np.where(t >= 0, N[np.maximum(t, 0)], -1)
    np.save(os.path.join(GARDE, e + "_d.npy"), D); np.save(os.path.join(GARDE, e + "_n.npy"), I); open(os.path.join(GARDE, e + ".txt"), "w", encoding="utf-8").write(sources() + "\n" + "\n".join("%s %s" % x for x in L)); print("vues", e, "%.0f s, %d triangles visibles" % (time.time() - t0, len(P)))


def charge(e):
    t = open(os.path.join(GARDE, e + ".txt"), encoding="utf-8").read().split("\n"); return np.load(os.path.join(GARDE, e + "_d.npy"), mmap_mode="r"), np.load(os.path.join(GARDE, e + "_n.npy"), mmap_mode="r"), [tuple(x.split(" ", 1)) for x in t[1:]], t[0] == sources()


# ---------------------------------------------------------------- mesures
def nuage(D):
    """Cases de 1 pouce a 2 cases au plus d'un point de peau vu : un point de volume qui y tombe est a moins de 10 cm de la peau, sans calcul exact."""
    o = np.array([-270, -70, -420]); n = np.array([540, 190, 460]); O = np.zeros(n, bool)
    for i, d in enumerate(DIRS): da = np.asarray(D[i], float); A = np.isfinite(da); k = np.floor(points(np.where(A, da, 0), regard(d))[A] - o).astype(int); k = k[((k >= 0) & (k < n)).all(1)]; O[k[:, 0], k[:, 1], k[:, 2]] = True
    for a in range(3):
        U = O.copy()
        for q in (1, 2): U |= np.roll(O, q, a) | np.roll(O, -q, a)
        O = U
    return O, o, n


def peau(e, dessine=False):
    D, I, L, frais = charge(e); O, o0, n0 = nuage(D); hasard = np.random.default_rng(0); (P, N, L2), (K, M, LK) = dessin.assemble(MOD(e), ETATS[e]); assert len(L) == len(L2), "vues a refaire"; pas = 2 * DEMI / H; print("== etat", e, "" if frais else "(ATTENTION : modeles changes depuis les vues)"); S1, S2, trous, murs = [], [], [], {}; hors = {}
    ecart = lambda A, B, da, dv: np.abs(np.where(A & B, np.where(A, da, 0) - np.where(B, dv, 0), 1e9))
    for i, d in enumerate(DIRS):
        v = regard(d); da = np.asarray(D[i], float); na = np.asarray(I[i]); dv, tv = prof(K.reshape(-1, 9), v, CENTRE, DEMI, W, H, True, "p" + e); A, B = np.isfinite(da), np.isfinite(dv); PA, PV = points(np.where(A, da, 0), v), points(np.where(B, dv, 0), v)
        # 1. peau -> volume
        f = A & (ecart(A, B, da, dv) > 1.5); f2 = np.zeros_like(f); f2[::2, ::2] = f[::2, ::2]; X = np.zeros_like(da); r = proche(PA[f2], K); Y = np.zeros_like(da); Y[f2] = r; Y[1::2, ::2] = Y[::2, ::2]; Y[:, 1::2] = Y[:, ::2]; loin = Y > 10 / CM
        s = np.zeros_like(f); s[::6, ::6] = A[::6, ::6]; S1.append(proche(PA[s], K)); dia, c = disque(loin, pas); trous.append((dia, i, PA[c].round(0) if dia else None, L[na[c]] if dia and na[c] >= 0 else None))
        for q in np.unique(na[f2 & (Y > 10 / CM)]): z = (na == q) & f2 & (Y > 10 / CM); h = hors.setdefault(L[q], [0, 0, 0.]); h[0] = max(h[0], int(z.sum()) * 4 * pas * pas); h[2] = max(h[2], float(Y[z].max())); h[1] = max(h[1], disque(np.repeat(np.repeat(z[::2, ::2], 2, 0), 2, 1), pas)[0]) if z.sum() > 20 else h[1]
        # 2. volume -> peau
        g = B & (ecart(A, B, da, dv) > 1.5); g2 = np.zeros_like(g); g2[::3, ::3] = g[::3, ::3]; k = np.floor(PV[g2] - o0).astype(int).clip(0, n0 - 1); w = np.argwhere(g2); w = w[~O[k[:, 0], k[:, 1], k[:, 2]]]; r = proche(PV[w[:, 0], w[:, 1]], P, 12.); Z = np.zeros_like(da); Z[w[:, 0], w[:, 1]] = r; k = np.argwhere(B); k = k[hasard.choice(len(k), 180)]; S2.append(PV[k[:, 0], k[:, 1]])
        for q in np.unique(M[tv[g2 & (Z > 10 / CM)]]) if (g2 & (Z > 10 / CM)).any() else ():
            z = g2 & (Z > 10 / CM) & (M[np.maximum(tv, 0)] == q); z15 = z & (Z > 15 / CM); m = murs.setdefault(LK[q][1], [0., 0., 0., None]); m[0] = max(m[0], float(Z[z].max())); m[1] = max(m[1], z.sum() * 9 * pas * pas); m[2] = max(m[2], z15.sum() * 9 * pas * pas)
            if Z[z].max() >= m[0]: m[3] = PV[z][Z[z].argmax()].round(0)
    a, b = np.concatenate(S1) * CM, proche(np.concatenate(S2), P, 12.) * CM; q = lambda x: " ".join("%s %.1f" % (n, np.percentile(x, k)) for n, k in (("mediane", 50), ("90 %", 90), ("95 %", 95), ("99 %", 99)))
    print("  peau visible -> volume, cm : %s ; part a 10 cm ou moins : %.2f %% (%d points, plafond 30)" % (q(a), 100 * (a <= 10).mean(), len(a))); print("  volume visible -> peau, cm : %s ; part a 10 cm ou moins : %.2f %%, a 15 cm ou moins : %.2f %% (%d points)" % (q(b), 100 * (b <= 10).mean(), 100 * (b <= 15).mean(), len(b)))
    t = sorted(trous, key=lambda x: -x[0]); print("  plus grand disque de peau sans volume a moins de 10 cm : %.0f cm" % (t[0][0] * CM), [(round(x[0] * CM), DIRS[x[1]].round(1).tolist(), None if x[2] is None else x[2].tolist(), x[3]) for x in t[:3]])
    print("  pieces visibles a plus de 10 cm d'un volume (surface vue maxi cm2, disque cm, ecart maxi cm) :")
    for k, h in sorted(hors.items(), key=lambda x: -x[1][1])[:22]: print("     %-22s %-28s %7.0f %5.0f %5.0f" % (k[0][7:], k[1], h[0] * CM ** 2, h[1] * CM, h[2] * CM))
    print("  volumes a plus de 10 cm de toute piece visible (ecart maxi cm, surface > 10 cm, surface > 15 cm en cm2, lieu) :")
    for k, m in sorted(murs.items(), key=lambda x: -x[1][2]): print("     %-32s %5.0f %7.0f %7.0f" % (k, m[0] * CM, m[1] * CM ** 2, m[2] * CM ** 2), None if m[3] is None else m[3].tolist())
    return dict(a=a, b=b)


# ---------------------------------------------------------------- zones a cliquer
def serre(T, v, centre, demi):
    """Triangles dont la projection touche la fenetre carree de demi-cote demi (pouces)."""
    d, h = (np.asarray(x, float) for x in v); d = d / np.linalg.norm(d); r = np.cross(d, h); r /= np.linalg.norm(r); u = np.cross(r, d); q = T - np.asarray(centre); a, b = q @ r, q @ u; m = demi * 1.02
    return np.flatnonzero((a.min(1) < m) & (a.max(1) > -m) & (b.min(1) < m) & (b.max(1) > -m))


def az_el(az, el): a, e = np.radians([az, el]); return np.array([np.cos(e) * np.cos(a), np.sin(e), np.cos(e) * np.sin(a)])


F, C, GP, MO = "TBM960_FUSELAGE", "TBM960_CAPOT", "TBM960_GROUPE_PARC", "TBM960_MOTEUR"
OF, OC = dessin.OUVERT[F], dessin.OUVERT[C]
CIBLES = [("portes fermees", {}, [(F, "PORTE_CABINE_MESH"), (F, "PORTE_PILOTE_MESH"), (F, "PORTE_SOUTE_MESH"), (F, "ISSUE_MESH"), (F, "GPU_TRAPPE_MESH"), (F, "KARMAN_PORTE_OXY_MESH"), (C, "PORTE_G_MESH"), (C, "PORTE_D_MESH"), (GP, "PORTE_MESH"), (GP, "CABLE_RANGE_MESH"), (GP, "PUPITRE_MARCHE_LENTILLE"), (GP, "BOUTON_ARRET_MESH"), (GP, "ARRET_URGENCE_MESH")]),
          ("portes ouvertes", {F: G(OF, dict(TRAPPE_GPU=2., TRAPPE_OXYGENE=2.)), C: OC, GP: dict(GPU_APPROCHE=6, GPU_PORTE=3.33)}, [(F, "PORTE_CABINE_MESH"), (F, "ESCALIER_MESH"), (F, "PORTE_PILOTE_MESH"), (F, "PORTE_SOUTE_MESH"), (F, "ISSUE_MESH"), (F, "GPU_TRAPPE_MESH"), (F, "PRISE_DE_PARC_MESH"), (F, "KARMAN_PORTE_OXY_MESH"), (C, "PORTE_G_MESH"), (C, "PORTE_D_MESH"), (MO, "BOUCHON_HUILE_MESH"), (GP, "PORTE_MESH"), (GP, "SELECTEUR_MESH"), (GP, "SECTIONNEUR_MESH"), (GP, "CABLE_RANGE_MESH")]),
          ("cable sorti", {F: dict(TRAPPE_GPU=2.), GP: dict(GPU_APPROCHE=6, GPU_CABLE=3.33)}, [(GP, "FICHE_MESH")])]


def clics(seul=None):
    """Part des pixels de chaque piece a cliquer qu'un volume couvre (volume devant elle de plus de 0,05 pouce), sur 36 directions : 12 azimuts, 3 hauteurs (0, 25 et 50 degres). Obstacles a 2 m au plus de la piece, comme pour un personnage debout devant elle."""
    print("== zones a cliquer : pixels vus, part couverte par un volume, pire direction"); S = {}
    for titre, pose, cibles in CIBLES:
        if seul and seul in [x[0] for x in CIBLES] and seul != titre: continue
        t = {k: G(dessin.FERME.get(k, {}), v) for k, v in {**dessin.FERME, **pose}.items()}; mods = dessin.AVION + (GP,); garde = dessin.CACHES
        if titre == "cable sorti": dessin.CACHES = tuple(x for x in garde if x not in ("FICHE", "CABLE_FIXE", "GPU_CABLE", "CHAINE_CABLE"))
        (P, N, L), (K, M, LK) = dessin.assemble(mods, t); dessin.CACHES = garde
        for mo, n in cibles:
            if seul and seul != titre and seul not in n: continue
            k = [i for i, x in enumerate(L) if x == (mo, n)]
            if not k: print("   %-18s %-16s %-26s absent" % (titre, mo[7:], n)); continue
            c = np.isin(N, k); q = P[c].reshape(-1, 3); lo, hi = q.min(0), q.max(0); ce, de = (lo + hi) / 2, np.linalg.norm(hi - lo) / 2 * 1.03; pr = lambda T: np.flatnonzero(((T.min(1) < hi + 79) & (T.max(1) > lo - 79)).all(1)); s1, w1 = pr(P), pr(K); P1, K1, c1, M1 = P[s1], K[w1], c[s1], M[w1]; vus = couv = 0; pire = (0., None); par = {}
            for az in range(0, 360, 30):
                for el in (0, 25, 50):
                    d = az_el(az, el); v = regard(d); s = serre(P1, v, ce, de); w = serre(K1, v, ce, de); D, T = prof(P1[s].reshape(-1, 9), v, ce, de, 160, 160, True, "c"); m = (T >= 0) & c1[s[np.maximum(T, 0)]]; nb = int(m.sum())
                    if nb < 15: continue
                    vus += nb
                    if not len(w): continue
                    E, U = prof(K1[w].reshape(-1, 9), v, ce, de, 160, 160, True, "c"); h = m & (E < D - .05); x = int(h.sum()); couv += x
                    if x: 
                        for z in np.unique(M1[w[U[h]]]): par[LK[z][1]] = par.get(LK[z][1], 0) + int((M1[w[U[h]]] == z).sum())
                    if x / nb > pire[0]: pire = (x / nb, (az, el))
            S[titre, n] = couv / max(vus, 1); print("   %-16s %-12s %-24s %8d pixels, %5.1f %% couverts ; pire %3.0f %% %s %s" % (titre, mo[7:], n, vus, 100 * couv / max(vus, 1), 100 * pire[0], pire[1] or "", dict(sorted(par.items(), key=lambda x: -x[1])[:2]) if par else ""), flush=True)
    return S


def oeil(P, e, vers, ouv=35., n=360):
    """Image en perspective : oeil e, visee vers, demi-ouverture ouv en degres. Rend (distance en pouces le long de la visee, triangle)."""
    e, vers = np.asarray(e, float), np.asarray(vers, float); d = vers - e; d /= np.linalg.norm(d); r = np.cross(d, [0., 1, 0]); r /= np.linalg.norm(r); g = np.tan(np.radians(ouv)); Q = ((P.reshape(-1, 3) - e) * .0254 @ np.stack([r, np.cross(r, d), -d]).T).reshape(-1, 9).astype(np.float32); f = os.path.join(TRAV, "y_%d" % os.getpid())
    with open(f + ".tri", "wb") as s: s.write(np.int32(len(Q)).tobytes()); s.write(Q.tobytes())
    np.ones(len(Q), np.uint8).tofile(f + ".drap"); open(f + ".cam", "wb").write(np.int32(1).tobytes() + np.float32([[0, 0, 0, 0, 0, -1, 1, 0, 0, g]]).tobytes())
    p = subprocess.run([RAY, "image", f + ".tri", f + ".drap", f + ".im", f + ".cam", "%dx%d" % (n, n), "4", "0"], capture_output=True, text=True, encoding="cp850"); assert p.returncode == 0, p.stderr
    X = np.fromfile(f + ".im", np.float32).reshape(n, n, 4)
    for q in (".tri", ".drap", ".cam", ".im"): os.remove(f + q)
    return X[..., 3] / .0254, X[..., 0].astype(int)


TO = {"PORTE_CABINE": 6.67, "PORTE_PILOTE": 5.33, "PORTE_COFFRE": 3.33, "ISSUE_SECOURS": 4.}; debout = lambda x, a: (x, -54.0 + (a + 46.3) * (-.005345) + 65, a)          # oeil a 1,65 m du sol
YEUX = [("fermees, dedans", {}, "PORTE_PILOTE_MESH", [(9.5, 22, -141), (-9.5, 22, -141), (0, 20, -165)]), ("fermees, dedans", {}, "PORTE_CABINE_MESH", [(0, 18, -200), (-12, 18, -222), (10, 12, -190)]), ("fermees, dedans", {}, "ISSUE_MESH", [(0, 18, -182), (11, 15, -190), (10, 18, -165)]),
        ("ouvertes, dedans", TO, "PORTE_PILOTE_MESH", [(9.5, 22, -141), (-9.5, 22, -141)]), ("ouvertes, dedans", TO, "PORTE_CABINE_MESH", [(0, 18, -205), (-12, 18, -222), (10, 12, -190)]), ("ouvertes, dehors", TO, "PORTE_PILOTE_MESH", [debout(75, -150), debout(60, -170), debout(80, -95)]),
        ("ouvertes, dehors", TO, "PORTE_CABINE_MESH", [debout(85, -215), debout(65, -245), debout(70, -190)]), ("ouvertes, dehors", TO, "ESCALIER_MESH", [debout(85, -215), debout(65, -245), debout(70, -190)]), ("ouvertes, dehors", TO, "PORTE_SOUTE_MESH", [debout(70, -85), debout(55, -60), debout(45, -85)]), ("ouvertes, dehors", TO, "ISSUE_MESH", [(-70, 30, -180)])]


def yeux():
    print("== portes vues d'un oeil reel : part des pixels de la porte cachee par un volume"); garde = {}
    for titre, pose, piece, L0 in YEUX:
        k = titre[:4]; garde[k] = garde.get(k) or dessin.assemble((F,), {F: pose}); (P, N, L), (K, M, LK) = garde[k]; ici = np.isin(N, [i for i, x in enumerate(L) if x[1] == piece]); q = P[ici].reshape(-1, 3); ce = (q.min(0) + q.max(0)) / 2; de = np.linalg.norm(q - ce, axis=1).max(); R = []
        for e in L0:
            ouv = min(60, np.degrees(np.arctan(de / np.linalg.norm(ce - np.array(e)))) + 3); D, U = oeil(P, e, ce, ouv); E, X = oeil(K, e, ce, ouv); m = (U >= 0) & ici[np.maximum(U, 0)]; h = m & (X >= 0) & (E < D - .05); par = {LK[z][1][11:]: round(100 * float((M[X[h]] == z).sum() / m.sum()), 1) for z in (np.unique(M[X[h]]) if h.any() else ())}
            R.append("oeil (%d, %d, %d) %4.1f %% de %d px %s" % (*e, 100 * h.sum() / max(m.sum(), 1), m.sum(), dict(sorted(par.items(), key=lambda x: -x[1])[:2])))
        print("   %-17s %-18s %s" % (titre, piece, " | ".join(R)), flush=True)


# ---------------------------------------------------------------- passages
def passages(dessine=True):
    """Encadrements ouverts, vus de cote : la ou l'oeil entre, le volume doit laisser entrer. Puis hauteur des marches, vue de dessus."""
    (P, N, L), (K, M, LK) = dessin.assemble(dessin.AVION, dessin.OUVERT); print("== passages (tout ouvert)"); S = {}
    for nom, s, ce, de, seuil in (("porte cabine", 1, (0, 10, -218), 34, 12), ("porte pilote", 1, (0, 9, -129.5), 28, 14), ("soute avant", 1, (0, -3, -83.5), 18, 10), ("issue de secours", -1, (0, 19, -182.5), 22, 10)):
        v = regard(np.array([s, 0., 0.])); n = 700; D, T = prof(P.reshape(-1, 9), v, ce, de, n, n, True, "q"); E, U = prof(K.reshape(-1, 9), v, ce, de, n, n, True, "q"); x = lambda Z: np.where(np.isfinite(Z), s * points(np.where(np.isfinite(Z), Z, 0), v, ce, de)[..., 0], -1e9)
        A, B = x(D) < seuil, x(E) < seuil; pas = 2 * de / n; bloque = A & ~B; trou = B & ~A; mesure = lambda m: (max(m.sum(1)) * pas * CM, max(m.sum(0)) * pas * CM, m.sum() * (pas * CM) ** 2 / 1e4, disque(m, pas)[0] * CM)
        # bande de volume qui depasse dans l'ouverture : largeur maxi (disque)
        print("   %-17s ouverture vue : %3.0f x %3.0f cm, %.2f m2, disque %3.0f cm ; ouverture des volumes : %3.0f x %3.0f cm, %.2f m2, disque %3.0f cm ; bord bouche : %.1f %% de l'ouverture, epaisseur %.1f cm ; bord sans volume : epaisseur %.1f cm" % (nom, *mesure(A), *mesure(B), 100 * bloque.sum() / max(1, A.sum()), disque(bloque, pas)[0] * CM, disque(trou, pas)[0] * CM))
        for q in np.unique(M[U[bloque & (U >= 0)]]) if bloque.any() else (): print("        bouche par", LK[q][1], int((M[U[bloque & (U >= 0)]] == q).sum()), "pixels")
        S[nom] = mesure(B)
    v = regard(np.array([0., 1., 0.])); T3 = P; # marches : on retire la porte haute, au-dessus de y 20
    b, w = P[P[..., 1].max(1) < 20], K[K[..., 1].max(1) < 20]; ce, de = (34, -20, -209), 20; n = 500; D, T = prof(b.reshape(-1, 9), v, ce, de, n, n, True, "q"); E, U = prof(w.reshape(-1, 9), v, ce, de, n, n, True, "q"); Y, Z = (points(np.where(np.isfinite(q), q, 0), v, ce, de) for q in (D, E))
    k = np.isfinite(D) & np.isfinite(E); 
    for x0, x1, t in ((19, 26, "seuil et marche haute"), (28, 35, "marche du milieu"), (36, 44.5, "marche basse")):
        z = k & (Y[..., 0] > x0) & (Y[..., 0] < x1) & (Y[..., 2] > -215) & (Y[..., 2] < -204); e = (Z[..., 1] - Y[..., 1])[z] * CM; print("   %-22s hauteur vue %.1f po ; volume moins piece, cm : mediane %.1f, de %.1f a %.1f" % (t, np.median(Y[..., 1][z]), np.median(e), np.percentile(e, 2), np.percentile(e, 98)))
    return S


if __name__ == "__main__":
    t0 = time.time()
    if sys.argv[1] == "vues":
        for e in sys.argv[2:]: garde_vues(e)
    elif sys.argv[1] == "peau":
        for e in sys.argv[2:]: peau(e)
    elif sys.argv[1] == "clics": clics(*sys.argv[2:3])
    elif sys.argv[1] == "yeux": yeux()
    elif sys.argv[1] == "passages": passages()
    print("%.0f s" % (time.time() - t0))
