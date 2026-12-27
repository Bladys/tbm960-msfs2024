# -*- coding: utf-8 -*-
"""Coffre avant du TBM 960 : porte (tole, joint, doublure, loquets, serrure, compas a gaz), cadre, compartiment et ce qui y est range ; prise de parc et sa trappe (sur le capot) ; panneau du filtre a carburant.
Formes relevees sur F-HAHF et N330KT (fermes), sur N960 des videos LVYd et LVY1 (ouvert) ; la porte et le cadre se deduisent tous de F.contour("soute") : e = ecart au contour (positif vers l'exterieur), d = hauteur sur la peau (negatif dans l'avion).
Cotes partagees avec les mouvements : mouv_fus_coffre.py (K)."""
import math
import numpy as np
import geo as G
import formes as B
import fonte as C_
import tolerie as T
import surface_fuselage as S
import cotes_fuselage as F
import mouv_fus_coffre as K
import trous_fus_coffre as TC
from geo import Piece, somme, revolution, extrusion, boite, cercle, tra, tige, tube, objet
from formes import repere, rect, adouci, rentre, bloc, balaye, coude, souple, cable, enveloppe

PI = math.pi; KS, CS = K.KS, K.CS; PO, FU = "PORTE_SOUTE", "FUSELAGE"; DECORS, FEUX = [], []


# ================================================================== outils
def echantillon(C, angle=10.0, lmax=2.0, impose=()):
    """contour ferme allege : un point tous les lmax pouces ou tous les angle degres de virage ; impose : [(u, avant)] points exiges sur le bord avant ou arriere, a la valeur u."""
    D = T.serre(C, .2, .2); d = np.roll(D, -1, 0) - D; t = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); L = [0]; a = l = 0.0; fixe = set(); m = D[:, 1].mean()
    for u, av in impose:
        k = np.nonzero((D[:, 1] > m) == av)[0]; i = int(k[np.argmin(np.abs(D[k, 0] - u))]); j = (i + 1) % len(D); D[i] = [u, np.interp(u, *zip(*sorted([(D[i, 0], D[i, 1]), (D[j, 0], D[j, 1])])))] if abs(D[j, 0] - D[i, 0]) > 1e-6 else D[i]; fixe.add(i)
    for i in range(1, len(D)):
        a += abs(t[i] - t[i - 1]); l += float(np.linalg.norm(D[i] - D[i - 1]))
        if i in fixe or a >= math.radians(angle) or l >= lmax:
            if i not in fixe and any(0 < (f - i) <= 2 for f in fixe): continue
            L.append(i); a = l = 0.0
    return D[L]


def _faces(L, H, k, m, n, fins, ote, F_, U, M):
    for i in range(n):
        j = (i + 1) % k; b = math.floor(L[i] / 90.0) * 500.0
        for q in range(m):
            if (i, q) in ote: continue
            r = (q + 1) % m; F_.append((i * m + q, j * m + q, j * m + r, i * m + r)); U.append([(b + L[i], H[i, q]), (b + L[i + 1], H[j, q]), (b + L[i + 1], H[j, q + 1]), (b + L[i], H[i, q + 1])]); M.append(fins if isinstance(fins, str) else fins[q])


def anneau(P, fins, ferme=True, trous=()):
    """solide a section variable : P (k, m, 3) = k sections fermees de m points ; fins : une finition, ou une par cote de la section ; ferme : la derniere section rejoint la premiere.
    trous : (i0, i1, a, b) perce entre les sections i0 et i1 le cote a (face) et le cote b (dos), et borde le trou."""
    P = np.asarray(P, float); k, m = P.shape[:2]; n = k if ferme else k - 1; Q = np.concatenate([P, P[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=2).mean(1))]; R = np.concatenate([P, P[:, :1]], 1)
    H = np.c_[np.zeros(k), np.cumsum(np.linalg.norm(np.diff(R, axis=1), axis=2), axis=1)]; F_, U, M = [], [], []; ote = {(i % k, q) for i0, i1, a, b in trous for i in range(i0, i1) for q in (a, b)}; _faces(L, H, k, m, n, fins, ote, F_, U, M); f0 = fins if isinstance(fins, str) else fins[0]; id_ = lambda i, q: (i % k) * m + q % m
    for i0, i1, a, b in trous:
        fa = fins if isinstance(fins, str) else fins[a]; e = float(np.linalg.norm(P[i0 % k, a] - P[i0 % k, (b + 1) % m])); z = 700.0 + 3 * i0
        for i in range(i0, i1):
            l = float(np.linalg.norm(P[(i + 1) % k, a] - P[i % k, a]))
            for q0, q1 in ((a, b + 1), (b, a + 1)): F_.append((id_(i, q0), id_(i + 1, q0), id_(i + 1, q1), id_(i, q1))); U.append([(z, 0), (z + l, 0), (z + l, e), (z, e)]); M.append(fa)
            z += l
        for i in (i0, i1): F_.append((id_(i, a), id_(i, b + 1), id_(i, b), id_(i, a + 1))); U.append([(z + 1, 0), (z + 1, e), (z + 1.3, e), (z + 1.3, 0)]); M.append(fa)
    if not ferme:
        for i, s in ((0, 1), (k - 1, -1)): F_.append(tuple(i * m + q for q in range(m))[::s]); c = P[i].mean(0); x = B.norme(P[i, 1] - P[i, 0]); w = np.cross(P[i, m // 2] - P[i, 0], x); y = B.norme(np.cross(x, w)) if np.linalg.norm(w) > 1e-9 else np.array([0, 1.0, 0]); U.append([(900 + 20 * (s + 1) + float((p - c) @ x), float((p - c) @ y)) for p in P[i]][::s]); M.append(f0)
    return Piece().ajoute(P.reshape(-1, 3), F_, U, M)


def nappe(A, N, fin, dos=None, chant=None, trous=()):
    """plaque fermee entre deux grilles de points (n, m, 3) : A la face, N le dos."""
    A, N = np.asarray(A, float), np.asarray(N, float); n, m = A.shape[:2]; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=2).mean(1))]; v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=1), axis=2).mean(0))]; F_, U, M = [], [], []; o = n * m; dos = dos or fin; chant = chant or fin; ote = {(i, j) for i0, i1, j0, j1 in trous for i in range(i0, i1) for j in range(j0, j1)}
    for i in range(n - 1):
        for j in range(m - 1):
            if (i, j) in ote: continue
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; F_.append(tuple(a * m + b for a, b in q)); U.append([(u[a], v[b]) for a, b in q]); M.append(fin); F_.append(tuple(o + a * m + b for a, b in q[::-1])); U.append([(-u[a] - 300, v[b]) for a, b in q[::-1]]); M.append(dos)
    def bord(L, z):
        l = 0.0
        for (a, b), (c, d) in zip(L, L[1:]): e = float(np.linalg.norm(A[a, b] - A[c, d])); h = float(np.linalg.norm(A[a, b] - N[a, b])); F_.append((a * m + b, o + a * m + b, o + c * m + d, c * m + d)); U.append([(z + l, 0), (z + l, h), (z + l + e, h), (z + l + e, 0)]); M.append(chant); l += e
    bord([(0, j) for j in range(m)] + [(i, m - 1) for i in range(1, n)] + [(n - 1, j) for j in range(m - 2, -1, -1)] + [(i, 0) for i in range(n - 2, -1, -1)], 600.0)
    for t, (i0, i1, j0, j1) in enumerate(trous): bord(([(i0, j) for j in range(j0, j1 + 1)] + [(i, j1) for i in range(i0 + 1, i1 + 1)] + [(i1, j) for j in range(j1 - 1, j0 - 1, -1)] + [(i, j0) for i in range(i1 - 1, i0 - 1, -1)])[::-1], 800.0 + 40 * t)
    return Piece().ajoute(np.concatenate([A.reshape(-1, 3), N.reshape(-1, 3)]), F_, U, M)


def pied(Q):
    """pied de la perpendiculaire abaissee de Q (dans H) sur la peau : (u, a) et profondeur d."""
    Q = np.asarray(Q, float); P = KS.de_points([Q])[0]
    for _ in range(6): X = KS.point([P, P + [.02, 0], P + [0, .02]]); J = np.stack([(X[1] - X[0]) / .02, (X[2] - X[0]) / .02], 1); P = P + np.linalg.lstsq(J, Q - X[0], rcond=None)[0]
    return P, float((Q - KS.point([P])[0]) @ KS.normale([P])[0])


def couronne(ext, inter, z0, z1, fin):
    """cadre plat entre deux contours de meme nombre de points, epais de z0 a z1."""
    E, I = np.asarray(ext, float), np.asarray(inter, float); n = len(E); z = lambda C, h: np.c_[C, np.full(n, h)]; return anneau(np.stack([z(E, z0), z(E, z1), z(I, z1), z(I, z0)], 1), fin)


def ecrou_(plat, h, fin="visserie", rondelle=True, bout=.0):
    """ecrou ou tete de vis six pans, ferme, sur sa rondelle ; bout : depassement du goujon."""
    e = .04 if rondelle else 0.0; p = B.propre(G.six_pans(plat, h, 0, fin, z0=e)) + (tige(-.01, e + .001, plat * .72, 14, fin, .012) if rondelle else Piece()); return p + (tige(e + h - .02, e + h + bout, plat * .28, 10, fin, .02) if bout else Piece())


def entre(a, b, t): return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * t
def d_(p, nom, os_, libelle, ref, eclate=(0, 0, 0), **k): return dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=eclate, **{"atlas": "D", **k})


# ================================================================== 1. cadre d'ouverture (fixe)
_q = [math.radians(a) for a in (18, 36, 54, 72, 90)]
COTE_E = [.85, .04, .032, -.012, -.03] + [-.03 - .485 * math.sin(a) for a in _q] + [-.515, -.515, -.515, -.50, -.445, -.445, -.445, -.36, -.10, .85]
COTE_D = [-.062, -.062, -.115, -.115, -.085] + [-.085 - .555 * (1 - math.cos(a)) for a in _q] + [-.71, -.93, -.97, -1.0, -1.0, -.93, -.71, -.42, -.19, -.122]
HAUT_E = [.85, .04, .032, -.012, -.03] + [-.03 - .485 * math.sin(a) for a in _q] + [-.525, -.62, -.83, -1.05, -.985, -.765, -.55, -.40, -.10, .85]
HAUT_D = [-.112, -.112, -.130, -.130, -.105] + [-.105 - .535 * (1 - math.cos(a)) for a in _q] + [-.80, -1.25, -1.90, -2.50, -2.52, -1.93, -1.27, -.50, -.215, -.172]
PENES = [(K.R_AV, True), (K.R_AR, False)]; H_GACHE = .24                                      # demi-hauteur des trous de gache dans le cadre et dans le caisson de la porte


def u_de(R): return float(KS.de_points([R[:3, 3]])[0, 0])
def sections(C, W, E, D, carte=KS): return carte.point((C[:, None] + E[..., None] * W[:, None]).reshape(-1, 2), D.ravel()).reshape(len(C), E.shape[1], 3)


def contour_gaches(angle, lmax): return echantillon(CS, angle, lmax, [(u_de(R) + s * H_GACHE, av) for R, av in PENES for s in (-1, 1)])


def rangs_gaches(C):
    """intervalles de sections (i0, i1) qui correspondent aux trous de gache."""
    L = []
    for R, av in PENES:
        m = (C[:, 1] > C[:, 1].mean()) == av; k = [int(np.nonzero(m)[0][np.argmin(np.abs(C[m, 0] - (u_de(R) + s * H_GACHE)))]) for s in (-1, 1)]; i0, i1 = min(k), max(k); L.append((i0, i1))
    return L


def facteur_haut(W): x = np.clip((np.degrees(np.arcsin(np.clip(W[:, 0], -1, 1))) - 6) / 76, 0, 1); return x * x * (3 - 2 * x)


def point_haut(a, e, d):
    """points au-dessus de l'ouverture : a = abscisse le long du bord haut, (e, d) ecart au contour et hauteur sur la peau."""
    C = T.serre(CS, .3, .3); W = T._dehors(C, True); m = W[:, 0] > .9; C, W = C[m], W[m]; o = np.argsort(C[:, 1]); a, e, d = np.broadcast_arrays(np.asarray(a, float), np.asarray(e, float), np.asarray(d, float)); u = np.interp(a.ravel(), C[o, 1], C[o, 0]); w = np.stack([np.interp(a.ravel(), C[o, 1], W[o, i]) for i in (0, 1)], 1); return KS.point(np.stack([u, a.ravel()], 1) + e.ravel()[:, None] * w, d.ravel())


def cadre():
    L = []; C = contour_gaches(7.6, 2.2); W = T._dehors(C, True); s = facteur_haut(W)[:, None]; E = entre([COTE_E], [HAUT_E], s); D = entre([COTE_D], [HAUT_D], s); fins = ["joint_noir"] * 3 + ["cadre_porte_gris"] * 11 + ["primaire_vert"] * 6
    p = anneau(sections(C, W, E, D), fins, True, [(i0, i1, 10, 15) for i0, i1 in rangs_gaches(C)]); L.append(d_(p, "SOUTE_CADRE", FU, "Cadre d'ouverture du coffre : lèvre arrondie sur laquelle s'appuie le joint, bandeau haut, deux trous de gâche pour les pênes", "[M] [V] lèvre et bandeau ; [E] trous de gâche", (7, 0, 0)))
    # charniere a piano : neuf noeuds, dans l'encoche de la peau
    Q, X = TC.ligne(19, TC.F0 + .004, TC.F1 - .004); P = KS.point(Q + .211 * X, -.095); n = 9; p = Piece()
    for i in range(n):
        t0, t1 = i / n + .0022, (i + 1) / n - .0022; a, b = (np.array([np.interp(t, np.linspace(0, 1, len(P)), P[:, c]) for c in range(3)]) for t in (t0, t1)); l = float(np.linalg.norm(b - a)); p += revolution([(0, 0), (0, .108), (.018, .126), (l - .018, .126), (l, .108), (l, 0)], 14, "fuselage_ext").T(repere(a, b - a, (1, 0, 0)))
    p += balaye(P[[0, 5, 9, 13, 18]], .045, 8, "acier_nu"); L.append(d_(p, "SOUTE_CHARNIERE", FU, "Charnière à piano de la porte du coffre : neuf nœuds sur une broche, au ras de la peau", "[M] place et longueur ; [E] diamètre", (4, 3, 0)))
    # eclairage et poussoir
    a0, a1 = K.bord(6.2), K.bord(6.2, False); am = a0 + .47 * (a1 - a0); q = point_haut([am, am, am + .3], [-.80, -.90, -.80], [-1.82, -2.10, -1.82]); x, y = B.norme(q[2] - q[0]), q[1] - q[0]; n = B.norme(np.cross(x, y)); n = n if n[1] < 0 else -n; M = repere(entre(q[0], q[1], .12), n, x)
    L.append(d_(bloc(rect(3.72, .86, .40, pas=18), -.03, .07, .03, "plastique_blanc").T(M), "SOUTE_ECLAIRAGE_CORPS", FU, "Embase de l'éclairage du coffre, au bas du bandeau haut du cadre", "[M] LVYd", (6, -2, 0), densite=.8)); L.append(d_(bloc(rect(3.44, .62, .30, pas=18), .05, .13, .04, "eclairage").T(M), "SOUTE_ECLAIRAGE", FU, "Diffuseur de l'éclairage du coffre : s'allume quand la porte est ouverte", "[M] LVYd [O]", (6, -3, 0), atlas="L")); FEUX[:] = [dict(nom="FEU_SOUTE", genre="coffre", p=tuple(float(c) for c in (M @ [0, 0, .25, 1])[:3]), dir=tuple(float(c) for c in n), piece="SOUTE_ECLAIRAGE")]
    ap = a0 + .76 * (a1 - a0); q = point_haut([ap, ap, ap + .2], [-.30, -.36, -.30], [-.205, -.26, -.205]); x = B.norme(q[2] - q[0]); n = B.norme(np.cross(x, q[1] - q[0])); n = n if n[0] > 0 else -n; M = repere(q[0], n, x)
    p = revolution([(-.35, 0), (-.35, .13), (.0, .13), (.012, .155), (.022, .150), (.022, .105), (.010, .100), (.010, .085), (.026, .070), (.034, .040), (.036, 0)], 16, "plastique_noir", seuil=40); L.append(d_(p.T(M), "SOUTE_POUSSOIR", FU, "Contact de porte du coffre : la porte ouverte le relâche et allume l'éclairage", "[M] LVYd, LVY1 ; [E] rôle", (6, 1, 0), densite=1.2, niv=1)); return L


# ================================================================== 2. porte
E_CAISSON = -.80                                                                  # face laterale du caisson de porte
JOINT = [(-.09, -.046), (-.09, -.064), (-.20, -.100), (-.30, -.158), (-.40, -.262), (-.46, -.362), (-.545, -.46), (-.645, -.495), (-.745, -.455), (-.81, -.36), (-.81, -.046)]
CAISSON = [(-.80, -.045), (-.80, -.71), (-.80, -.93), (-.80, -1.0), (-.83, -1.035), (-.935, -1.035), (-.935, -.985), (-.85, -.985), (-.85, -.93), (-.85, -.71), (-.85, -.045)]


def fentes():
    """fentes de la doublure au droit des loquets : contours (u, a)."""
    return [T.direct(np.array([(u_de(R) + y, R[2, 3] + (1 if av else -1) * x) for x, y in rect(1.16, .33, .06, .50, 0, 45)])) for R, av in PENES]


def decoupe_loquet(j=.03):
    """contour du trou de la peau pour un loquet, dans son repere (x vers le bord de la porte)."""
    h, g = .225 + j, .30 + j; return [(-1.0 - j, -g + .12), (-.90, -g), (-.29 - j, -g), (-.29 - j, -h), (1.01 + j, -h), (1.01 + j, h), (-.29 - j, h), (-.29 - j, g), (-.90, g), (-1.0 - j, g - .12)]


def vers_peau(R, P):
    """contour du repere R (tangent a la peau) -> (u, a)."""
    P = np.asarray(P, float); return KS.de_points(np.c_[P, np.zeros(len(P)), np.ones(len(P))] @ R.T[:, :3])


def porte():
    L = []; T_cle = K.repere_porte(K.A_CLE, K.Y_CLE); trous = [vers_peau(R, decoupe_loquet()) for R, _ in PENES] + [vers_peau(T_cle, cercle(0, 0, .33, 20))]
    L.append(d_(T.tole("SOUTE_PORTE_PEAU", KS, F.panneau("soute")[1], trous, d0=-F.EP_PEAU, d1=0, maille=(1.4, 3.4), biseau=.012, fin="fuselage_ext", fin_dos="primaire_vert"), "SOUTE_PORTE_PEAU", PO, "Porte du coffre avant : tôle extérieure, découpée pour les deux loquets et la serrure", "[M] contour ; [R]", (14, 0, 0)))
    C = echantillon(CS, 11.0, 2.4); L.append(d_(T.moulure(KS, C, JOINT, "garniture_grise", bord=(9, 9)), "SOUTE_PORTE_JOINT", PO, "Joint boudin gris tout autour de la porte : il s'écrase sur la lèvre du cadre", "[V] LVYd ; [E] section", (11, 0, 0), densite=.7))
    C = contour_gaches(11.0, 2.4); W = T._dehors(C, True); E, D = (np.broadcast_to(np.array([q[i] for q in CAISSON]), (len(C), len(CAISSON))) for i in (0, 1)); L.append(d_(anneau(sections(C, W, E, D), "cadre_porte_gris", True, [(i0, i1, 1, 8) for i0, i1 in rangs_gaches(C)]), "SOUTE_PORTE_CAISSON", PO, "Flanc du caisson de la porte et son liseré clair, percé pour les deux pênes", "[V] LVYd liseré ; [E] profondeur", (9.5, 0, 0), densite=.7))
    L.append(d_(T.tole("SOUTE_PORTE_DOUBLURE", KS, T.decale(echantillon(CS, 11.0, 2.4), -.95), fentes(), d0=-1.045, d1=-.985, maille=(2.6, 3.6), biseau=.012, fin="primaire_vert", fin_dos="moquette", fin_chant="noir_mat", bord=(2.6, 3.6)), "SOUTE_PORTE_DOUBLURE", PO, "Doublure intérieure de la porte : plaque noire feutrée, fendue au droit des loquets", "[V] LVYd", (5, 0, 0), densite=.6))
    Q, X = TC.ligne(9, TC.F0 + .006, TC.F1 - .006); L.append(d_(lame(Q, X), "SOUTE_CHARNIERE_PORTE", PO, "Lame mobile de la charnière à piano, rivée sous la tôle de la porte", "[E] forme ; [M] place", (12, 2, 0), densite=.6))
    # serrure
    p = revolution([(-.62, 0), (-.62, .20), (-.40, .20), (-.40, .29), (.004, .29), (.004, .395), (.022, .408), (.050, .404), (.235, .335), (.262, .312), (.262, .240), (.238, .228)], 28, "nickel", seuil=30); f = cercle(0, 0, .228, 28); fente = [(-.135, -.022), (-.045, -.022), (-.030, -.055), (.030, -.055), (.045, -.022), (.135, -.022), (.135, .022), (.045, .022), (.030, .055), (-.030, .055), (-.045, .022), (-.135, .022)]
    p = lathe_ferme(p, f, fente); L.append(d_(p.T(T_cle @ G.rot("Z", 25)), "SOUTE_PORTE_SERRURE", PO, "Serrure à clé de la porte du coffre : barillet saillant en tronc de cône", "[M] place et diamètre ; [P] forme", (15.5, 0, 0), densite=1.3)); return L


def lame(Q, X):
    """lame de charniere : bande mince sous la tole, de la porte jusqu'a la broche."""
    r = lambda e, d: KS.point(Q + e * X, d); A = np.stack([r(e, d) for e, d in ((-.42, -.058), (.03, -.058), (.10, -.066))], 1); N = np.stack([r(e, d) for e, d in ((-.42, -.090), (.03, -.090), (.10, -.096))], 1); return nappe(A, N, "alu_brut")


def lathe_ferme(p, f, fente):
    """ajoute a une revolution ouverte sa face percee d'une fente de cle, en creux."""
    z = .238; e = extrusion(f, 0, 1, [fente], "inox"); n = len(f) + len(fente); k = [i for i, a in enumerate(e.f) if all(x < n for x in a)]; q = Piece(); q.v = e.v[:n].copy(); q.v[:, 2] = z; q.f = [e.f[i] for i in k]; q.uv = [e.uv[i] for i in k]; q.m = ["inox"] * len(k); m = len(fente); c = fente if G.aire(fente) < 0 else fente[::-1]
    h = Piece().ajoute([(x, y, z) for x, y in c] + [(x, y, z - .10) for x, y in c], [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [tuple(m + i for i in range(m))[::-1]], [[(3 + .04 * i, 0), (3.04 + .04 * i, 0), (3.04 + .04 * i, .1), (3 + .04 * i, .1)] for i in range(m)] + [[(5 + x, y) for x, y in c][::-1]], "fond_vis"); return p + q + h


# ================================================================== 3. loquets et penes
def loquets():
    L = []
    corps = couronne(rect(2.40, .86, .06, .02, 0, 31), rect(2.28, .74, .04, .02, 0, 31), -.62, -.064, "noir_satin") + couronne(rect(2.40, .86, .06, .02, 0, 31), rect(.84, .64, .03, .76, .05, 31), -.67, -.60, "noir_satin")
    L.append(d_(somme([corps.T(R) for R, _ in PENES]), "SOUTE_LOQUETS_BOITIERS", PO, "Boîtiers des deux loquets, noyés dans la porte", "[E] intérieur du loquet", (12.5, 0, 0), densite=.6))
    # levier : plaque epaisse, gros talon au pivot, cuvette ovale pour le doigt au revers, manivelle
    px, _, pz = K.PIVOT_LEVIER; w = math.radians(K.CALAGE); tx, tz = px + K.MANIVELLE * math.sin(w), pz - K.MANIVELLE * math.cos(w); I = np.eye(4); c = C_
    f = c.union(c.prisme(rect(1.285, .45, .05, .3675), I, -.155, 0, .022), c.pave(tra(.80, 0, -.15), .40, .40, .30, .05), c.cylindre((px, -.20, pz), (px, .20, pz), .125, .02), r=.045); f = c.moins(f, c.capsule((-.03, 0, -.262), (.40, 0, -.262), .185), r=.015); f = c.moins(f, c.pave(tra(.032, 0, .0), .022, .6, .022, .004))
    f = c.union(f, c.capsule((px, 0, pz), (tx, 0, tz), .075, .06), r=.03); f = c.union(f, c.cylindre((tx, -.06, tz), (tx, .335, tz), .042, .008))
    g = c.inter(c.prisme(adouci([(-.985, -.18), (-.87, -.30), (-.305, -.30), (-.305, .30), (-.87, .30), (-.985, .18)], .05, 30), I, -.10, .02, .02), c.boule((-.62, 0, -3.2), 3.2)); px2, _, pz2 = K.PIVOT_GACHETTE; g = c.union(g, c.cylindre((px2, -.27, pz2), (px2, .27, pz2), .062, .01), c.pave(tra(-.36, 0, -.19), .06, .26, .26, .02), r=.03)
    for (R, av), k, mot in zip(PENES, ("AV", "AR"), ("avant", "arrière")):
        L.append(d_(c.coule(f, (-.32, -.26, -.60), (1.06, .36, .04), "SOUTE_LOQUET_%s_LEVIER" % k, 1100, "nickel", R, .028, directions=[(0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)]), "SOUTE_LOQUET_%s_LEVIER" % k, "SOUTE_LOQUET_" + k, "Levier du loquet %s de la porte du coffre : relevé, il tire le pêne" % mot, "[M] place et longueur ; [P] forme ; [E] manivelle", (16, 0, 0), densite=1.3))
        L.append(d_(c.coule(g, (-1.02, -.33, -.36), (-.27, .33, .04), "SOUTE_LOQUET_%s_GACHETTE" % k, 520, "inox", R, .028, directions=[(0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)]), "SOUTE_LOQUET_%s_GACHETTE" % k, "SOUTE_GACHETTE_" + k, "Gâchette du loquet %s : on l'enfonce pour libérer le levier" % mot, "[M] place ; [P] forme", (17, 0, 0), densite=1.3))
        u = extrusion(rect(.24, .56, .03, tx, -.52), -.045, .045, [rect(.105, .30, .05, tx, tz + .02)], "acier_nu").T(tra(0, .28, 0) @ G.rot("X", 90)); b = bloc([(.72, -.19), (1.74, -.19), (1.87, -.13), (1.87, .13), (1.74, .19), (1.16, .19), (1.10, .335), (.82, .335), (.72, .22)], -.90, -.75, .025, "acier_nu", bas=.025)
        L.append(d_((u + b).T(R), "SOUTE_PENE_%s_BARRE" % k, "SOUTE_PENE_" + k, "Pêne %s de la porte du coffre : barrette d'acier qui passe derrière la lèvre du cadre" % mot, "[V] fentes ; [E] forme", (10, 0, 0)))
    return L


# ================================================================== 4. compas a gaz
def compas():
    L = []; P, Q = K.VERIN_PORTE, K.VERIN_CADRE; l = float(np.linalg.norm(Q - P)); M = repere(P, Q - P, (0, 0, 1)); zc = 7.75                       # z = 0 a la rotule de porte ; le corps finit en zc
    oeil = lambda fin: B.bloc(cercle(0, 0, .205, 20), -.17, .17, .03, fin, bas=.03, trous=[cercle(0, 0, .160, 16)]).T(G.rot("Y", 90))
    corps = oeil("plastique_noir") + revolution([(.165, 0), (.165, .10), (.24, .15), (.40, .20), (.52, .27), (.58, .315), (4.95, .315), (4.98, .338), (5.42, .338), (5.45, .315), (zc - .12, .315), (zc - .03, .285), (zc, .24), (zc, .135), (2.6, .135), (2.6, 0)], 24, "noir_satin", seuil=30)
    L.append(d_(corps.T(M), "SOUTE_COMPAS_CORPS", "SOUTE_VERIN_CORPS", "Corps du compas à gaz, côté porte : il tient la porte ouverte", "[V] LVYd, LVY1 ; [R]", (8, 0, 3)))
    M2 = repere(Q, P - Q, (0, 0, 1)); t = oeil("plastique_noir") + revolution([(.165, 0), (.165, .10), (.24, .16), (.42, .16), (.46, .118), (5.62, .118), (5.66, .09), (5.66, 0)], 16, "chrome", seuil=30, fins=["plastique_noir"] * 4 + ["chrome"] * 3); L.append(d_(t.T(M2), "SOUTE_COMPAS_TIGE", "SOUTE_VERIN_TIGE", "Tige du compas à gaz, articulée derrière la lèvre avant du cadre", "[V] LVY1", (6, 0, 3)))
    # ferrure de porte : equerre claire posee sur la doublure
    p0, d0 = pied(P); N = KS.normale([p0])[0]; X = KS.point([p0], -.96)[0]; R = repere(X, -N, (0, 0, 1)); h = -.96 - d0
    pl = bloc([(-.52, 0), (.52, 0), (.50, .30), (.20, h - .02), (.15, h + .09), (.07, h + .15), (-.07, h + .15), (-.15, h + .09), (-.20, h - .02), (-.50, .30)], -.03, .03, .012, "soute_blanc", bas=.012).T(tra(-.36, 0, 0) @ np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])).T(R) + ecrou_(.25, .10).T(repere(P + [0, 0, -.385], (0, 0, -1)))
    pl += rotule_male(P, (0, 0, -1), .30); L.append(d_(pl, "SOUTE_COMPAS_FERRURE_PORTE", PO, "Ferrure claire du compas sur la porte, à 80 mm du bord avant", "[V] LVYd ; [R] place", (7, 0, 2)))
    w = Q + [0, 0, F.A_PAREFEU - .22 - Q[2]]; f = bloc(rect(.80, 1.30, .18), 0, .09, .02, "alu_brut").T(repere(w, (0, 0, -1), (1, 0, 0))) + revolution([(0, 0), (0, .26), (.05, .26), (.10, .17), (float(w[2] - Q[2]) - .26, .15), (float(w[2] - Q[2]) - .24, .12), (float(w[2] - Q[2]) - .24, 0)], 16, "alu_brut").T(repere(w + [0, 0, -.07], (0, 0, -1))) + somme([ecrou_(.28, .11).T(repere(w + [0, s * .45, -.09], (0, 0, -1))) for s in (-1, 1)]) + rotule_male(Q, (0, 0, 1), .30); L.append(d_(f, "SOUTE_COMPAS_FERRURE_CADRE", FU, "Ferrure basse du compas, vissée sur la cloison avant du coffre", "[V] LVY1 place ; [E] forme", (3, 0, 0))); return L


def rotule_male(p, d, l):
    """bille de rotule sur sa tige : bille centree en p, tige vers d, longue de l."""
    return revolution([(l, 0), (l, .075), (.13, .075), (.10, .105), (.045, .138), (-.045, .138), (-.10, .105), (-.135, .05), (-.135, 0)], 14, "acier_nu", seuil=50).T(repere(p, d))


# ================================================================== 5. compartiment : parois, plancher, plafond
A_AV = F.A_PAREFEU - .20; Y_SOL, Y_BOSSE, X_DROITE, Y_PLAFOND = -13.30, -8.20, -20.0, 13.5                      # face feutree de la cloison avant ; plancher ; bosse au-dessus du caisson du train
BOSSE = [(9.75, Y_SOL), (9.28, Y_SOL + .10), (8.98, Y_SOL + .50), (8.42, -9.75), (8.20, -8.92), (7.80, -8.40), (7.10, Y_BOSSE)]
_yb = np.array([-9.0, 4.0]); _pa = np.polyfit(_yb, [K.bord(y, False) for y in _yb], 1)


def a_arriere(y): return np.polyval(_pa, y) + .145                                # paroi arriere feutree : un plan parallele au bord arriere de la porte


def x_peau(y, a, d):
    """abscisse x de la parallele a la peau (hauteur d) aux hauteurs y, a la station a."""
    P = S.point(np.radians(np.linspace(40, 122, 60)), np.full(60, float(a)), d); o = np.argsort(P[:, 1]); return np.interp(y, P[o, 1], P[o, 0])


def y_sol(x):
    """hauteur du plancher a l'abscisse x."""
    q = sorted(BOSSE); return np.interp(np.abs(x), [0] + [p[0] for p in q], [Y_BOSSE] + [p[1] for p in q])


def parois():
    L = []; g = lambda x: np.asarray(x, float)
    bas = [(x - .06 * (x > 7.2), y - .08) for x, y in BOSSE]; bas = bas + [(-x, y) for x, y in bas[::-1]]; yl = np.array([Y_SOL - .08, -10, -6, -2, 2, 5, 8.0]); xl = x_peau(yl, A_AV, -1.1)
    p = extrusion([(-20.08, 8.0), (-20.08, Y_SOL - .08)] + bas[::-1] + list(zip(xl, yl)), A_AV, F.A_PAREFEU - .11, fin="garniture_grise"); yl = np.array([7.95, 9, 10, 11, 12, 13, Y_PLAFOND + .05]); xl = x_peau(yl, A_AV, -1.1)
    p += extrusion([(-20.08, 13.55), (-20.08, 7.95)] + list(zip(xl, yl)), A_AV + .03, F.A_PAREFEU - .11, fin="interieur_noir"); L.append(d_(p, "SOUTE_PAROI_AVANT", FU, "Paroi avant du coffre, garnie de feutre gris, contre la cloison pare-feu", "[V] LVY1 garniture ; [O] place", (0, 0, 5), densite=.5))
    # paroi arriere : part du retour du cadre et s'evase jusqu'a son plan
    t = g([0, .07, .30, .55, .74, .86, 1]); col = [(-.97, .48), (-1.35, .37), (-2.0, .22), (-3.0, .145)]; xs = [9.75, 8.98, 8.20, 7.10, -7.10, -8.20, -8.98, -9.75, -20.08]; A = np.zeros((len(t), len(col) + len(xs), 3))
    for j, (d, e) in enumerate(col): y = Y_SOL - .08 + t * (Y_PLAFOND + .05 - Y_SOL + .08); x = np.concatenate([x_peau(y[k:k + 1], a_arriere(y[k]), d) for k in range(len(y))]); A[:, j] = np.stack([x, y, a_arriere(y) - .145 + e], 1)
    for j, x in enumerate(xs): b = float(y_sol(x)) - .08; y = b + t * (Y_PLAFOND + .05 - b); A[:, len(col) + j] = np.stack([np.full(len(t), x), y, a_arriere(y)], 1)
    L.append(d_(nappe(A, A - [0, 0, .09], "garniture_grise"), "SOUTE_PAROI_ARRIERE", FU, "Paroi arrière du coffre, garnie de feutre gris moucheté, évasée derrière la lèvre du cadre", "[V] LVYd, LVY1", (0, 0, -5), densite=.6))
    # plancher : bas de chaque cote, bosse carenee sur le caisson du train
    pr = [(float(x_peau(np.array([Y_SOL]), -84.0, -1.06)[0]), Y_SOL), (16.0, Y_SOL)] + BOSSE + [(0, Y_BOSSE)] + [(-x, y) for x, y in BOSSE[::-1]] + [(X_DROITE - .08, Y_SOL)]; q = g(pr); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([d[:, 1], -d[:, 0]], 1); n = n * np.where(n[:, 1:] < 0, -1, 1); r = q - .12 * n
    M = lambda c: np.stack([np.c_[c, np.full(len(c), A_AV + .05)], np.c_[c, np.full(len(c), -84.0)], np.c_[c, a_arriere(c[:, 1]) - .05]], 1); L.append(d_(nappe(M(q), M(r), "garniture_grise"), "SOUTE_PLANCHER", FU, "Plancher du coffre, avec la bosse centrale qui coiffe le caisson du train avant", "[M] LVY1 hauteurs ; [E] flancs de la bosse", (0, -6, 0), densite=.6))
    p = extrusion([(A_AV + .05, Y_SOL - .08), (float(a_arriere(Y_SOL)) - .06, Y_SOL - .08), (float(a_arriere(13.5)) - .06, 13.55), (A_AV + .05, 13.55)], 0, .09, fin="feutre").T(np.array([[0, 0, -1.0, X_DROITE], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1]])); L.append(d_(p, "SOUTE_PAROI_DROITE", FU, "Paroi droite opaque du coffre, derrière le panneau vissé du flanc droit", "[E] place", (-5, 0, 0), densite=.4))
    x0, x1 = (float(x_peau(np.array([Y_PLAFOND]), a, -.9)[0]) for a in (-76, -92)); ar = .06 - float(a_arriere(Y_PLAFOND)); p = extrusion([(-20.08, 75.9), (x0, 75.9), (x1, ar), (-20.08, ar)], 0, .09, fin="interieur_noir").T(np.array([[1.0, 0, 0, 0], [0, 0, 1, Y_PLAFOND], [0, -1, 0, 0], [0, 0, 0, 1]])); L.append(d_(p, "SOUTE_PLAFOND", FU, "Plafond sombre du coffre, au-dessus de la tablette et du coffret électrique", "[E]", (0, 8, 0), densite=.4)); return L


# ================================================================== 6. tablette perforee et appareillage electrique
Y_TAB, X_TAB, A_TAB = 7.50, (14.12, -8.0), (-77.45, -89.90)                       # dessous de la tablette, bord cote porte et fond, bords avant et arriere [M] LVYd
PERFORE = [(13.75, .05, -78.50, -81.20), (13.75, .05, -84.50, -88.75)]          # zones perforees (x, x, a, a) [M]
VIDES = [[(-.6, -78.45), (-.6, -80.25), (-5.8, -80.65), (-5.8, -78.05)], [(-.6, -85.3), (-.6, -88.15), (-5.8, -88.75), (-5.8, -84.7)]]      # ouvertures sombres en trapeze [M]


def perforations(z, px=.49, pa=.39, r=.112, n=8):
    """trous ronds en quinconce d'une zone (x0, x1, a0, a1) ; pas releves par autocorrelation sur LVYd redresse : .49 in le long de x, rangs a .39 in."""
    x0, x1, a0, a1 = z; na = round((a0 - a1) / pa); nx = round((x0 - x1) / (px / 2)); L = []
    for j in range(na + 1):
        for i in range(j % 2, nx + 1, 2): x = x1 + (x0 - x1) * i / nx; m = n if x > 6.9 else n - 2; L.append(cercle(x, a1 + (a0 - a1) * j / na, r, m, 180 / m))
    return L


def tablette():
    L = []; V = [adouci(v, .38, 45) for v in VIDES]; T_ = V + [q for z in PERFORE for q in perforations(z)]; C = [(X_TAB[0], A_TAB[0]), (X_TAB[0], A_TAB[1]), (X_TAB[1], A_TAB[1]), (X_TAB[1], -76.03), (12.4, -76.03), (12.4, A_TAB[0])]
    P, tr, _, _ = T.triangule(np.array(C), [np.array(t) for t in T_], (60, 60)); p = Piece().ajoute(np.c_[P[:, 0], np.full(len(P), Y_TAB), P[:, 1]], [tuple(t) for t in tr], [[tuple(P[i]) for i in t] for t in tr], "plenum_beige"); L.append(d_(p, "SOUTE_TABLETTE", FU, "Tablette de tôle au plafond du coffre : deux zones perforées et deux ouvertures, sous le coffret électrique", "[M] LVYd, LVY1 ; pas des trous mesuré par autocorrélation", (0, -4, 0), densite=.9, ouvert=1))
    # bords, raidisseurs et pattes : solides poses sur la tole
    b = lambda x, y, a, fin="plenum_beige", c=.015: B.bloc([(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])], a[0], a[1], c, fin, bas=c); x0, x1 = X_TAB; a0, a1 = A_TAB
    p = b((x0 - .02, x0 + .05), (Y_TAB - .02, Y_TAB + .40), (a1 - .02, a0), "soute_blanc") + b((x1 - .05, x0), (Y_TAB - .02, Y_TAB + .38), (a1 - .05, a1 + .02)) + somme([b((x0 - .01, x0 + .06), (Y_TAB + .30, Y_TAB + 1.05), (a - .36, a + .36), "soute_blanc") for a in (-78.1, -82.2, -88.8)])
    for a, w, h in ((-82.75, 1.10, .17), (-81.78, .16, .07), (-83.72, .16, .07)): p += enveloppe_prisme([(a - w / 2, Y_TAB + .02), (a - w / 2, Y_TAB - .015), (a - w / 2 + h * .8, Y_TAB - h), (a + w / 2 - h * .8, Y_TAB - h), (a + w / 2, Y_TAB - .015), (a + w / 2, Y_TAB + .02)], x1 + .3, x0 - .05, "plenum_beige")
    for v in V: p += couronne(T.direct(np.array(v)) * [1, -1], T.decale(T.direct(np.array(v)), -.13) * [1, -1], 0, .06, "plenum_beige").T(np.array([[1.0, 0, 0, 0], [0, 0, 1, Y_TAB - .045], [0, -1, 0, 0], [0, 0, 0, 1]]))
    p += somme([b((x - .6, x + .6), (Y_TAB + .02, Y_TAB + .10), (float(a_arriere(Y_TAB)) - .02, a1 + .01)) for x in (9.5, -4.0)]); r = revolution([(0, 0), (0, .085), (.03, .075), (.055, .04), (.06, 0)], 8, "visserie", seuil=60); p += somme([r.T(repere((6.66, Y_TAB - .035, a), (0, -1, 0))) for a in np.r_[np.linspace(-78.6, -81.1, 4), np.linspace(-84.6, -88.6, 6)]]) + somme([b((6.46, 6.86), (Y_TAB - .04, Y_TAB + .02), z, 'alu_brut', .01) for z in ((-81.45, -78.25), (-88.95, -84.25))])
    L.append(d_(p, "SOUTE_TABLETTE_BORDS", FU, "Bords pliés, raidisseurs et pattes de fixation de la tablette", "[M] LVYd, LVY1 ; [E] attaches arrière", (0, -4, 0), densite=.8))
    p = B.bloc([(-4.2, -89.3), (13.3, -89.3), (13.3, -78.0), (-4.2, -78.0)], 0, .05, .01, "noir_mat").T(np.array([[1.0, 0, 0, 0], [0, 0, 1, Y_TAB + .42], [0, 1, 0, 0], [0, 0, 0, 1]])); q = bloc(rect(17.0, 10.4, .35, 4.2, -83.6), 0, 3.6, .12, "noir_satin", bas=.12).T(np.array([[1.0, 0, 0, 0], [0, 0, 1, 8.95], [0, 1, 0, 0], [0, 0, 0, 1]])); L.append(d_(p + q, "SOUTE_ELEC_COFFRET", FU, "Coffret électrique (EPS) au-dessus de la tablette", "[O] manuel : présence ; [E] forme", (0, 5, 0), densite=.4))
    # connecteurs blancs, tringle, faisceaux
    p = Piece()
    for c, d in (((12.70, 9.55, -80.95), (1, -.42, .12)), ((12.70, 9.45, -83.55), (1, -.10, -.05)), ((12.70, 9.25, -85.55), (1, -.42, -.16))): M = repere(c, d); p += revolution([(-.10, 0), (-.10, .34), (.10, .36), (.12, .27), (.22, .27), (.22, 0)], 14, "nickel").T(M) + revolution([(.20, 0), (.20, .30), (.24, .33), (1.22, .33), (1.28, .29), (1.28, .22), (1.05, .20), (1.05, 0)], 18, "plastique_blanc").T(M)
    p += tige(7.62, 11.6, .11, 10, "ruban_brun").T(np.array([[1.0, 0, 0, 13.55], [0, 0, 1, 0], [0, -1, 0, -87.0], [0, 0, 0, 1]])); L.append(d_(p, "SOUTE_ELEC_CONNECTEURS", FU, "Connecteurs blancs et tringle, visibles entre la tablette et le bandeau", "[M] LVYd places ; [E] nature", (2, 4, 0), densite=.8))
    p = Piece()
    for i, (dy, da) in enumerate(((0, 0), (.16, .05), (.05, .22), (.24, .30))): p += B.cable([(14.35, 8.05 + dy, -82.4 + da), (15.6, 8.75 + dy, -80.6 + da), (17.4, 9.75 + dy, -78.6 + da), (18.7, 10.7 + dy, -76.6 + da * .4)], .062, 6, "cable_blanc", 1.1)
    p += balaye([(18.75, 10.9, -76.35), (18.35, 10.6, -76.95)], .26, 12, "rouge_vif")
    for q in ([(17.8, 11.4, -90.6), (18.6, 9.2, -90.9), (18.2, 7.5, -90.7), (16.6, 7.1, -90.2), (15.2, 7.55, -89.95)], [(18.4, 11.4, -90.2), (19.4, 9.4, -90.7), (19.6, 7.9, -90.9), (18.9, 7.0, -90.3), (18.2, 7.3, -89.3)], [(17.2, 11.4, -91.0), (17.6, 9.0, -91.2), (17.2, 7.2, -91.1), (16.7, 5.9, -91.3)]): p += B.cable(q, .055, 6, "cable_blanc", .8)
    L.append(d_(p, "SOUTE_ELEC_CABLES", FU, "Fils blancs du faisceau, au-dessus de la tablette et dans l'angle arrière", "[V] LVYd ; [E] tracé", (3, 4, 0), densite=.7))
    # coffret creme de la cloison avant
    M = repere((21.60, -1.85, A_AV + .01), (0, 0, -1), (-1, 0, 0)); p = bloc(rect(2.62, 5.42, .10), 0, 1.02, .03, "garniture_claire") + bloc(rect(2.70, 5.50, .13), 1.00, 1.26, .05, "garniture_claire", bas=.02); L.append(d_(p.T(M), "SOUTE_COFFRET_CREME", FU, "Coffret crème vertical sur la cloison avant, près de la porte", "[M] LVY1 ; [E] fonction inconnue", (2, 0, -3), densite=.7)); return L


def enveloppe_prisme(c, x0, x1, fin):
    """prisme de section c (a, y), de x0 a x1."""
    return extrusion(c, x0, x1, fin=fin).T(np.array([[0, 0, 1.0, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1]]))


# ================================================================== 7. arrimage et objets ranges
Y_BAR, A_BAR = 4.30, -77.30                                                       # axe de la barre de remorquage, couchee le long de la cloison avant [M] LVY1
XYA = lambda x, y, a: np.array([[1.0, 0, 0, x], [0, 1, 0, y], [0, 0, 1, a], [0, 0, 0, 1]])
SOL = lambda y, a=0.0: np.array([[1.0, 0, 0, 0], [0, 0, -1, y], [0, 1, 0, a], [0, 0, 0, 1]])                      # repere couche : X = x, Y = a, Z vers le bas


def anneau_brise(p, n, R, r=.036, m=18): return G.tore(0, R, r, m, 5, "inox_poli").T(repere(p, n))


def arrimage():
    L = []; p = Piece(); an = G.tore(0, .47, .075, 16, 6, "inox"); pl = bloc(rect(1.15, .92, .22, pas=45), -.02, .07, .02, "inox") + bloc(rect(.42, .30, .05, pas=60), .04, .22, .03, "inox"); vi = tige(.05, .13, .10, 8, "visserie", .02); pl += somme([vi.T(tra(x, 0, 0)) for x in (-.42, .42)])
    PTS = [(20.6, -79.6), (20.6, -88.4), (-11.6, -79.6), (-11.6, -88.4)]
    for x, a in PTS: M = repere((x, Y_SOL, a), (0, 1, 0), (0, 0, 1)); s = 1 if x > 0 else -1; p += pl.T(M) + an.T(repere((x + s * .32, Y_SOL + .22, a), (-s * .30, 1, 0), (0, 0, 1)))
    L.append(d_(p, "SOUTE_ANNEAUX", FU, "Quatre anneaux d'arrimage vissés dans le plancher du coffre", "[R] présence ; [E] forme et places", (0, 4, 0), densite=.8))
    p = Piece()
    for a, ph in ((-79.6, .4), (-88.4, 2.1)):
        x = np.array([20.18, 19.4, 17.6, 15.6, 13.6, 11.6, 10.1, 9.45, 9.12, 8.80, 8.48, 8.22, 7.86, 7.2, 3.6, 0, -3.6, -7.2, -7.86, -8.22, -8.48, -8.80, -9.12, -9.45, -10.3, -11.18]); y = np.r_[Y_SOL + .26, Y_SOL + .08 + .05 * (1 + np.sin(1.7 * x[1:-1] + ph)) * (np.abs(x[1:-1]) > 9.5) + (y_sol(x[1:-1]) - Y_SOL) + .03, Y_SOL + .26]; q = np.stack([x, y], 1); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([d[:, 1], -d[:, 0]], 1); n *= np.where(n[:, 1:] < 0, -1, 1); q = q + n * .035
        c = lambda q, w: np.c_[q, np.full(len(q), a + w)]; p += nappe(np.stack([c(q, w) for w in (-.5, .5)], 1), np.stack([c(q - .055 * n, w) for w in (-.5, .5)], 1), "flexible_noir")
        k = 3; M = repere((q[k][0], q[k][1] - .02, a), (n[k][0], n[k][1], 0), (d[k][0], d[k][1], 0)); p += bloc(rect(1.55, 1.36, .10, pas=45), 0, .17, .04, "alu_brosse").T(M) + bloc(rect(1.15, 1.02, .08, .15, 0, 45), .15, .34, .06, "noir_satin").T(M) + bloc([(-.68, -.50), (-.50, -.50), (-.50, .50), (-.68, .50)], .10, .30, .03, "alu_brosse").T(M)      # boucle a came
    L.append(d_(p, "SOUTE_SANGLES", FU, "Deux sangles d'arrimage noires passées sur la bosse, avec leurs boucles", "[R] deux sangles ; [E] tracé, couleur et boucle", (0, 6, 0), densite=.6)); return L


def remorquage():
    """barre de remorquage du train avant, relue sur LVY1 agrandie sept fois : etrier (ame plate et deux bras) tourne vers la porte, rouleau noir entre les bras, tube emmanche derriere l'ame par deux goussets, bague blanche, goupille chromee a tete creuse, poignee en T."""
    L = []; c = C_; y, a = Y_BAR, A_BAR; X = lambda x: x - .55; cyl = lambda x0, x1, r, ch=.03: c.cylindre((X(x0), y, a), (X(x1), y, a), r, ch); bras = adouci([(X(21.92), -.475), (X(24.92), -.475), (X(24.92), .475), (X(21.92), .475)], [.05, .46, .46, .05], 22)
    f = c.union(c.pave(XYA(X(22.05), y, a + .06), .30, 4.68, .95, .05), *[c.prisme(bras, SOL(y + s * 2.17, a + .06), -.17, .17, .05) for s in (-1, 1)], r=.09); f = c.union(f, *[c.prisme([(X(22.0), s * .60), (X(22.0), s * 1.52), (X(21.7), s * 1.50), (X(18.0), s * .92), (X(18.0), s * .60)][::s], XYA(0, y, a), -.15, .15, .04) for s in (-1, 1)], cyl(21.4, 18.9, .88, .04), r=.06); f = c.moins(f, cyl(21.75, 19.3, .69, 0), r=.02)
    L.append(d_(c.coule(f, (X(18.8), y - 2.5, a - 1.0), (X(25.05), y + 2.5, a + 1.0), "SOUTE_BARRE_FOURCHE", 1500, "rouge_peint", pas=.065, directions=[(0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)]), "SOUTE_BARRE_FOURCHE", FU, "Étrier rouge de la barre de remorquage du train avant, avec ses deux goussets", "[M] LVY1 : forme, hauteur, place", (0, 0, -8)))
    M = repere((0, y, a), (1, 0, 0), (0, 1, 0)); p = revolution([(X(9.9), 0), (X(9.9), .86), (X(19.4), .86), (X(19.4), 0)], 26, "rouge_peint").T(M) + revolution([(X(-3.6), 0), (X(-3.6), .78), (X(10.3), .78), (X(10.3), 0)], 24, "rouge_peint").T(M) + tige(-5.14, 2.78, .40, 18, "rouge_peint", .06).T(repere((X(-3.6), y, a), (0, 1, 0), (1, 0, 0)))
    L.append(d_(p, "SOUTE_BARRE_TUBE", FU, "Tube télescopique et poignée en T de la barre de remorquage", "[M] LVY1 longueur et diamètre", (0, 0, -8)))
    V = lambda x, i=0.0: repere((X(x), y, a), (0, 1, math.tan(math.radians(-i))), (1, 0, 0)); p = revolution([(X(19.42), .85), (X(19.42), .92), (X(19.47), .965), (X(20.72), .965), (X(20.78), .92), (X(20.78), .85)], 26, "plastique_blanc", ferme=True).T(M) + revolution([(X(10.24), .77), (X(10.24), .90), (X(10.38), .90), (X(10.38), .77)], 24, "inox_poli", ferme=True).T(M)
    p += revolution([(-1.42, 0), (-1.42, .12), (-1.34, .16), (-1.10, .10), (1.02, .10), (1.02, .22), (1.08, .30), (1.94, .30), (2.0, .26), (2.0, .21), (1.45, .19), (1.45, 0)], 16, "chrome", seuil=30).T(V(17.6, 6)) + revolution([(-1.34, 0), (-1.34, .10), (1.56, .10), (1.62, .06), (1.62, 0)], 10, "chrome").T(V(.6))
    p += revolution([(-2.72, 0), (-2.72, .22), (-2.66, .27), (-2.34, .27), (-2.34, .14), (2.34, .14), (2.34, .20), (2.50, .20), (2.56, .14), (2.56, 0)], 14, "chrome", seuil=30).T(V(24.45)) + anneau_brise((X(21.6), y + 2.56, a - .12), (.45, 1, .25), .38) + anneau_brise((X(22.75), y - 2.40, a - .66), (.10, 1, .12), .48) + anneau_brise((X(22.15), y - 2.43, a - .80), (-.15, 1, .10), .27)
    L.append(d_(p, "SOUTE_BARRE_AXES", FU, "Bague blanche, axe et goupille chromés, anneaux brisés de la barre de remorquage", "[M] LVY1 places ; [E] diamètres", (0, 0, -9), densite=1.1)); s = revolution([(-1.96, .12), (-1.96, .42), (-1.90, .475), (1.90, .475), (1.96, .42), (1.96, .12)], 22, "caoutchouc_noir", ferme=True).T(V(24.45))
    s += B.cable([(X(24.7), y + .55, a - .58), (X(24.3), y - .05, a - .66), (X(23.4), y - 1.1, a - .68), (X(23.0), y - 2.0, a - .70), (X(23.3), y - 2.62, a - .58), (X(24.0), y - 2.85, a - .42), (X(24.35), y - 2.66, a - .22)], .05, 6, "flexible_noir", .7) + B.cable([(X(22.7), y - 2.42, a - 1.02), (X(22.5), y - 2.85, a - 1.02), (X(22.7), y - 3.22, a - .80), (X(23.0), y - 3.36, a - .40), (X(22.7), y - 3.38, a + .05)], .035, 6, "couture_claire", .6)
    for x, r in ((12.2, .86), (1.6, .78)): s += revolution([(-.42, r - .02), (-.42, r + .08), (-.38, r + .11), (.38, r + .11), (.42, r + .08), (.42, r - .02)], 22, "caoutchouc_noir", ferme=True).T(repere((x, y, a), (1, 0, 0), (0, 1, 0))) + bloc(rect(.80, 1.10, .1, pas=60), -.03, A_AV - a - r - .04, .04, "alu_brut").T(repere((x, y, A_AV + .02), (0, 0, -1), (1, 0, 0)))
    L.append(d_(s, "SOUTE_BARRE_CORDELETTES", FU, "Rouleau noir, cordelettes et brides de la barre de remorquage", "[M] LVY1 rouleau, cordelettes ; [E] brides", (0, 0, -7), densite=.8)); return L


def housses():
    """housse de vinyle rouge, souple, posee debout au fond du coffre : dessus arrondi, coin haut arriere pointu, un grand pli oblique et des plis verticaux au milieu (LVY1 agrandie) ; une seconde derriere."""
    c = C_; M = np.array([[0, 0, 1.0, 0], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1]]); u = adouci([(76.25, Y_SOL + .04), (76.15, -5.0), (76.35, -1.5), (78.6, .30), (82.0, .95), (84.1, .55), (86.1, -.35), (85.75, -4.2), (85.35, Y_SOL + .04)], [.4, 3, 1.6, 2.5, 3, 2, .12, 3, .5], 14); v = adouci([(77.4, Y_SOL + .04), (77.3, .8), (79.6, 2.3), (82.2, 2.75), (84.6, 1.9), (85.6, -.6), (85.4, Y_SOL + .04)], [.4, 1.5, 2.5, 3, 1.6, 2.5, .5], 14); f = c.prisme(u, M, -14.0, -10.05, .95); g = c.prisme(v, M, -18.4, -13.6, 1.2)

    def h(P):
        x, y, a = P[:, 0], P[:, 1], P[:, 2]; w = np.clip((x + 12.2) / 1.6, 0, 1); b = .62 * np.exp(-((a + 80.8) / 3.9) ** 2 - ((y + 5.2) / 4.6) ** 2); m = np.exp(-((a + 80.2) / 2.7) ** 2) * np.clip((-1.6 - y) / 2.4, 0, 1); r = .17 * m * np.sin(2 * PI * (a + .14 * y) / 1.55 + .9 * np.sin(.75 * y)) + .07 * m * np.sin(2 * PI * (a - .22 * y) / .92 + 1.3)
        t = np.clip((-1.1 - y) / 6.0, 0, 1); k = (a + 82.75 + 1.75 * t) / .34; pli = .36 * np.clip((-.8 - y) / 1.2, 0, 1) * np.exp(-k * k) - .20 * np.clip((-.8 - y) / 1.2, 0, 1) * np.exp(-((a + 83.45 + 1.75 * t) / .40) ** 2); return f(P) - w * (b + r - pli)

    def g2(P): x, y, a = P[:, 0], P[:, 1], P[:, 2]; return g(P) - .16 * np.sin(.9 * a + .5 * y) - .10 * np.sin(1.3 * y - .6 * a + 1.0)
    return [d_(c.coule(c.union(h, g2, r=.12), (-19.2, Y_SOL - .1, -87.0), (-9.0, 3.6, -75.6), "SOUTE_HOUSSES", 1500, "rouge_vif", pas=.17, directions=[(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]), "SOUTE_HOUSSES", FU, "Housses rouges en vinyle, rangées debout au fond du coffre", "[M] LVY1 contour, coin pointu, grand pli ; [E] dos et seconde housse", (0, 6, 0), densite=.7)]


def verrou():
    """verrou de commandes (manuel, figure 8.6.2) : tube en T, embouts etages pour les palonniers, fourche a deux berceaux pour le volant ; range debout contre la paroi arriere."""
    x0, a0 = -2.6, -89.35; y0 = Y_BOSSE + .47; p = tige(0, 13.6, .44, 18, "rouge_peint", .05).T(repere((x0, y0, a0), (0, 1, 0), (1, 0, 0))); p += revolution([(-5.1, 0), (-5.1, .24), (-5.02, .30), (-4.30, .30), (-4.28, .43), (-4.24, .45), (4.24, .45), (4.28, .43), (4.30, .30), (5.02, .30), (5.1, .24), (5.1, 0)], 16, "alu_brut", seuil=40).T(repere((x0, y0, a0), (1, 0, 0), (0, 1, 0)))
    y1 = y0 + 13.45; p += tige(-2.9, 2.9, .36, 14, "rouge_peint", .05).T(repere((x0, y1, a0), (1, 0, 0), (0, 1, 0)))
    for s in (-1, 1): P = B.coude([(x0 + s * 2.55, y1 - .02, a0 - .72), (x0 + s * 2.55, y1 - .02, a0), (x0 + s * 2.55, y1 - .02, a0 + 1.75), (x0 + s * 2.55, y1 + .95, a0 + 1.75), (x0 + s * 2.55, y1 + .95, a0 + .35)], .32, 45); p += balaye(P, .5, 8, "caoutchouc_noir", aplat=(.36, 1.0, (0, 1, 0)))
    return [d_(p, "SOUTE_VERROU_COMMANDES", FU, "Verrou de commandes : tube en T qui bloque palonniers et volant au parking, rangé contre la paroi arrière", "[O] forme, manuel 8.6.2 ; [E] cotes et place", (0, 0, 7), densite=.8)]


# ================================================================== 8. prise de parc : sur le capot, flanc gauche bas
KC, TR = K.CAPOT, "GPU_TRAPPE"; C_TR = T.direct(np.array(adouci([(K.U_BAS, K.A_TRAPPE[0]), (K.U_HAUT, K.A_TRAPPE[0]), (K.U_HAUT, K.A_TRAPPE[1]), (K.U_BAS, K.A_TRAPPE[1])], [.22, .70, .70, .22], 18)))
GPU_TROU = [tuple(round(float(c), 4) for c in q) for q in KC.point(T.serre(T.decale(C_TR, .035), .9, 2.4))]           # contour a percer dans le capot, sur sa peau (x, y, a)
A_LOQ_GPU = -69.32; Z_PR = B.norme(np.array([.60, -.78, .08])); P_PR = np.array([18.35, -20.68, -70.13]) - 2.125 * Z_PR                       # axe et embase de la prise : embouchure recalee sur LVYd (liseré ovale visible)
R_PR = repere(P_PR, Z_PR, np.array([1.0, 0, 0]) - Z_PR[0] * Z_PR); BAIE = [(18.6, -15.2), (14.25, -19.4), (14.5, -22.3)]                      # coins interieurs de la baie (x, y) [E]


def tole_plate(carte, C, trous, d0, d1, maille, fin, dos, chant):
    """tole fermee entre les hauteurs d0 et d1 sur une carte (u, a) quelconque : comme T.tole, mais rend une Piece et accepte le capot."""
    P, t, bords, _ = T.triangule(np.asarray(C, float), [np.asarray(q, float) for q in trous], maille); n = len(P); t = [tuple(int(i) for i in q) for q in t]; V = np.r_[carte.point(P, d1), carte.point(P, d0)]; F_ = t + [tuple(n + i for i in q[::-1]) for q in t]; U = [[tuple(P[i]) for i in q] for q in t] + [[(-P[i][0] - 300, P[i][1]) for i in q[::-1]] for q in t]; M = [fin] * len(t) + [dos] * len(t); z = 600.0
    for b in bords:
        b = [int(i) for i in b]
        for i, j in zip(b, b[1:] + b[:1]): l = float(np.linalg.norm(P[j] - P[i])); F_.append((i, n + i, n + j, j)); U.append([(z, 0), (z, d1 - d0), (z + l, d1 - d0), (z + l, 0)]); M.append(chant); z += l
        z += 1
    return Piece().ajoute(V, F_, U, M)


def ovale(l, h, n=32): t = np.linspace(-PI / 2, PI / 2, n // 2); d = np.stack([(l - h) / 2 + h / 2 * np.cos(t), h / 2 * np.sin(t)], 1); return np.r_[d, -d]


def trappe():
    L = []; R = K.R_GPU; w, g, j = .22, .28, .03; trou = [(-.93 - j, -g + .10), (-.84, -g - j), (-.25 - j, -g - j), (-.25 - j, -w - j), (.92 + j, -w - j), (.92 + j, w + j), (-.25 - j, w + j), (-.25 - j, g + j), (-.84, g + j), (-.93 - j, g - .10)]; loc = lambda C: np.array([(K.U_LOQ + x, A_LOQ_GPU + y) for x, y in C])
    C = T.serre(C_TR, .85, 2.3); L.append(d_(tole_plate(KC, C, [loc(trou)], -.08, 0, (1.05, 2.3), "fuselage_ext", "gris_boitier", "fuselage_ext"), "GPU_TRAPPE_PEAU", TR, "Trappe de la prise de parc, au bas du flanc gauche du capot : elle s'ouvre vers le bas et pend", "[M] F-HAHF, N330KT, LVYd", (9, -7, 0)))
    # face interieure : bord tombe, bande, boitier de loquet clair a decoupe en bouteille, noeuds mobiles de la charniere
    D = echantillon(C_TR, 14, 1.1); W = T._dehors(D, True); E, H = (np.broadcast_to(np.array(q), (len(D), 4)) for q in ((-.24, -.29, -.29, -.24), (-.055, -.055, -.19, -.19))); p = anneau(sections(D, W, E, H, KC), "noir_satin")
    p += tole_plate(KC, T.direct(np.array(rect(2.5, .55, .04, K.U_BAS + 3.35, -70.35, 45))), (), -.105, -.055, (.9, 2.3), "ruban_brun", "ruban_brun", "ruban_brun")
    b = [(.93, .25), (.93, .75), (-1.12, .75), (-1.12, -.75), (.93, -.75), (.93, -.25), (.52, -.25), (.26, -.39), (-1.0, -.39), (-1.0, .39), (.26, .39), (.52, .25)]; p += bloc(adouci(b, [.03, .07, .60, .60, .07, .03, .08, .08, .16, .16, .08, .08], 24), -.50, -.055, .035, "garniture_claire", bas=.035).T(R)
    n = 5; A, B_ = K.GPU_A, K.GPU_B; l = float(np.linalg.norm(B_ - A)) / n; noeud = revolution([(.008, 0), (.008, .055), (.022, .07), (l - .022, .07), (l - .008, .055), (l - .008, 0)], 12, "fuselage_ext"); N = [noeud.T(repere(A + (B_ - A) * i / n, B_ - A, (1, 0, 0))) for i in range(n)]
    L.append(d_(p + N[1] + N[3], "GPU_TRAPPE_CADRE", TR, "Face intérieure de la trappe : bord tombé, bande brune, boîtier clair du loquet, nœuds de charnière", "[M] LVYd boîtier ; [P] bande ; [E] bord tombé", (6, -5, 0), densite=.8))
    # loquet affleurant : levier avec son bec, gachette
    c = C_; I = np.eye(4); S_ = G.rot("X", 90); bec = [(.66, -.05), (.90, -.05), (.99, -.205), (1.42, -.215), (1.49, -.25), (1.45, -.32), (.94, -.33), (.70, -.24)]
    f = c.union(c.prisme(rect(1.17, .44, .05, .335), I, -.13, 0, .02), c.pave(tra(.75, 0, -.13), .34, .38, .25, .05), c.cylindre((.84, -.20, -.12), (.84, .20, -.12), .10, .02), r=.04); f = c.union(f, c.prisme(bec, S_, -.14, .14, .02), r=.03); f = c.moins(f, c.capsule((-.02, 0, -.235), (.36, 0, -.235), .165), r=.015); f = c.moins(f, c.pave(tra(.03, 0, 0), .022, .6, .022, .004))
    q = c.inter(c.prisme(adouci([(-.93, -.18), (-.84, -.28), (-.25, -.28), (-.25, .28), (-.84, .28), (-.93, .18)], .05, 30), I, -.09, .02, .02), c.boule((-.59, 0, -3.2), 3.2)); q = c.union(q, c.cylindre((-.86, -.26, -.10), (-.86, .26, -.10), .055, .01), c.pave(tra(-.32, 0, -.17), .06, .24, .24, .02), r=.03); V = [(0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)]
    L.append(d_(c.coule(f, (-.30, -.26, -.36), (1.55, .26, .04), "GPU_LOQUET_LEVIER", 900, "nickel", R, .03, directions=V), "GPU_LOQUET_LEVIER", "GPU_LOQUET", "Levier du loquet de la trappe de parc : son bec se prend sous le bord du capot", "[M] place et longueur ; [P] forme ; [E] bec", (12, -9, 0), densite=1.3)); L.append(d_(c.coule(q, (-1.02, -.36, -.36), (-.17, .36, .08), "GPU_LOQUET_GACHETTE", 420, "inox", R, .03, directions=V), "GPU_LOQUET_GACHETTE", "GPU_GACHETTE", "Gâchette du loquet de la trappe de parc", "[M] place ; [P] forme", (13, -10, 0), densite=1.3))
    # baie : cornet de tole, feuillure et joint, noeuds fixes de la charniere
    D = echantillon(T.decale(C_TR, .035), 14, 1.1); W = T._dehors(D, True); E, H = (np.broadcast_to(np.array(v), (len(D), 8)) for v in ((.75, -.02, -.02, -.17, -.17, -.20, -.20, .75), (-.12, -.12, -.093, -.093, -.12, -.12, -.17, -.17))); p = anneau(sections(D, W, E, H, KC), ["noir_satin", "joint_noir", "joint_noir", "joint_noir"] + ["noir_satin"] * 4)
    a0, a1 = K.A_TRAPPE[0] + .47, K.A_TRAPPE[1] - .47; haut = lambda a: KC.point([(K.U_HAUT + .55, a)], -.155)[0][:2]; bas = lambda a: KC.point([(K.U_BAS - .55, a)], -.155)[0][:2]

    def fil(a): Q = np.array(chemin([haut(a)] + BAIE + [bas(a)], [1.2, 1.4, 1.2])); return Q
    s0, s1 = fil(a0), fil(a1); G0 = np.stack([np.c_[s0, np.full(len(s0), a0)], np.c_[s1, np.full(len(s1), a1)]], 1); d = np.gradient(s0, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); m = np.stack([-d[:, 1], d[:, 0]], 1); m = m if ((s0 - s0.mean(0)) * m).sum() > 0 else -m; p += nappe(G0, G0 + .07 * np.c_[m, np.zeros(len(m))][:, None], "gris_boitier")
    for a, da in ((a0, .07), (a1, -.07)): s = fil(a); u = np.linspace(K.U_BAS - .55, K.U_HAUT + .55, 12)[1:-1]; q = np.r_[s + .02 * m, KC.point(np.c_[u, np.full(10, a)], -.155)[:, :2]]; p += extrusion(q, min(a, a + da), max(a, a + da), fin="gris_boitier")
    L.append(d_(p + N[0] + N[2] + N[4], "GPU_BAIE", FU, "Baie de la prise de parc : cornet de tôle, feuillure avec son joint, nœuds fixes de la charnière", "[M] ouverture ; [E] profondeur et parois", (-6, 3, 0), densite=.7)); return L


def chemin(P, R):
    """ligne brisee ouverte aux coins arrondis (rayons R aux points interieurs)."""
    P = [np.asarray(p, float) for p in P]; Q = [P[0]]
    for i, r in enumerate(R):
        a, b, c = P[i], P[i + 1], P[i + 2]; u, v = B.norme(a - b), B.norme(c - b); t = r / math.tan(math.acos(np.clip(u @ v, -1, 1)) / 2)
        for k in np.linspace(0, 1, 5): Q.append((1 - k) ** 2 * (b + t * u) + 2 * k * (1 - k) * b + k * k * (b + t * v))
    return Q + [P[-1]]


def prise():
    L = []; M = R_PR
    # support : tole pliee peinte en vert clair, en travers de la baie ; sa longueur s'arrete dans les parois
    e = M[:2, 0]; o = M[:2, 3]; t_ = []
    for a, b in zip([K.CAPOT.point([(K.U_HAUT + .55, -70.2)], -.155)[0][:2]] + BAIE, BAIE + [K.CAPOT.point([(K.U_BAS - .55, -70.2)], -.155)[0][:2]]):
        a, b = np.asarray(a, float), np.asarray(b, float); s = np.linalg.solve(np.stack([e, a - b], 1), a - o)
        if -.001 <= s[1] <= 1.001: t_.append(float(s[0]))
    x0, x1 = min(t_) - .02, max(t_) + .02; p = extrusion([(x0, -.95), (x1, -.95), (x1, .95), (2.45, .95), (2.45, 2.16), (.42, 2.16), (.42, .95), (x0, .95)], -.09, .025, fin="primaire_vert"); lip = extrusion([(-.95, .0), (.95, .0), (.95, 1.42), (-.95, .80)], 2.36, 2.44, fin="soute_blanc").T(np.array([[0, 0, 1.0, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]])); p += lip
    q = bloc(rect(4.5, 1.5, .30, pas=30), 0, .50, .04, "gaine_verte"); E, I = ovale(3.34, 1.906), ovale(3.062, 1.5); S_ = lambda C, D, k, z: np.c_[D + (C - D) * k, np.full(len(C), z)]; q += anneau(np.stack([S_(E, I, 1, .46), S_(E, I, 1, 2.07), S_(E, I, .78, 2.125), S_(E, I, .22, 2.125), S_(E, I, 0, 2.08), S_(E, I, 0, .46)], 1), "gaine_verte")
    br = lambda r, z: revolution([(.46, 0), (.46, r), (z - r * .75, r), (z - r * .40, r * .82), (z - r * .12, r * .48), (z, 0)], 16, "bronze", seuil=40); q += br(.218, 1.938).T(tra(1, 0, 0)) + br(.218, 1.938) + br(.1555, 1.25).T(tra(-1, 0, 0)) + somme([ecrou_(.31, .13, "visserie", False).T(tra(x, y, .49)) for x in (-1.98, 1.98) for y in (-.42, .42)])
    # bornes, ecrous et cables d'alimentation derriere l'embase
    for x, r in ((1, .1875), (0, .1875), (-1, .095)): q += tige(-.86, .03, r, 10, "bronze", .02).T(tra(x, 0, 0)) + B.propre(G.six_pans(3.2 * r, 1.5 * r, 0, "visserie", z0=-.10 - 1.6 * r)).T(tra(x, 0, 0)) + tige(-.30 - 2.4 * r, -.16 - 1.5 * r, 2.1 * r, 14, "cuivre", .02).T(tra(x, 0, 0))
    for x in (1, 0): P = [np.array([x, -.10, -.62]), np.array([x + .1, -.75, -.72]), np.array([x + .5, -1.35, -.85]), np.array([x + .9, -1.75, -.55]), np.array([x + 1.1, -2.2, -.35])]; q += B.cable(P, .21, 9, "gaine_noire", .7)
    L.append(d_((p + q).T(M), "GPU_PRISE", FU, "Prise de parc 28 volts MS3506 : corps olive, deux grosses broches et une petite, sur son support", "[O] MS3506 cotes ; [M] LVYd orientation ; [E] support, câbles", (4, -4, 0), densite=1.1))
    # connecteur du chargeur de batterie : capuchon metallique et chainette
    N = M @ tra(1.42, 1.56, .02); p = bloc(rect(1.02, 1.02, .14, pas=45), -.02, .10, .025, "nickel") + revolution([(.08, 0), (.08, .37), (.50, .37), (.52, .41), (.60, .41), (.62, .37), (1.18, .37), (1.18, 0)], 20, "nickel", seuil=30) + revolution([(1.10, 0), (1.10, .44), (1.14, .475), (1.34, .475), (1.36, .45), (1.42, .45), (1.44, .475), (1.62, .475), (1.68, .44), (1.70, .30), (1.76, .27), (1.76, 0)], 20, "alu_poli_ext", seuil=30) + somme([tige(.09, .15, .075, 8, "visserie", .02).T(tra(x, y, 0)) for x in (-.37, .37) for y in (-.37, .37)]) + G.tore(1.84, .085, .022, 10, 5, "inox_poli")
    p += B.cable([(0, .05, 1.84), (.10, .38, 1.98), (.22, .62, 1.55), (.34, .66, .95), (.44, .56, .42), (.42, .42, .14)], .032, 5, "inox_poli", .35); L.append(d_(p.T(N), "GPU_CHARGEUR", FU, "Connecteur du chargeur de batterie, sous son capuchon retenu par une chaînette", "[M] LVYd, F-HAHF place ; [E] forme", (5, -5, 2), densite=1.1)); return L


def cable_parc():
    """cable de parc branche : objets affiches seulement quand le groupe est connecte (il traverse la trappe fermee)."""
    M = R_PR; n = 26; t = np.linspace(0, 2 * PI, n, endpoint=False); co, si = np.cos(t), np.sin(t); S_ = lambda z, l, h, k=.62, dx=0.0: np.stack([dx + l / 2 * np.sign(co) * np.abs(co) ** k, h / 2 * np.sign(si) * np.abs(si) ** k, np.full(n, z)], 1)
    c = [S_(1.99, 2.92, 1.38), S_(2.03, 2.98, 1.43), S_(3.00, 2.98, 1.43), S_(3.04, 3.20, 1.66), S_(3.40, 3.20, 1.66), S_(3.46, 3.10, 1.62), S_(4.10, 2.75, 1.60, .66), S_(4.75, 2.05, 1.56, .72), S_(5.30, 1.72, 1.52, .78), S_(8.05, 1.62, 1.46, .80), S_(8.35, 1.50, 1.36, .85), S_(8.42, 1.36, 1.22, .9)]; p = anneau(np.array(c), "rouge_brique", False)
    p += revolution([(8.36, 0), (8.36, .66), (8.50, .70), (8.62, .66), (8.70, .70), (8.82, .66), (8.90, .69), (9.02, .65), (9.10, .67), (9.45, .60), (9.50, .56), (9.50, 0)], 18, "caoutchouc_noir", seuil=50); p += somme([tige(0, .10, .13, 10, "visserie", .02).T(tra(0, .70, z) @ G.rot("X", -90)) for z in (5.9, 7.4)])
    f = p.T(M); E = lambda z: (M @ np.array([0, 0, z, 1.0]))[:3]; q = B.cable([E(9.35), E(10.6), E(12.2), (26.0, -34.5, -68.4), (27.6, -42.0, -66.9), (29.6, -48.6, -65.0), (33.4, -51.9, -62.2), (39.0, -52.42, -58.6), (46.5, -52.42, -53.6), (55.0, -52.42, -50.4), (63.0, -52.42, -45.5)], .55, 14, "gaine_noire", 1.7)
    return [d_(f, "GPU_CABLE_FICHE", FU, "Fiche rouge du groupe de parc, enfoncée dans la prise", "[P] F-HAHF, N900 ; [E] cotes", (10, -12, 0)), d_(q, "GPU_CABLE_CABLE", FU, "Câble noir du groupe de parc, jusqu'au sol", "[E] tracé", (12, -14, 0), densite=.5)]


# ================================================================== 9. panneau du filtre a carburant (ventre gauche)
CARB = [(18.0, -79.2), (18.0, -91.2), (8.1, -90.6), (8.1, -79.2)]; R_CARB = [1.65, 1.70, .50, .50]                                               # joint du panneau (x, a) [M] LVYd, F-HAHF ; bord interieur [E]
VIS_CARB = [(17.0, -79.95), (17.5, -81.9), (17.5, -83.85), (17.5, -85.9), (17.5, -87.9), (17.05, -89.8), (15.9, -90.5), (10.0, -90.22), (16.0, -79.6), (14.0, -79.55), (12.0, -79.55), (10.0, -79.55), (8.55, -81.2), (8.55, -83.4), (8.55, -85.6), (8.6, -87.85)]


def filtre():
    L = []; k = TC.KV; X = TC.ventre(VIS_CARB); L.append(d_(T.seme(T.vis_fraisee(.36, "inox"), [M @ G.rot("Z", 41 * i) for i, M in enumerate(T.reperes(k, k.de_points(X), 0.0))]), "CARB_VIS", FU, "Seize vis à tête fraisée du panneau du filtre à carburant", "[M] dix ou onze vues sur LVYd et F-HAHF ; [E] bord intérieur", (0, -6, 0), niv=1, densite=1.3, ouvert=1))
    # petite porte miroir en forme de maison, son fond sombre, son papillon
    m = TC.maison(0.0); p = tole_plate(k, m, (), -.055, 0, (1.2, 1.2), "inox_poli", "alu_brut", "inox") + tole_plate(k, TC.maison(.30), (), -.20, -.13, (1.6, 1.6), "noir_mat", "noir_mat", "noir_mat"); L.append(d_(p, "CARB_PORTE", FU, "Petite porte polie de purge du filtre à carburant, en forme de maison", "[M] LVYd", (0, -8, 0)))
    c = TC.ventre([(15.42, -88.26)]); R = T.reperes(k, k.de_points(c), 0.0, (0, 1))[0]; s = [(.33, .06), (.33, .15), (.13, .33), (.115, .46), (.29, .60), (.355, .71), (.34, .82), (.24, .87), (.12, .80), (0, .71)]; s = s + [(-x, z) for x, z in s[-2::-1]]
    p = tige(-.03, .085, .31, 20, "plastique_noir", .025) + bloc(s, -.07, .07, .022, "plastique_noir", bas=.022).T(G.rot("X", 90)); p = p.T(R); q = T.reperes(k, k.de_points(TC.ventre([(16.5, -91.45)])), 0.0)[0]; p += revolution([(-.06, 0), (-.06, .17), (.02, .17), (.04, .14), (.05, .115), (.22, .115), (.265, .085), (.275, 0)], 14, "plastique_noir", seuil=40).T(q)
    L.append(d_(p, "CARB_PAPILLON", FU, "Fermeture papillon de la petite porte, et poussoir noir juste derrière le panneau", "[M] LVYd, F-HAHF ; [E] épaisseur, rôle du poussoir", (0, -10, 0), densite=1.2)); return L


def LIGNES():
    C = np.array(adouci(CARB, R_CARB, 15)); C = np.r_[C, C[:1]]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; t = np.unique(np.r_[d, np.arange(0, d[-1], 1.4)]); Q = np.stack([np.interp(t, d, C[:, i]) for i in (0, 1)], 1)
    return [dict(genre="joint", largeur=.045, P=[tuple(float(c) for c in q) for q in TC.ventre(Q)])]


def pieces():
    return cadre() + porte() + loquets() + compas() + parois() + tablette() + arrimage() + remorquage() + housses() + verrou() + trappe() + prise() + cable_parc() + filtre()
