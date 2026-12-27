# -*- coding: utf-8 -*-
"""Pratt & Whitney Canada PT6E-66XT, d'apres les vues officielles du constructeur. Axes et unites : voir formes.py."""
import math
import numpy as np
from geo import *
from formes import *
import cotes_moteur as K


def plein(profil, n=16, fin="nickel", **k):
    """Revolution toujours fermee sur l'axe : l'export ne peut pas la prendre a l'envers."""
    P = [tuple(q) for q in profil]; return revolution(([(P[0][0], 0)] if P[0][1] > 0 else []) + P + ([(P[-1][0], 0)] if P[-1][1] > 0 else []), n, fin, **k)


def anneau(z0, z1, ri, re, n=16, fin="inox"):
    """Bande ou bague a aretes vives posee sur un cylindre (feuillard, lien) : trois faces, sens garde. Le dessous n'existe pas : ses deux bords sont enfonces dans ce qu'elle serre."""
    return garde_sens(revolution([(z0, ri), (z0, re), (z1, re), (z1, ri)], n, fin))


def empile(niveaux, fin="nickel"):
    """Coque fermee qui passe par des contours de meme nombre de points : [(z, contour)], z croissant."""
    n = len(niveaux[0][1]); c = [q if aire(q) > 0 else q[::-1] for _, q in niveaux]; V = [(x, y, z) for (z, _), q in zip(niveaux, c) for x, y in q]; F, UV, h = [], [], 0.0; G = max(c, key=lambda q: abs(aire(q))); per = np.r_[0, np.cumsum([math.dist(G[j], G[(j + 1) % n]) for j in range(n)])]; N = len(niveaux)
    for i in range(N - 1):
        dz = max(abs(niveaux[i + 1][0] - niveaux[i][0]), math.dist(c[i][0], c[i + 1][0]), .004)
        for j in range(n): k = (j + 1) % n; F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j)); UV.append([(per[j], h), (per[j + 1], h), (per[j + 1], h + dz), (per[j], h + dz)])
        h += dz
    for i, s in ((0, -1), (N - 1, 1)): q = [i * n + j for j in range(n)][::s]; F.append(tuple(q)); UV.append([(9000 + 50 * s + V[a][0], V[a][1]) for a in q])
    return Piece().ajoute(np.array(V, float), F, UV, fin)


def molette(z0, z1, r, n=20, creux=.07, ch=.025, fin="nickel", deux=False):
    """Bague moletee : n cannelures vraies, coque fermee ; deux : bord avant abattu."""
    c = lambda e: [polaire((r - e) * (1 if k % 2 else 1 - creux), 180 * k / n) for k in range(2 * n)]
    return empile(([(z0, c(ch * 1.4)), (z0 + ch, c(0))] if deux else [(z0, c(0))]) + [(z1, c(0))], fin)


def tete_vis(d=.14, n=7, fin="visserie"):
    """Petite tete de vis bombee, posee en z = 0 : d, rayon."""
    return revolution([(-.02, d), (.42 * d, .84 * d), (.62 * d, 0)], n, fin, seuil=70)


L_FICHE = 4.75                                     # longueur d'un connecteur, en rayons de son corps


def fiche(r=.36, cab=.13, n=14, embase=1.32, vis=True, noir="gaine_noire", fin="nickel", joint="nylon_bleu", coudee=0.0, lien=False, cannelures=None, fine=True):
    """Connecteur circulaire complet, axe Z. z = 0 : la paroi ; le cable (rayon cab) en sort en z = L_FICHE * r. Embase carree et ses quatre vis, fut nickele, joint bleu, bague moletee, corps arriere et son ecrou, manchon noir retreint sur le cable.
    coudee : longueur du corps arriere coude a angle droit (vers +X) ; le cable sort alors en (coudee, 0, 2,85 r). fine=False : la meme fiche pour ce qui se voit de loin (ni vis ni ecrou, deux fois moins de triangles)."""
    p = Piece(); v = r * embase; k = cannelures or (n - 2 if fine else max(7, n - 5)); m = max(8, n - 4)
    if embase: p = p + bloc(rect(2 * v, 2 * v, .30 * r, pas=90), 0, .15 * r, 0, fin) + (aux(revolution([(-.01, .15 * r), (.08 * r, .11 * r), (.08 * r, 0)], 5, "visserie", seuil=70), [(x, y) for x in (-.78 * v, .78 * v) for y in (-.78 * v, .78 * v)], .15 * r) if vis and fine else Piece())
    p = p + plein([(.02 * r if embase or fine else -.03, 1.0 * r), (.44 * r if fine else .71 * r, 1.0 * r)], n, fin) + (plein([(.42 * r, 1.08 * r), (.71 * r, 1.08 * r)], n, joint) if fine else Piece()) + molette(.70 * r, 1.62 * r, 1.18 * r, k, .075, .06 * r, fin)
    if coudee:
        z = 2.85 * r; p = p + (plein([(1.60 * r, .94 * r), (1.97 * r, .92 * r)], n, fin) if fine else Piece()) + balaye(coude([(0, 0, (1.95 if fine else 1.60) * r), (0, 0, z), (1.15 * r, 0, z)], .62 * r, 30), .76 * r, n if fine else m, fin)
        return p + balaye(np.array([(1.05 * r, 0, z), (1.6 * r, 0, z), (coudee * .72, 0, z), (coudee, 0, z)]), [.80 * r, .78 * r, cab + .05, cab + .02], m, noir) + (attache((1.35 * r, 0, z), (1, 0, 0), .80 * r, (0, .6, 1), l=.12, n=10) if lien else Piece())
    p = p + (plein([(1.60 * r, .94 * r), (2.04 * r, .94 * r)], n, fin) + empile([(z, [polaire(1.02 * r, 60 * j) for j in range(6)]) for z in (2.02 * r, 2.42 * r)], fin) if fine else plein([(1.60 * r, .92 * r), (2.44 * r, .90 * r)], m, fin))
    p = p + plein([(2.38 * r, .82 * r), (3.10 * r, .78 * r), (3.75 * r, cab + .06), (4.75 * r, cab + .02)] if fine else [(2.38 * r, .82 * r), (3.20 * r, .74 * r), (4.75 * r, cab + .025)], m, noir, seuil=60)
    return p + (attache((0, 0, 2.72 * r), (0, 0, 1), .83 * r, (1, .4, 0), l=.12, n=10) if lien else Piece())


def attache(p, d, r, tete=(0, 1, 0), fin="nylon_bleu", l=.17, ep=.045, n=None, queue=.16):
    """Lien de nylon : bande plate, tete ou passe la bande, bout coupe qui depasse."""
    n = n or max(7, min(13, int(7 + 12 * r))); M = repere(p, d, tete); h = max(.7, min(1.0, l / .17)); q = anneau(-l / 2, l / 2, r - .006, r + ep, n, fin).T(M); H = M @ tra(r + ep * .4, 0, 0) @ repere((0, 0, 0), (1, 0, 0), (0, 0, 1))
    q = q + boite((-l * .75, l * .75), (-.12 * h, .12 * h), (-.02, .15 * h), fin).T(H)
    return q + (boite((-l * .42, l * .42), (.10 * h, .12 * h + queue), (.055 * h, .055 * h + ep), fin).T(H) if queue else Piece())


def gaine_sur(P, d0, d1, r, fin="gaine_noire", n=14, ep=.03, forme=None, lg=10.5):
    """Manchon qui epouse un cable entre deux distances, bords abattus, coque fermee. forme : [(fraction, epaisseur)] pour un manchon etage."""
    L = longueur(P); T = L[-1]; d0 = d0 + T if d0 < 0 else d0; d1 = d1 + T if d1 <= 0 else d1; l = d1 - d0; e = min(.05, .2 * l)
    S = ({0.0: .35 * ep, e: ep, l - e: ep, l: .35 * ep} if ep > .016 else {0.0: ep, l: ep}) if not forme else {t * l: k for t, k in forme}
    u = sorted(S); w = [S[a] for a in u]; D = set(u); P = np.asarray(P, float); g = [np.degrees(np.arccos(np.clip(np.dot(norme(P[i] - P[i - 1]), norme(P[i + 1] - P[i])), -1, 1))) if 0 < i < len(P) - 1 else 0 for i in range(len(P))]; tour = 0
    for a, k in zip(L, g):                                                                         # une section des que le cable a tourne de 14 degres
        if .12 < a - d0 < l - .12:
            tour += k
            if tour > 14 and min(abs(a - d0 - b) for b in u) > .07: D.add(float(a - d0)); tour = 0
    D = sorted(D)
    return balaye(np.array([au_long(P, max(1e-4, min(T - 1e-4, d0 + a)))[0] for a in D]), [r + float(np.interp(a, u, w)) for a in D], n, fin, lg=lg)


def cosse(rb=.13, rc=.17, pli=45, manchon_="gaine_noire", n=10, lg=.95, fin="nickel"):
    """Cosse sertie posee en z = 0 autour d'un goujon d'axe Z : oeil plat, fut releve de pli degres vers +X, coup de sertissage, manchon. Rend la piece, le point et le sens ou sort le cable."""
    R = 1.55 * rb + .10; e = .065; c, s = math.cos(math.radians(pli)), math.sin(math.radians(pli)); A = np.array([R + .55 * rc, 0, e / 2 + .02]); u = np.array([c, 0, s]); q = lambda d: A + u * d; k = rc + .055
    p = bloc(enveloppe([(0, 0, R), (R + .75 * rc, 0, .80 * rc)], 12), 0, e, 0, fin) + balaye(np.array([q(-.10), q(.14), q(.27), q(.40), q(.50)]), [.42 * rc, k, k * .84, k, k], n, fin)
    return p + balaye(np.array([q(.42), q(.46), q(.76), q(lg + .14)]), [k + .010, k + .040, rc + .055, rc + .020], n, manchon_), q(.70), u


def capuchon(R=.34, h=.62, fin="silicone_rouge", n=14, rc=.17, pli=45):
    """Capuchon souple d'une borne : cloche sur l'ecrou et manchon le long du fut de la cosse."""
    c, s = math.cos(math.radians(pli)), math.sin(math.radians(pli)); u = np.array([c, 0, s]); A = np.array([R * .55, 0, .16])
    return plein([(.0, R * 1.04), (.08, R), (h * .68, R * .97), (h * .92, R * .74), (h * 1.04, 0)], n, fin, seuil=70) + balaye(np.array([A, A + u * .62, A + u * .70, A + u * .80]), [rc + .115, rc + .10, rc + .125, rc + .11], n - 2, fin)


def chemin(points, r=.1, fleche=.040, ang=19.0, lmax=7.0, rmin=None, pas=None):
    """Axe d'un cable ou d'un tube souple qui passe par des points : jamais plie plus court que rmin (3,4 rayons), le moins de sections possible sans que la corde s'ecarte de plus de 'fleche' pouce ni tourne de plus de 'ang' degres."""
    R = rmin or max(.22, 3.4 * r); Q = np.asarray(points, float); S = souple(Q, .1); L = longueur(S); h = max(.05, R / 9); n = max(6, int(L[-1] / h)); u = np.linspace(0, L[-1], n + 1); P = np.stack([np.interp(u, L, S[:, k]) for k in range(3)], 1)
    libre = np.ones(len(P), bool); f = min(.22, .12 * L[-1]); libre[u < f] = False; libre[u > L[-1] - f] = False; libre[[0, -1]] = False
    for _ in range(900):                                                         # adoucit la ou le rayon est trop court
        d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); t = d / np.maximum(l, 1e-9)[:, None]; k = np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1)) / np.maximum((l[1:] + l[:-1]) / 2, 1e-9); w = np.zeros(len(P)); w[1:-1] = np.clip(1.6 * (k * R - 1), 0, 1)
        if w[libre].max(initial=0) < .02: break
        w = np.maximum(w, .8 * np.maximum(np.r_[0, w[:-1]], np.r_[w[1:], 0])) * libre; P[1:-1] += .5 * w[1:-1, None] * ((P[:-2] + P[2:]) / 2 - P[1:-1])
    d = np.diff(P, axis=0); d = d / np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; L = longueur(P); G = [0]; i = 0; c = math.cos(math.radians(ang))
    while i < len(P) - 1:
        j = i + 1
        while j < len(P) - 1 and L[j + 1] - L[i] < lmax:
            v = P[j + 1] - P[i]; m = P[i + 1:j + 1] - P[i]; v = v / max(np.linalg.norm(v), 1e-9)
            if d[i] @ d[j] < c or np.linalg.norm(m - (m @ v)[:, None] * v, axis=1).max() > fleche: break
            j += 1
        G.append(j); i = j
    if len(G) > 2 and L[G[-1]] - L[G[-2]] < .6 * h: del G[-2]
    return P[G]


def fil_souple(points, r, n=12, fin="cable_blanc", pas=.5, ang=19.0, lmax=7.0, **k):
    """Cable lisse par des points : rend la piece et son axe."""
    g = np.max(r) >= .19; P = chemin(points, float(np.max(r)), k.pop("fleche", .030 if g else .040), 15.0 if g else 19.0, lmax, k.pop("rmin", None)); return balaye(P, r, n, fin, lg=10.5, **k), P


def groupe(L, n=16):
    """Repere et contour commun de plusieurs cables voisins ; L : [(axe, rayon, point voisin)]. Le plan passe par les deux premiers points : un lien pose de biais reste de biais."""
    pr = lambda P, q: au_long(P, max(.02, float(longueur(P)[int(np.argmin(np.linalg.norm(P - np.asarray(q, float), axis=1)))]))); u = [pr(souple(P, .1), q) for P, _, q in L]; w = norme(u[0][0] - u[1][0]); t = norme(sum(t for _, t in u)); M = repere(sum(a for a, _ in u) / len(u), norme(t - (t @ w) * w), w); I = np.linalg.inv(M); k = []
    for (a, t), w in zip(u, L): a, t = I[:3, :3] @ a + I[:3, 3], I[:3, :3] @ t; a = a - t * (a[2] / t[2]); k.append((*a[:2], w[1]))
    return M, lambda e: enveloppe([(x, y, r + e) for x, y, r in k], n)


def lien_groupe(L, tete=(0, 1, 0), fin="nylon_bleu", l=.15, ep=.045):
    """Lien de nylon passe autour de plusieurs cables."""
    M, c = groupe(L, 10); C = c(.02); d = np.linalg.inv(M)[:3, :3] @ norme(tete); q = max(C, key=lambda v: v[0] * d[0] + v[1] * d[1]); H = M @ repere((q[0], q[1], 0), (d[0], d[1], 0), (0, 0, 1))
    return garde_sens(extrusion(c(ep), -l / 2, l / 2, [c(.003)], fin).T(M)) + boite((-l * .75, l * .75), (-.12, .12), (-.03, .15), fin).T(H) + boite((-l * .42, l * .42), (.10, .28), (.05, .05 + ep), fin).T(H)


def bride_coussin(p, d, r, patte=(0, 1, 0), lp=.55, l=.40, ep=.10, fin="silicone_bleu", acier="inox", vis=True, n=16):
    """Collier coussine : bourrelet de silicone, feuillard, patte repliee et sa vis, orientee vers 'patte'."""
    M = repere(p, d, patte); R = r + ep; q = revolution([(-l / 2, r * .985), (-l / 2, R - .03), (-l * .40, R), (l * .40, R), (l / 2, R - .03), (l / 2, r * .985)], n, fin, ferme=True) + anneau(-l * .28, l * .28, R - .02, R + .026, n, acier)
    q = q + bloc(enveloppe([(R * .7, 0, .16), (R + lp - .16, 0, .17)], 12), -.035, .035, .008, acier)
    return (q + ((six_pans(.30, .13, fin="visserie") + tige(.10, .24, .075, 8, "visserie")).T(tra(R + lp - .16, 0, .035)) + six_pans(.30, .10, fin="visserie").T(tra(R + lp - .16, 0, -.035) @ rot("X", 180)) if vis else Piece())).T(M)


def boulon(d=.17, h=None, tige_=.10, fin="visserie", rondelle=True, pans=6, n=8):
    """Comme ecrou() de la bibliotheque, en coques fermees : rondelle, six pans (a arete cassee au-dessus de 5 mm) et bout de goujon, base en z = 0."""
    h = h or .85 * d; e = .22 * d if rondelle else 0; rn, rw = .92 * d, 1.12 * d; p = plein([(0, rw), (e, rw)], n, fin) if rondelle else Piece()
    p = p + plein([(e - .005, rn), (e + h - .16 * d, rn), (e + h, rn * .80)] if d > .2 else [(e - .005, rn), (e + h, rn * .97)], pans, fin, seuil=20)
    return p + plein([(e + h - .01, .46 * d), (e + h + tige_ + .03 * d, .40 * d)], 5, fin) if tige_ else p


def creuse(d=.17, h=None, fin="visserie", n=8):
    """Vis a tete cylindrique creuse, fermee : tete et empreinte en cone."""
    h = h or .95 * d; r = .80 * d; n = 7 if d < .15 else n; return revolution([(-.01, r), (h, r), (h, .50 * d), (h * .45, 0)], n, fin, seuil=25)


def rev_f(profil, n=64, fin="acier", **k):
    """rev() toujours ferme sur l'axe du moteur."""
    P = [tuple(q) for q in profil]; return rev(([(P[0][0], 0)] if P[0][1] > 0 else []) + P + ([(P[-1][0], 0)] if P[-1][1] > 0 else []), n, fin, **k)


def bouchon_hex(plat, h, r, l, fin="inox", n=16):
    """Raccord : six pans puis bague ronde, coques fermees, base en z = 0."""
    return six_pans(plat, h, fin=fin, deux_faces=True) + plein([(h - .01, r), (l - .05, r), (l, r - .05)], n, fin)


R_FCU = .40                                        # rayon du corps des deux prises


def bosse(e, th, R0, R1, r, fin, n=20, cone=.05):
    """Bossage cylindrique radial venu de fonderie, entre les rayons R0 et R1."""
    return revolution([(R0, 0), (R0, r + cone * (R1 - R0)), (R1 - .05, r), (R1, r - .05), (R1, 0)], n, fin).T(radial(e, th))


def sur(e, y, R, cote=1):
    """Angle theta d'un point de la vue de profil (hauteur y, rayon R) : cote 1 = gauche de l'avion, -1 = droite."""
    t = math.degrees(math.asin(max(-.999, min(.999, y / R))))
    return t if cote > 0 else 180 - t


def polaire_lobes(R, lobes, n=120):
    """Contour ferme R(theta) avec des lobes [(theta, demi-largeur, hauteur)]."""
    out = []
    for i in range(n):
        t = 360 * i / n; r = R
        for t0, w, h in lobes:
            d = abs((t - t0 + 180) % 360 - 180)
            if d < w:
                r = max(r, R + h * (.5 + .5 * math.cos(math.pi * d / w)) ** .55) if h > 0 else r + h * (.5 + .5 * math.cos(math.pi * d / w))
        out.append(polaire(r, t))
    return out


def disque(contour, e0, e1, trous=(), fin="acier", c=0.0, fin_cote=None):
    """Plaque perpendiculaire a l'axe moteur, contour dans le plan (x, y), de e0 (avant) a e1 (arriere)."""
    if c:
        return bloc(contour, A_E - e1, A_E - e0, c, fin, trous=trous)
    return extrusion(contour, A_E - e1, A_E - e0, trous, fin, fin_cote)


# ================================================================== arbre et reducteur
def arbre_helice():
    """Arbre et bride de l'helice, en silhouette : le cone d'helice et le capot les cachent sous tous les angles. La piece reste, car son noeud tourne avec l'helice."""
    return rev_f([(-.40, 1.28), (0, 1.34), (0, K.R_BRIDE), (.55, K.R_BRIDE), (.62, 1.72), (2.06, 1.53)], 20, "visserie", seuil=30)


def carter_reducteur():
    """Reducteur en silhouette : le cone d'helice, le capot avant et le conduit d'echappement le cachent, portes ouvertes ou non. Il garde sa forme generale pour le reglage facultatif qui montre le moteur sans capot, et le disque qui porte l'ecusson."""
    f = "fonte_reducteur"; p = rev_f([(1.90, 2.40), (2.76, 3.48), (5.6, 3.90), (9.90, 6.6), (9.90, 7.25), (10.92, 7.34)], 16, f, seuil=30)
    p = p + bloc(rect(3.75, 3.35, .22, 5.65, 0, pas=90), 2.4, 4.30, 0, f).T(repere((0, 0, A_E), (0, 1, 0), (0, 0, -1)))
    return p + plein([(-3.0, 1.10), (.12, 1.08)], 14, f).T(repere(pe(.06, -5.28, 3.97), (0, 0, 1)))


def regulateur_helice():
    """Regulateur d'helice (PCU) en silhouette, meme raison ; son dessus incline porte la plaque."""
    f = "noir_brillant"; p = disque([(-3.1, 4.3), (2.1, 4.3), (2.1, 6.4), (1.2, 7.7), (-3.1, 7.7)], 2.2, 7.4, (), f, c=.12)
    return p + bloc(rect(2.1, 1.5, .10, pas=45), -.75, -.005, .06, f).T(repere(pe(-1.05, 7.78, 2.80), (0, .476, .879), (1, 0, 0)))


# ================================================================== echappement et generateur de gaz
def conduit():
    """Conduit d'echappement noir mat, deux sorties laterales ; solide creux obtenu par operations booleennes."""
    f = "noir_mat"; KW = dict(souder=0); N = 84
    ext = objet(rev([(10.92, 0), (10.92, 6.95), (12.6, 7.18), (17.0, 7.86), (21.0, 8.50), (23.7, 8.92), (23.7, 0)], N, f), "CONDUIT", **KW)
    aj, ret = [], []
    for c in (1, -1):
        M = repere(pe(0, K.Y_PORT, K.E_PORT), (c, 0, 0), (0, 0, -1))
        aj.append(objet(revolution([(2.0, 0), (2.0, 5.35), (6.2, 5.05), (7.7, 4.78), (9.08, 4.60), (9.08, 5.15), (9.12, 5.20), (9.28, 5.20), (9.30, 5.18), (9.30, 0)], 72, f, seuil=25).T(M), "port", **KW))
        ret.append(objet(tige(3.0, 9.6, K.R_PORT, 72, f, .0).T(M), "alesage", **KW))
        ret += [objet(tige(9.0, 9.5, .15, 12, f, 0).T(M @ tra(*polaire(4.86, 15 + 30 * i))), "trou", **KW) for i in range(12)]
    ret.append(objet(rev([(11.0, 0), (11.0, 6.80), (12.6, 7.05), (17.0, 7.73), (21.0, 8.37), (24.0, 8.84), (24.0, 0)], N, f), "dedans", **KW))
    booleen(ext, aj, "UNION"); booleen(ext, ret); jette(*(aj + ret)); nettoie(ext, .4, lisse=32)
    return ext


def cone_interne():
    """Cone interieur du conduit et sortie de turbine de puissance, visibles par les sorties d'echappement."""
    f = "acier_chaud"
    p = rev([(11.05, 2.2), (12.5, 2.35), (15.5, 2.9), (18.5, 3.75), (20.6, 4.5), (21.8, 4.75), (21.8, 0)], 48, f) + rev([(20.4, 8.25), (21.9, 7.35), (23.6, 7.30)], 60, f)
    for c in ([(11.1, 2.1), (11.1, 6.75), (17.0, 7.68), (20.3, 8.18), (20.3, 4.3), (15.5, 2.8)],):                                                    # separation des deux sorties
        q = extrusion(c, -.06, .06, fin=f).T(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, A_E], [0, 0, 0, 1.0]])); p = p + q + q.T(rot("Z", 180))
    for i in range(30):                                                                                                                              # aubes de la turbine de puissance
        a = pol(4.7, 12 * i, 22.3); b = pol(7.28, 12 * i + 1.5, 22.3)
        c = [(-.42, .02), (-.1, .13), (.30, .10), (.55, -.10), (.28, -.02), (-.1, .02)]; ax = norme(np.subtract(b, a)); M = repere(a, ax, (0, 0, 1))
        p = p + extrusion(c, 0, float(np.linalg.norm(np.subtract(b, a))), fin="acier_aube").T(M @ rot("Z", 28))
    return p


def bride_c():
    """Bride C : elle serre la section de puissance contre le generateur de gaz. On n'en voit qu'un arc, par le haut des portes : boulons a ces seuls endroits."""
    p = garde_sens(rev([(24.39, 8.95), (24.39, K.R_BRIDE_C - .02), (24.00, K.R_BRIDE_C), (23.64, 9.34), (23.64, 8.95)], 28, "acier_sombre", seuil=30))
    return p + couronne(plein([(0, .15), (.12, .13)], 5, "acier_sombre"), 60, 24.38, 9.26, 2, "ar", saute=[i for i in range(60) if not (24 <= 6 * i + 2 <= 62 or 165 <= 6 * i + 2 <= 204)])


def carter_gaz():
    """Carter du generateur de gaz : il enferme la chambre de combustion et la turbine du compresseur ; une seule coque fermee, bossages d'allumeurs et de sonde, cordons de soudure."""
    f = "acier_sombre"; e1, e2 = K.E_ECRANS[:2]
    p = rev_f([(24.38, 8.95), (e1 - .82, 9.05), (e1 - .70, 9.12), (e1 - .18, 9.12), (e1 - .10, 9.05), (34.45, 9.0), (e2 - .15, 8.80)], 60, f)
    for e, th in ((K.E_INJECTEURS - .65, -2), (K.E_INJECTEURS - .80, 182), (K.E_INJECTEURS - .50, 219)): p = p + bosse(e, th, 8.8, 9.42, .52, f, 16)
    for t in (97, 277): p = p + boite((8.95, 9.10), (-.03, .03), (A_E - e1 + .85, A_E - 24.5), f).T(rot("Z", t))
    return p


def injecteurs():
    """Quatorze injecteurs, chacun sur sa bride a deux ecrous, et la double rampe qui les alimente : les deux tubes courts vont d'un injecteur au suivant, une bague a chaque bout. Ceux du dessus et du dessous, qu'on ne fait qu'entrevoir, sont plus simples."""
    p, t = Piece(), Piece(); f = "nickel"; c = enveloppe([(-.98, -.10, .22), (.98, -.10, .22), (-.18, .92, .20), (.18, .92, .20), (0, -.72, .30)], 7); d = enveloppe([(-.98, -.10, .20), (.98, -.10, .20), (0, .92, .36), (0, -.72, .30)], 4); G = []
    for fin_ in (1, 0):
        q = bloc(c if fin_ else d, .0, .16, 0, f) + aux(boulon(.17, tige_=.08 if fin_ else 0, rondelle=False), [(-.96, -.10), (.96, -.10)], .15) + (bloc(rect(1.02, .78, .12, 0, .10, pas=45), .10, .86, .07, f) if fin_ else boite((-.51, .51), (-.29, .49), (.10, .86), f)) + bloc(rect(.70, 1.05, .10, 0, -.45, pas=90), .10, .62, 0, f)
        for x in (-.22, .22): q = q + plein([(-1.02, .20), (-.34, .22), (.44, .26), (.90, .20)] if fin_ else [(-1.02, .20), (.90, .23)], 8 if fin_ else 6, f).T(repere((x, 0, .60), (0, 1, 0)))
        G.append(q)
    for th in K.TH_INJECTEURS:
        v = (th + 180) % 360 - 180; pres = -35 < v < 50 or abs(v) > 140; A_ = radial(K.E_INJECTEURS, th, 9.05); B_ = radial(K.E_INJECTEURS, th + 360 / 14, 9.05); p = p + G[0 if pres else 1].T(A_)
        for x in (-.22, .22):
            a = (A_ @ np.array([x, .82, .60, 1]))[:3]; b = (B_ @ np.array([x, -.95, .60, 1]))[:3]; t = t + balaye(np.array([a, b]), .105, 6, "acier_sombre")
            if pres:
                for u, v_ in ((a, b), (b, a)): t = t + plein([(-.10, .15), (.11, .14)], 6, "acier_sombre").T(repere(u + (v_ - u) * .1, v_ - u))
    return p, t


def _allumeurs():
    """Sortie du manchon de chaque allumeur, d'ou part son cable : (point, sens), a gauche puis a droite."""
    out = []
    for th, s_ in ((-2, 1), (219, -1)):
        M = radial(K.E_INJECTEURS - (.65 if th < 0 else .50), th, 9.42); d = norme(np.array([-.5, -.58 * s_, .08])); out.append(((M @ np.array([-1.05, -1.07 * s_, 1.395, 1]))[:3], M[:3, :3] @ d))
    return out


def allumeurs():
    """Deux allumeurs haute energie : corps visse dans le carter, coude blinde, manchon noir d'ou part le cable du boitier d'allumage ; un bossage de sonde obture par son bouchon."""
    p = Piece()
    for (th, s_), (o, d) in zip(((-2, 1), (219, -1)), _allumeurs()):
        M = radial(K.E_INJECTEURS - (.65 if th < 0 else .50), th, 9.42); a = lambda *q: (M @ np.array([*q, 1.0]))[:3]
        p = p + (six_pans(.80, .34, fin="inox", deux_faces=True) + plein([(.33, .34), (.45, .42), (.80, .42), (.90, .24)], 14, "inox")).T(M) + balaye(coude([a(0, 0, .75), a(0, 0, 1.18), o - d * .45], .30, 30), .20, 12, "inox")
        P = np.array([o - d * x for x in (.93, .42, .30, 0)]); p = p + balaye(P, [.250, .255, .225, .185], 12, "gaine_noire") + anneau(-.06, .06, .25, .275, 12, "inox").T(repere(o - d * .62, d))
    M = radial(K.E_INJECTEURS - .80, 182, 9.42)
    return p + plein([(0, .62), (.12, .62), (.12, .50), (.22, .50)], 14, "acier_sombre").T(M) + (six_pans(.78, .42, fin="nickel", deux_faces=True) + plein([(.41, .22), (.50, .20)], 8, "nickel")).T(M @ tra(0, 0, .2))


# ================================================================== cloisons, anneau de fixation, compresseur
# Contours (x, y) des grands ecrans de tole. [P] flanc gauche et dessus : vue officielle trois quarts, camera calee (3 px) ; flanc droit : vue officielle droite (a 0,4 in pres) ;
# bas de l'ecran 1 entre x = 1 et 8, cache par les tubes sur toutes les vues : raccorde [E].
ECRAN_1 = [(9.39, -6.2), (9.47, -3.5), (9.57, -.2), (9.65, 2.2), (9.73, 4.4), (9.66, 5.6), (9.24, 6.45), (8.3, 7.65), (7.3, 8.65), (6.2, 9.45), (5.0, 9.85), (3.4, 9.95), (0, 10.0), (-3.4, 10.05), (-6.3, 10.0), (-7.5, 9.55), (-8.6, 8.5), (-10.0, 6.4), (-10.8, 4.3), (-11.1, 2.0),
           (-11.05, -.2), (-10.7, -1.9), (-9.85, -3.0), (-9.25, -4.0), (-9.0, -5.2), (-8.85, -6.4), (-8.2, -7.4), (-6.9, -8.5), (-5.6, -9.35), (-3.7, -10.05), (-1.4, -10.50), (.9, -10.45), (3.0, -9.95), (5.2, -9.55), (6.8, -9.1), (8.05, -8.1), (8.85, -7.2)]
ECRAN_2 = [(-38.5, 10.75), (-37, 11.10), (-35, 11.2), (-20, 11.2), (0, 11.25), (10, 11.3), (30, 11.22), (50, 11.17), (64, 11.1), (78, 11.08), (90, 11.03), (112, 10.95), (150, 11.1), (180, 11.2), (200, 11.12), (209, 11.05), (213.5, 10.85), (216, 10.45)]      # (angle, rayon) du bord exterieur ; ouvert en bas
ECRAN_3 = [(9.46, -6.77), (9.74, -4.6), (10.12, -2.86), (10.32, -1.0), (10.38, .45), (10.28, 2.2), (9.97, 3.7), (9.95, 5.27), (9.77, 6.25), (9.2, 7.15), (7.87, 8.04), (6.24, 8.75), (4.19, 9.55), (2.31, 10.03), (.4, 10.06), (-2.0, 10.02), (-3.9, 9.9), (-5.5, 9.5), (-6.7, 8.65),
           (-8.45, 6.85), (-9.9, 5.1), (-10.45, 3.4), (-10.5, 1.8), (-10.45, -.65), (-10.3, -3.1), (-10.0, -5.5), (-9.3, -7.1), (-8.3, -8.3), (-6.7, -9.0), (-4.55, -9.3), (-2.65, -9.45), (0, -9.4), (2.2, -9.75), (4.3, -10.25), (6.33, -10.29), (8.18, -9.45), (9.13, -8.52)]
_LIGNES = []


def dedans(q, C):
    """Point a l'interieur d'un contour ferme."""
    x, y = q; d = False
    for (a, b), (c, e) in zip(C, [C[-1]] + list(C[:-1])):
        if (b > y) != (e > y) and x < (c - a) * (y - b) / (e - b) + a:
            d = not d
    return d


def traversees(e, jeu=.14):
    """Tubes et cables qui coupent le plan e : enveloppe de chaque section, relevee sur son maillage et elargie de jeu. Les sections voisines sont reunies."""
    if not _LIGNES:
        _LIGNES.extend([tubes_huile(), tubes_droite(), vanne_decharge(), harnais()[0]])
    out = []
    for p in _LIGNES:
        z = np.asarray(p.v)[:, 2] - (A_E - e); lien = {}; vu = set()
        for f in p.f:
            c = [(min(i, j), max(i, j)) for i, j in zip(f, f[1:] + f[:1]) if (z[i] > 0) != (z[j] > 0)]
            for a, b in zip(c[::2], c[1::2]):
                lien.setdefault(a, []).append(b); lien.setdefault(b, []).append(a)
        for a in lien:
            if a in vu:
                continue
            pile = [a]; lot = []; vu.add(a)
            while pile:
                k = pile.pop(); lot.append(k)
                for b in lien[k]:
                    if b not in vu:
                        vu.add(b); pile.append(b)
            out.append(enveloppe([(*(p.v[i] + (p.v[j] - p.v[i]) * (z[i] / (z[i] - z[j])))[:2], jeu) for i, j in lot], 6))
    i = 0
    while i < len(out):
        j = next((k for k in range(len(out)) if k != i and any(dedans(q, out[i]) for q in out[k])), None)
        if j is None:
            i += 1
        else:
            out[i] = enveloppe([(*q, 0) for q in out[i] + out[j]], 1); out.pop(j); i = 0
    return out


def entaille(C, H):
    """Contour C ouvert par un passage convexe H qui deborde de la tole."""
    P = [tuple(np.array(a) + (np.array(b) - np.array(a)) * k / n) for a, b in zip(C, C[1:] + C[:1]) for n in [max(1, math.ceil(math.dist(a, b) / .06))] for k in range(n)]; d = [dedans(q, H) for q in P]
    if True not in d or False not in d:
        return C
    i = next(k for k in range(len(P)) if d[k - 1] and not d[k]); P = P[i:] + P[:i]; d = d[i:] + d[:i]; P = P[:d.index(True)]
    h = [dedans(q, C) for q in H]; j = next((k for k in range(len(H)) if h[k] and not h[k - 1]), 0); H = [q for q in H[j:] + H[:j] if dedans(q, C)]
    if H and math.dist(H[0], P[-1]) > math.dist(H[-1], P[-1]):
        H = H[::-1]
    P = P + H; return [q for k, q in enumerate(P) if abs(np.cross(np.subtract(q, P[k - 1]), np.subtract(P[(k + 1) % len(P)], q))) > 2e-5]


def cloison(e, contour, r_int, nb, r_b, fin="noir_satin", ep=.07, t_ar=.10, attaches=True, dos=True, bagues=True):
    """Ecran de tole : contour, petits trous du bord, passages des tubes et cables avec leur bague, vis de la corniere. attaches, dos : sans eux, l'ecran perd ce qui ne se voit d'aucune porte ; ses vis ne sont qu'aux arcs que l'on voit, sur la face arriere."""
    C = [tuple(q) for q in contour]; tr = [cercle(0, 0, r_int, 48)]; T_ = []; B = []
    for H in traversees(e):
        d = [dedans(q, C) for q in H]
        if all(d) and min(math.hypot(*q) for q in H) > r_int:
            T_.append(H)
        elif any(d):
            C = entaille(C, H); B.append(H)
    if attaches:
        R_ = np.array(rentre(contour, .33)); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([R_, R_[:1]]), axis=0), axis=1))]; n = round(L[-1] / 3.6)
        for k in range(n):                                                                                                   # trous d'attache des joints du capotage, tous les 3,6 in
            i = int(np.searchsorted(L, L[-1] * (k + .5) / n)) - 1; q = R_[i] + (R_[(i + 1) % len(R_)] - R_[i]) * (L[-1] * (k + .5) / n - L[i]) / (L[i + 1] - L[i])
            if math.hypot(*q) > r_b + .4 and min([math.dist(q, h) for H in T_ + B for h in H] or [9]) > .3:
                tr.append(cercle(*q, .085, 6))
    p = disque(C, e, e + ep, tr + T_, fin)
    for H in T_ if bagues else ():                                                                                           # bagues de caoutchouc
        p = p + disque(enveloppe([(*q, .08) for q in H], 2), e - .06, e + ep + .06, [rentre(H, .06)], "gaine_noire")
    v = plein([(0, .165), (.17, .15)], 6, "visserie")
    return p + (couronne(v, nb, e + ep, r_b, 3, "ar", saute=[i for i in range(nb) if not (-35 < (360 / nb * i + 3 + 90) % 360 - 90 < 55 or 118 < 360 / nb * i + 3 < 215)]) if dos else Piece())


def cloison_1():
    """Premier ecran : il tient l'air chaud de la turbine a l'ecart des accessoires."""
    e = K.E_ECRANS[0]; return cloison(e, courbe(ECRAN_1, 2), 9.0, 24, 9.22, t_ar=.02)


def cloison_2():
    """Deuxieme ecran, derriere l'anneau de fixation."""
    e = K.E_ECRANS[1]; A, R = zip(*ECRAN_2)
    c = [polaire(float(np.interp(a, A, R)), a) for a in sorted({*A, *np.arange(-32, 208, 5.0).tolist()})] + [polaire(9.10, a) for a in range(221, 320, 8)]            # en bas, il ne reste que la couronne boulonnee
    return cloison(e, c, 8.62, 24, 8.82, attaches=False, dos=False, bagues=False)


def cloison_3():
    """Troisieme ecran, contre la paroi du plenum."""
    c = [tuple(np.array(q) * min(1, K.R_ECRAN_3 / math.hypot(*q))) for q in courbe(ECRAN_3, 2)]                               # rogne dans la virole du plenum
    return cloison(K.E_ECRANS[2], c, 8.3, 20, 9.22, attaches=False, dos=False)


def anneau_fixation():
    """Anneau usine qui recoit le bati moteur : poches, percages et bossage quatre vis de chaque cote."""
    f = "anodise_noir"; KW = dict(souder=0); e0, e1 = K.E_ANNEAU; em = (e0 + e1) / 2; R = K.R_ANNEAU
    o = objet(rev([(e0, 8.98), (e0, R - .08), (e0 + .08, R), (e1 - .08, R), (e1, R - .08), (e1, 8.98)], 90, f, ferme=True), "ANNEAU", **KW); ret = []
    P = lambda piece, th, y: piece.T(radial(em, th + math.degrees(y / R), 0))
    for th in (-2, 178):
        for y in (4.95, 3.75, -4.95, -3.75):
            ret.append(objet(P(tige(9.15, 10.2, .50, 16, f, 0), th, y).T(tra(0, 0, .15 if abs(y) > 4 else -.15)), "rond", **KW))
        for y in (5.9, -5.9):
            ret.append(objet(P(tige(9.15, 10.2, .46, 16, f, 0), th, y).T(tra(0, 0, .22)), "rond", **KW))
        for y in (4.6, -4.6):
            ret.append(objet(P(extrusion(rect(.42, 1.35, .20, pas=30), 9.25, 10.2, fin=f), th, y).T(tra(0, 0, .98)), "lumiere", **KW))
        for y in (6.6, -6.6, 2.95, -2.95):
            for x in (-.95, .95):
                ret.append(objet(P(tige(9.3, 10.2, .15, 8, f, 0), th, y).T(tra(0, 0, x)), "vis", **KW))
        for y in (1.92, -1.92):                                                                                                                         # gorges cylindriques
            ret.append(objet(tige(-1.12, 1.12, .84, 20, f, 0).T(repere(pol(9.98, th + math.degrees(y / R), em), (0, 0, 1))), "gorge", **KW))
    for th in (58, 122):
        ret.append(objet(P(extrusion(rect(2.1, 2.6, .10, pas=45), 9.38, 10.2, fin=f), th, 0), "poche", **KW))
        ret += [objet(P(tige(9.2, 10.2, .20, 8, f, 0), th, y).T(tra(0, 0, x)), "vis", **KW) for x in (-.7, .7) for y in (-.9, .9)]
    for t in ret:
        t.data.materials.clear(); t.data.materials.append(matiere("alu_noir_fond"))
    booleen(o, ret); jette(*ret); nettoie(o, .4)
    return o


def vis_anneau():
    """Huit vis de l'anneau de fixation, sur les plages gauche et droite."""
    em = sum(K.E_ANNEAU) / 2; v = boulon(.24, tige_=.05, n=9)
    return somme([v.T(radial(em, th + math.degrees(y / K.R_ANNEAU), K.R_ANNEAU) @ tra(x, 0, 0)) for th in (-2, 178) for y in (-.75, .75) for x in (-.75, .75)])


def carter_compresseur():
    """Carter du compresseur, entre l'ecran 2 et le joint bleu avant : bride boulonnee, bossages de la prise P3 et de la vanne de decharge."""
    f = "acier_sombre"; a = K.E_ECRANS[1] - .15; b = K.E_JOINT_AV[0]
    p = rev_f([(a, 8.80), (a + .75, 8.74), (a + 1.8, 8.48), (a + 3.1, 8.10), (b - .70, 7.58), (b - .65, 8.05), (b - .33, 8.05), (b - .33, 8.22), (b - .02, 8.22)], 52, f)
    return p + couronne(boulon(.17, tige_=0, rondelle=False), 24, b - .65, 7.80, 4, saute=[i for i in range(24) if 30 < 15 * i + 4 < 135 or 235 < 15 * i + 4 < 290]) + bosse(K.E_VANNE, 180, 7.0, 8.35, 2.28, f, 32, 0)


def vanne_decharge():
    """Vanne de decharge du compresseur, cote droit : elle lache l'air en trop au ralenti. Son tube de commande va d'un raccord coude, sur la vanne, a une bride du carter."""
    M = radial(K.E_VANNE, 180, 0); f = "alu_brut"; p = plein([(8.20, 2.34), (8.53, 2.34)], 26, "noir_satin").T(M)
    p = p + revolution([(8.48, 0), (8.48, 2.18), (8.72, 2.14), (8.72, 1.50), (8.44, 1.10), (8.42, .30), (8.62, 0)], 24, f, seuil=50).T(M)
    p = p + aux(tete_vis(.20, 8), [polaire(1.78, a) for a in (45, 135, 225, 315)], 8.72).T(M) + bloc(rect(.55, 1.75, .25, 0, .62, pas=45), 8.70, 8.84, 0, "inox").T(M) + boulon(.26).T(M @ tra(0, 0, 8.84))
    x = -8.95; e = K.E_VANNE + 1.05; i = K.E_INJECTEURS
    p = p + boite((-.25, .25), (-.25, .25), (-.30, .42), "inox", .04).T(repere(pe(x, 1.62, e), (0, 0, 1), (1, 0, 0))) + (six_pans(.46, .30, fin="inox", z0=.02) + plein([(.30, .20), (.66, .19)], 10, "inox")).T(repere(pe(x, 1.80, e), (0, 1, 0)))
    P = coude([pe(x, 1.95, e), pe(x, 3.6, e - .05), pol(9.6, 143, 41.2), pol(9.85, 138, 39.6), pol(9.9, 137, 37.4), pol(9.78, 137, 33.0), pol(9.95, 138, 31.2), pol(10.15, 141, i + 1.05), pol(10.18, 145, i - .15), pol(9.95, 150.5, i - 1.0), pol(9.12, 153, i - 1.3)], .6, 36); p = p + balaye(P, .15, 10, "inox_poli")
    a, t = au_long(P, longueur(P)[-1] - .42); p = p + (six_pans(.40, .24, fin="inox", z0=-.12)).T(repere(a, t))
    return p + (bloc(enveloppe([(0, 0, .34), (-.62, 0, .19), (.62, 0, .19)], 9), -.12, .16, 0, "inox") + aux(boulon(.17, rondelle=False), [(-.62, 0), (.62, 0)], .16)).T(radial(i - 1.3, 153, 9.05, 60))


def joint_bleu():
    """Joint de silicone bleu contre lequel s'appuie l'avant du plenum : tout l'air de la prise passe par le compresseur. Celui de l'arriere, que personne ne voit, n'est plus dessine."""
    e, g = K.E_JOINT_AV; return garde_sens(rev([(g, 8.55), (e + .56, 8.94), (e + .24, 9.09), (e + .08, 9.00), (e, 8.84), (e, 8.15)], 48, "silicone_bleu", seuil=60, repet=4))


# ================================================================== entree d'air du moteur
def grille():
    """Tamis inox : cylindre a texture ajouree, maille de 0,22 in."""
    n = 96; e0, e1 = K.E_GRILLE; V, F, UV = [], [], []; R = K.R_GRILLE; u = 2 * math.pi * R
    for i in range(n):
        t = 360 * i / n; V += [pol(R, t, e0), pol(R, t, e1)]
    for i in range(n):
        j = (i + 1) % n; F.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1)); a, b = u * i / n, u * (i + 1) / n; UV.append([(a, 0), (b, 0), (b, e1 - e0), (a, e1 - e0)])
    return Piece().ajoute(V, F, UV, "grille")


# ================================================================== reservoir d'huile et boitier d'accessoires
def reservoir():
    """Reservoir d'huile annulaire, coule avec l'avant du boitier d'accessoires : bride boulonnee, plage plane du voyant avec ses bourrelets de fonderie, platines du cote droit, nervures, anneau de levage."""
    f = "alu_sable"; R = K.R_RESERVOIR; e0, e1 = K.E_RESERVOIR; ev = K.E_VOYANT                                             # gris clair autour du voyant sur la video
    p = rev_f([(e0, R - .12), (e0 + .12, R), (e1, R), (e1 + .08, R + .27), (e1 + .42, R + .28), (e1 + .48, R + .22)], 60, f)
    p = p + couronne(boulon(.17, tige_=.16, rondelle=False), 28, e1 + .48, R + .06, 5, "ar", saute=[i for i in range(28) if 100 < 360 / 28 * i + 5 < 325]) + couronne(boulon(.17, tige_=0, rondelle=False), 28, e1 + .48, R + .06, 5, "ar", saute=[i for i in range(28) if not 100 < 360 / 28 * i + 5 < 325 or 232 < 360 / 28 * i + 5 < 300])
    p = p + disque([(-1.3, 8.4)] + adouci([(-1.0, 8.9), (-.35, 10.25), (.35, 10.25), (1.0, 8.9)], .26)[1:-1] + [(1.3, 8.4)], e1 + .13, e1 + .37, [cercle(0, 9.85, .18, 12), cercle(0, 9.25, .12, 8)], f)              # anneau de levage arriere
    M = radial(ev, K.TH_VOYANT); z = 8.86; b = np.array([(1.18, 1.9, z), (1.18, -2.43, z)] + [(*polaire(1.18, -a) + np.array([0, -2.43]), z) for a in range(30, 151, 30)] + [(-1.18, -2.43, z), (-1.18, -1.7, z)])
    p = p + bloc(rect(3.16, 7.3, 1.10, .40, -.20, pas=22.5), 7.5, z, .06, f).T(M) + balaye(b, .10, 7, f).T(M) + balaye(coude([(1.48, 1.9, z), (1.48, -3.05, z), (1.84, -3.05, z), (1.84, 1.9, z)], .17, 45), .10, 7, f).T(M)
    M = radial(ev - .10, -13, 0); p = p + revolution([(8.0, 0), (8.0, .42), (8.76, .40), (8.78, .27), (8.55, 0)], 16, f, seuil=40).T(M)                                                               # bossage perce sous le voyant [P]
    p = p + bloc(rect(3.15, 4.15, .30, pas=45), 8.35, 8.80, .04, f).T(radial(ev + .10, 171)) + bloc(rect(3.05, 3.05, .35, pas=45), 8.3, 9.0, .04, f).T(radial(ev + .30, 196))
    return p + somme([boite((-(e1 - e0 - .3) / 2, (e1 - e0 - .3) / 2), (-.10, .10), (8.45, 8.80), f).T(radial((e0 + e1) / 2, a, 0)) for a in (60, 72, 84, 104, 116, 236, 250, 290, 304)])


def voyant():
    """Voyant de niveau d'huile, cote gauche : lisere clair, filet noir, plaque rouge, verte puis rouge, fente noire au milieu et huit vis. [V] haut, milieu et pointe du bas ; [P] limite basse du vert."""
    M = radial(K.E_VOYANT, K.TH_VOYANT, 8.87); r = .675; h0, h1 = -2.43, 2.43; g, d = .115, (-2.30, 2.20); v0, v1 = -1.95, 1.50          # x vers l'arriere, y vers le haut du moteur
    stade = lambda q, n=18: enveloppe([(0, h0, q), (0, h1, q)], n)
    p = bloc(stade(.94), 0, .07, .03, "primaire_vert") + bloc(stade(.80), .06, .115, .02, "noir_satin") + extrusion(rect(2 * g + .06, d[1] - d[0], .02, 0, (d[0] + d[1]) / 2, pas=45), .10, .125, fin="noir_brillant")
    arc = [polaire(r, a) for a in range(12, 180, 12)]
    haut = [(r, v1), (r, h1)] + [(x, h1 + y) for x, y in arc] + [(-r, h1), (-r, v1), (-g, v1), (-g, d[1]), (g, d[1]), (g, v1)]
    bas = [(-r, v0), (-r, h0)] + [(-x, h0 - y) for x, y in arc] + [(r, h0), (r, v0), (g, v0), (g, d[0]), (-g, d[0]), (-g, v0)]
    p = p + bloc(haut, .11, .16, .015, "rouge_vif") + bloc(bas, .11, .16, .015, "rouge_vif") + somme([bloc([(a, v0), (b, v0), (b, v1), (a, v1)], .11, .16, .015, "vert_voyant") for a, b in ((-r, -g), (g, r))])
    p = p + aux(plein([(0, .235), (.045, .225)], 9, "visserie") + creuse(.20, .17, n=7).T(tra(0, 0, .04)), [(-.45, 1.40), (.45, 1.40), (-.47, -.10), (.47, -.10), (-.45, -1.55), (.45, -1.55), (0, 2.80), (0, -2.80)], .155)
    return p.T(M)


def platines_droites():
    """Deux platines du flanc droit du reservoir : plaque grise a six vis (acces a la crepine), couvercle noir a quatre vis sur une prise libre."""
    N = radial(K.E_VOYANT + .10, 171); v = tete_vis(.17, 8); p = bloc(rect(2.85, 3.85, .28, pas=30), 8.78, 8.95, .03, "anodise_gris").T(N) + aux(v, [(x, y) for x in (-1.2, 1.2) for y in (-1.65, -.35, 1.65)], 8.95).T(N) + boite((-1.42, 1.42), (-1.02, -1.005), (8.94, 8.956), "gris_boitier").T(N)
    M = radial(K.E_VOYANT + .30, 196); g = "noir_satin"; q = 1.42; c = adouci([(q, -q), (q, q), (-q, q), (-q, -q)], .34)
    p = p + bloc(c, 8.98, 9.20, .05, g).T(M) + plein([(9.18, 1.36), (9.36, 1.34), (9.44, 1.22)], 28, g, seuil=50).T(M) + aux(plein([(0, .27), (.035, .26)], 9, "visserie") + tete_vis(.23, 8).T(tra(0, 0, .035)), [(x, y) for x in (-1.10, 1.10) for y in (-1.10, 1.10)], 9.20).T(M)
    return p + aux(plein([(-.02, .15), (.03, .13)], 8, g), [(0, .75), (-.65, -.4), (.65, -.4)], 9.44).T(M)


def bouchon_huile():
    """Goulotte de remplissage d'huile (fonte sombre) et son bouchon a jauge [P] : col et gros bouchon d'aluminium tourne, oreille dentelee pour le tourner, goupille de securite."""
    a = np.array(pe(3.55, 5.55, 57.8)); d = norme((.42, .80, -.42)); M = repere(a, d)
    p = plein([(-.6, .95), (.35, .76), (1.00, .72), (1.05, .78), (1.20, .78), (1.22, .74)], 24, "fonte_sombre").T(M)
    p = p + plein([(1.215, .66), (1.24, .70), (1.42, .70), (1.46, .74), (1.48, .92), (1.52, .96), (2.02, .96), (2.08, .945), (2.13, .89), (2.13, .80), (2.10, .77)], 36, "alu_brut", seuil=25).T(M)
    # couronne crenelee pour la cle, comme sur la vue officielle ; trou de la goupille de securite
    s = [polaire(.80, a) for a in range(-19, 20, 19)] + [polaire(.52, a) for a in (19, -19)]; p = p + somme([bloc(s, 2.08, 2.40, .03, "alu_brut").T(M @ rot("Z", 60 * k)) for k in range(6)])
    return p + tige(-.86, .86, .045, 8, "inox").T(M @ tra(0, 0, 2.27) @ rot("X", 90)) + plein([(2.08, .30), (2.18, .28), (2.20, .22)], 12, "alu_brut").T(M)


RETOUR_HUILE = (np.array([-.60, -8.12, A_S - 59.6]), (0, -1, 0))      # dessous du boitier d'accessoires ou se visse l'embase de la gaine n210 (gaines_fluides), et son sens


def boitier_accessoires():
    """Boitier d'accessoires (AGB) : il entraine pompes, alternateurs et demarreur. Cone de fonderie sombre [P] : grosse semelle ronde a gauche, a l'epaule arrondie, semelle carburant, semelle basse des pompes, bossages, raccord du retour d'huile qui revient du radiateur."""
    f = "fonte_sombre"; b = K.E_RESERVOIR[1] + .45; Q = np.diag([1, 1, -1, 1.0]); B_ = tra(0, 0, A_E)                          # contre la bride arriere du reservoir
    p = rev_f([(b + .10, 8.62), (b + .25, 8.55), (b + .42, 8.12), (56.0, 7.82), (57.4, 7.35), (58.1, 6.90), (59.40, 5.42), (59.50, 5.2)], 48, f)
    G = repere((4.4, 2.1, A_E), (0, 0, -1)); p = p + plein([(b + .50, 3.70), (56.6, 3.80), (58.6, 3.62), (59.40, 3.40), (59.60, 3.22)], 36, f, seuil=45).T(G)
    p = p + bloc(adouci([(-5.0, -2.2), (-.4, -2.2), (-.4, 4.6), (-5.0, 4.6)], .7, 30), 57.8, 60.75, .14, f).T(Q).T(B_) + bloc(adouci([(-4.75, -1.95), (-.65, -1.95), (-.65, 4.35), (-4.75, 4.35)], .6, 30), 60.70, 60.86, 0, "acier_usine").T(Q).T(B_)
    p = p + bloc(adouci([(-3.4, -8.1), (3.9, -8.1), (4.4, -4.0), (-3.9, -4.0)], .8, 30), b + .30, 60.2, .14, f, bas=.14).T(Q).T(B_)
    # bossages a bouchon, bague de roulement, vis de la grosse semelle et du couvercle arriere
    for e_, th, r in ((57.0, -14, .36), (56.3, 152, .34), (56.6, 236, .40)): p = p + (plein([(-.9, r + .08), (.47, r)], 13, f) + six_pans(r * 1.25, .20, fin="acier_usine", z0=.46)).T(repere(pol(float(np.interp(e_, [54.85, 56.0, 57.4, 58.1], [8.05, 7.82, 7.35, 6.90])), th, e_), norme(np.array([math.cos(math.radians(th)), math.sin(math.radians(th)), -.30]))))
    p = p + couronne(boulon(.17, tige_=0, rondelle=False), 9, 59.50, 4.9, 30, "ar", th1=150) + aux(creuse(.17), [polaire(2.92, 60 * i + 10) for i in range(6)], 59.58).T(G)
    # retour d'huile du radiateur : bossage venu de fonderie ; l'embase, la gaine et son collier sont a gaines_fluides (zone tuyaux)
    return p + plein([(-1.20, .86), (-.02, .70), (.02, .66)], 18, f, seuil=50).T(repere(*RETOUR_HUILE))


def _poche(c, saillie, larg, fin):
    """Cadre en relief autour d'une poche de fonderie : contour c dans le plan z = 0."""
    c = c if aire(c) > 0 else c[::-1]; return garde_sens(bloc(adouci(c, .16, 45), -.02, saillie, .03, fin, trous=[adouci(rentre(c, larg), .10, 90)[::-1]]))


def PRISE_CARBURANT(): return repere(pe(1.72, -1.28, 65.95), norme((.28, .86, -.42)), (1, 0, 0))      # prise du capteur, au bout du coude de carburant : z vers le cable


def _prises_fcu():
    """Les deux grosses prises coudees de l'arriere du regulateur [P] : reperes, axe z vers l'arriere, x vers le cote ou sort le cable."""
    return [repere(pe(-.55, 5.35, 65.50), (0, 0, -1), (.35, -.94, 0)), repere(pe(-1.45, 4.25, 65.50), (0, 0, -1), (.55, -.84, 0))]


def regulateur_carburant():
    """Regulateur de carburant (FCU) et son alternateur a aimants, sur la semelle droite du boitier d'accessoires [P] : il dose le carburant des injecteurs sur ordre du calculateur. Fonderies noires a nervures, couvercle a huit vis, filtre et son bol, corps d'alternateur nickele, deux prises coudees, raccords de carburant."""
    f = "noir_brillant"; Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]])                                                    # x, y, e
    B = lambda x0, x1, y0, y1, e0, e1, c=.10, r=.22, fin=f: bloc(adouci([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r, 45), e0, e1, c, fin).T(Q); ar = lambda x, y, e: repere(pe(x, y, e), (0, 0, -1), (1, 0, 0))
    p = B(-4.7, -.2, -1.6, 4.3, 60.8, 61.3, .06) + B(-4.3, .35, .2, 5.75, 61.0, 64.8, .16, .35) + B(-4.75, -2.6, 1.0, 4.6, 61.4, 65.6, .16, .4) + B(-2.4, .9, 1.9, 5.65, 64.4, 65.5, .12, .3)
    p = p + B(-3.6, .8, -2.3, .9, 61.2, 64.2, .16, .35) + B(-1.6, 1.2, -1.7, 1.5, 63.9, 65.9, .14, .3)
    # couvercle du dessus : plaque a bord franc, huit colonnettes et leurs vis
    p = p + bloc(adouci([(-4.40, 61.0), (.45, 61.0), (.45, 64.75), (-4.40, 64.75)], .30, 45), 5.78, 6.02, .05, f).T(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_E], [0, 0, 0, 1.0]])); v = tete_vis(.17, 7)
    for x in (-4.12, -2.70, -1.28, .16):
        for e in (61.28, 64.47): p = p + (plein([(5.05, .25), (6.12, .23)], 7, f) + v.T(tra(0, 0, 6.12))).T(repere((x, 0, A_E - e), (0, 1, 0)))
    # flancs : poches a bord tombe et nervures, que montrent les deux vues officielles
    G = np.array([[0, 0, 1, .35], [0, 1, 0, 0], [-1, 0, 0, A_E], [0, 0, 0, 1.0]])                                             # x : e, y : hauteur, z : vers la gauche
    for (e0, e1, y0, y1) in ((61.45, 62.85, 2.75, 4.75), (63.15, 64.5, .85, 2.05)): p = p + _poche([(e0, y0), (e1, y0), (e1, y1), (e0, y1)], .10, .14, f).T(G)
    for y in (.75, 2.35, 5.05): p = p + bloc(rect(3.0, .16, 0, 62.9, y), -.02, .11, .04, f).T(np.array([[0, 0, 1, .35], [0, 1, 0, 0], [-1, 0, 0, A_E], [0, 0, 0, 1.0]]))
    for e in (61.75, 62.75, 63.75): p = p + bloc(rect(.16, 4.4, 0, -e, 3.0), -.02, .11, .04, f).T(np.array([[0, 0, -1, -4.3], [0, 1, 0, 0], [1, 0, 0, A_E], [0, 0, 0, 1.0]]))
    # pattes de fixation sur la semelle du boitier d'accessoires et vis de l'arriere
    for x, y in ((-4.95, 3.9), (-4.95, -1.2), (.05, 4.0), (.05, -1.2)): p = p + bloc(enveloppe([(0, 0, .30), (.42 if x < -2 else -.42, 0, .34)], 8), 0, .34, 0, f).T(ar(x, y, 60.86)) + boulon(.20, tige_=.16, rondelle=False).T(ar(x, y, 61.20))
    for x, y, e in ((-3.9, 4.9, 64.8), (-3.9, .8, 64.8), (.0, .75, 64.8), (.62, 2.25, 65.5), (.62, 5.3, 65.5), (-2.1, 2.25, 65.5), (-1.25, -1.35, 65.9), (.85, 1.15, 65.9), (.85, -1.35, 65.9)): p = p + (plein([(-.4, .23), (.05, .22)], 7, f) + v.T(tra(0, 0, .04))).T(ar(x, y, e))
    # doseur, filtre et son bol, corps nickele de l'alternateur a aimants
    p = p + plein([(0, .95), (1.62, .92), (1.70, .84)], 22, f, seuil=35).T(ar(-3.55, 2.6, 65.4)) + (bloc(rect(1.5, 1.1, .2, pas=45), 1.66, 2.0, .05, "nickel") + aux(tete_vis(.13, 6), [(x, y) for x in (-.56, .56) for y in (-.36, .36)], 2.0)).T(ar(-3.55, 2.6, 65.4))
    M = repere(pe(-5.05, 3.4, 61.9), (-.12, -.97, -.2)); p = p + plein([(0, .97), (2.55, .92), (2.60, 1.02), (2.95, 1.02), (3.10, .74)], 24, f, seuil=35).T(M) + six_pans(.62, .34, fin="nickel", z0=3.08).T(M)
    p = p + bloc(enveloppe([(0, 0, .30), (1.0, 0, .42)], 8), .35, .75, 0, f).T(M)
    M = repere(pe(-4.95, 3.55, 64.35), (-.10, -.98, -.10)); p = p + plein([(0, .71), (1.9, .68), (1.94, .76), (2.24, .74)], 20, f, seuil=35).T(M) + six_pans(.70, .30, fin="nickel", z0=2.22, deux_faces=True).T(M) + bloc(enveloppe([(0, 0, .30), (.62, 0, .34)], 8), .35, .70, 0, f).T(M)
    M = ar(-1.2, .6, 65.7); p = p + plein([(0, 1.35), (1.66, 1.30), (1.78, 1.18)], 28, "alu_brut", seuil=30).T(M) + aux(boulon(.17, tige_=0), [polaire(1.02, 60 * i) for i in range(6)], 1.78).T(M) + plein([(1.74, .50), (1.88, .46)], 14, "alu_brut").T(M)
    # les deux prises coudees de l'arriere [P] : un cable va au raccord du bas, l'autre a la pompe
    for K_, c in zip(_prises_fcu(), (.12, .10)): p = p + fiche(R_FCU, c, 13, embase=1.22, coudee=1.45, fin="inox", fine=False, cannelures=12).T(K_)
    # raccords de carburant : gros corps nickele de gauche et son coude, trois raccords orientes vers le bas, bouches par un ecrou borgne
    M = ar(1.55, -1.65, 61.0); p = p + plein([(-.35, .52), (2.42, .52), (2.46, .57), (3.34, .55), (3.38, .46), (3.60, .46), (3.64, .60), (4.12, .58)], 14, "nickel", seuil=25).T(M)
    K_ = PRISE_CARBURANT(); p = p + balaye(coude([pe(1.55, -1.65, 65.0), pe(1.55, -1.65, 65.62), (K_ @ np.array([0, 0, .06, 1]))[:3]], .30, 30), .30, 12, "nickel") + fiche(.27, .12, 12, embase=0, fin="nickel", fine=False).T(K_)
    for x, y, e, d in ((-2.9, -2.3, 62.1, (0, -1, -.1)), (-1.7, -2.3, 62.6, (0, -1, 0)), (-3.6, -2.0, 63.3, (-.5, -.8, -.2))):
        p = p + (six_pans(.62, .30, fin="inox", z0=-.02) + plein([(.26, .24), (.62, .24)], 9, "inox") + six_pans(.52, .30, fin="inox", z0=.60) + plein([(.88, .17), (.96, .14)], 7, "inox")).T(repere(pe(x, y, e), d))
    return p


def echangeur_huile():
    """Rechauffeur de carburant par l'huile du moteur, bas arriere droit [P] : corps de fonderie a angles ronds, cylindre du regulateur de temperature au-dessus, deux conduits qui les joignent, equerre de tole vissee a la bride du boitier d'accessoires. L'huile chaude y empeche le carburant de givrer."""
    f = "nickel"; Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]]); ar = lambda x, y, e: repere(pe(x, y, e), (0, 0, -1), (1, 0, 0))
    p = bloc(adouci([(-5.35, -9.35), (-2.65, -9.35), (-2.65, -6.95), (-5.35, -6.95)], .42, 30), 56.4, 60.9, .26, f, bas=.26).T(Q) + bloc(adouci([(-5.42, -9.42), (-2.58, -9.42), (-2.58, -6.88), (-5.42, -6.88)], .46, 45), 58.38, 58.62, 0, f).T(Q)
    p = p + plein([(57.0, .68), (57.08, .74), (61.36, .74), (61.41, .69), (61.46, .74), (61.98, .70)], 20, f, seuil=40).T(repere((-4.0, -5.85, A_E), (0, 0, -1)))
    for e in (58.0, 60.1): p = p + plein([(5.95, .31), (6.76, .31), (6.80, .42), (7.0, .42)], 10, f, seuil=40).T(repere(pe(-4.46, 0, e), (0, -1, 0)))
    # entree et sortie : raccord arriere ou se serre la gaine de carburant, bouchon de purge, raccord avant vers la pompe
    p = p + (six_pans(.95, .34, fin=f, z0=-.20, deux_faces=True) + plein([(.12, .36), (.60, .38)], 14, "inox") + six_pans(.86, .30, fin="inox", z0=.58, deux_faces=True) + plein([(.86, .44), (1.42, .43)], 14, "inox")).T(ar(-4.0, -7.75, 61.05))
    p = p + (six_pans(.62, .42, fin=f, z0=-.18) + six_pans(.40, .26, fin="inox", z0=.23)).T(repere(pe(-5.12, -9.1, 57.6), (-.5, -.86, 0))) + balaye(np.array([pe(-3.6, -8.2, 56.6), pe(-3.45, -8.4, 54.9)]), .34, 14, f)
    # equerre de tole : du cylindre a la bride du boitier d'accessoires
    A_, B_, C_ = (np.array(q) for q in (pe(-4.55, -5.62, 57.25), (*polaire(8.42, 212), A_E - 54.62), (*polaire(8.42, 236), A_E - 54.62))); n = norme(np.cross(B_ - A_, C_ - A_)); n = n if n[0] < 0 else -n; M = repere(A_, n, B_ - A_); I = np.linalg.inv(M); c = [tuple((I @ np.array([*q, 1]))[:2]) for q in (A_, B_, C_)]; c = c if aire(c) > 0 else c[::-1]
    p = p + bloc(adouci(rentre(c, -.30), .32, 45), -.03, .03, 0, "inox").T(M) + aux(boulon(.17, tige_=.08, rondelle=False), [tuple((I @ np.array([*q, 1]))[:2]) for q in (B_ * .97 + A_ * .03, C_ * .97 + A_ * .03)], .03).T(M)
    return p


def pompe_recuperation():
    """Pompes de recuperation d'huile, sous le boitier d'accessoires [P] : elles ramenent l'huile du reducteur et l'envoient au radiateur par le gros coude de sortie."""
    f = "nickel"; Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]]); ar = lambda x, y, e: repere(pe(x, y, e), (0, 0, -1), (1, 0, 0)); p = Piece()
    for x, y, r, e0, e1 in ((-3.35, -8.65, 1.02, 53.0, 55.0), (-2.55, -9.35, .78, 52.8, 55.2), (3.3, -5.4, 1.05, 60.1, 62.3), (4.35, -5.0, .82, 60.1, 62.9), (2.4, -5.85, .78, 60.1, 63.2)):
        p = p + plein([(e0, r - .04), (e1 - .50, r), (e1 - .47, r + .05), (e1 - .26, r + .05), (e1, r - .04)] if r > .9 else [(e0, r - .04), (e1 - .30, r), (e1, r - .06)], 18, f, seuil=35).T(repere((x, y, A_E), (0, 0, -1))) + aux(boulon(.17, tige_=0, rondelle=False), [polaire(r * .70, a) for a in (30, 150, 270)], e1).T(repere((x, y, A_E), (0, 0, -1)))
    p = p + bloc(adouci([(1.5, -6.6), (5.2, -6.3), (5.2, -4.2), (1.6, -4.4)], .4, 45), 60.1, 61.2, .1, f).T(Q) + bloc(adouci([(-4.3, -9.6), (-1.9, -10.05), (-1.8, -7.9), (-4.2, -7.7)], .5, 45), 53.4, 54.2, .08, f).T(Q)
    # coude de sortie vers le radiateur d'huile, ses deux ecrous ; la gaine se serre sur l'embout du bas
    P = coude([pe(4.35, -5.0, 62.7), pe(4.35, -5.0, 64.20), pe(4.50, -7.55, 64.25)], .85, 18); p = p + balaye(P, .46, 18, "inox") + six_pans(1.15, .34, fin="alu_brut", z0=.0, deux_faces=True).T(ar(4.35, -5.0, 62.86)) + anneau(-.10, .10, .45, .53, 20, "inox").T(repere(P[-1] - norme(P[-1] - P[-2]) * .55, P[-1] - P[-2]))
    p = p + (six_pans(1.25, .50, fin="alu_brut", z0=.0, deux_faces=True) + plein([(.49, .55), (1.38, .54)], 18, "alu_brut")).T(repere(pe(4.5, -7.45, 64.25), (.06, -1, 0)))
    M = ar(2.4, -5.85, 63.2); return p + fiche(.23, .10, 12, embase=0, fin="inox", fine=False).T(M)                             # prise du capteur de pression d'huile, au bout de la pompe


def tubes_huile():
    """Les deux gros tubes inox du flanc gauche : retour d'huile du reducteur vers les pompes du boitier d'accessoires."""
    f = "inox"; a = [pe(3.0, -4.62, 9.6), pe(4.95, -5.95, 11.2), pe(5.35, -6.55, 16.0), pe(6.2, -7.15, 21.8), pe(6.95, -7.62, 24.9), pe(6.95, -7.62, 37.6), pe(6.35, -7.12, 42.6), pe(6.35, -7.12, 54.2), pe(6.0, -6.9, 57.6), pe(4.6, -6.05, 60.5)]
    b = [pe(6.7, -5.9, 25.7), pe(7.9, -6.70, 27.0), pe(7.95, -6.75, 37.6), pe(7.05, -6.45, 42.6), pe(7.05, -6.45, 54.2), pe(6.6, -6.2, 57.6), pe(4.8, -5.1, 60.5)]
    A_, B_ = coude(a, 1.1, 24), coude(b, 1.0, 24); p = balaye(A_, .40, 20, f) + balaye(B_, .30, 18, f) + bloc(rect(1.5, 1.1, .25, pas=45), -.2, .35, 0, "nickel").T(radial(25.9, -41.5, 8.95)) + aux(boulon(.15, tige_=0), [(-.55, 0), (.55, 0)], .35).T(radial(25.9, -41.5, 8.95))
    for P, r, e in ((A_, .40, 22.4), (A_, .40, 56.6), (B_, .30, 56.6)):                                                        # raccords a manchon
        i = int(np.argmin(abs(P[:, 2] - (A_E - e)))); p = p + garde_sens(revolution([(-.55, r * .96), (-.52, r + .08), (.52, r + .08), (.55, r * .96)], 20, f)).T(repere(P[i], norme(P[min(i + 1, len(P) - 1)] - P[i - 1])))
    return p + manchette((6.95, -7.62), .40) + manchette((7.95, -6.75), .30) + passe_paroi((6.35, -7.12), .40) + passe_paroi((7.05, -6.45), .30)


def passe_paroi(q, r):
    """Passe-paroi de caoutchouc dans la paroi arriere du plenum (rayon 12,1 a e = 49,45, puis 9,1 a e = 50,59)."""
    e = 50.59 - (math.hypot(*q) - 9.1) * .38
    return garde_sens(revolution([(-.22, r * .94), (-.18, r + .20), (.18, r + .20), (.22, r * .94)], 14, "gaine_noire", seuil=60)).T(repere((*q, A_E - e), (0, 0, 1)))


def manchette(q, r):
    """Manchette de caoutchouc autour d'un tube parallele a l'axe, a la traversee du cone avant du plenum (rayon 9,1 a e = 30,7 puis 0,43 in par pouce)."""
    e = 30.69 + (math.hypot(*q) - 9.1) / .4306; l = r / .4306 + .16
    return garde_sens(revolution([(-l, r * .94), (-l + .02, r + .09), (l - .02, r + .09), (l, r * .94)], 12, "gaine_noire", seuil=50)).T(repere((*q, A_E - e), (0, 0, 1)))


def couronne_locale(piece, n, r, M, a0=0):
    return somme([piece.T(M @ tra(*polaire(r, a0 + 360 / n * i))) for i in range(n)])


def tubes_droite():
    """Tubes inox du flanc droit et du dessous : drain et air des joints, de la bride C au boitier d'accessoires ; trois drains, du carter au boitier. Un raccord a chaque bout."""
    P = lambda th, R, e: pol(R, th, e); f = "inox_poli"
    Q = coude([P(236, 8.05, 55.1), P(236, 9.42, 55.1), P(236, 9.42, 50.6), P(233, 9.42, 41.2), P(232.3, 9.6, 39.6), P(232, 9.97, 37.6), P(232, 9.97, 32.3), P(229, 9.97, 27.0), P(222, 9.80, 25.35), P(220.5, 9.32, 24.75)], .8, 26); p = balaye(Q, .24, 14, f)
    p = p + (six_pans(.70, .34, fin="nickel", z0=-.34, deux_faces=True) + plein([(-.02, .27), (.42, .27)], 12, "nickel")).T(repere(P(220.5, 9.32, 24.80), Q[-1] - Q[-2])) + (six_pans(.74, .30, fin="nickel", z0=-.12, deux_faces=True) + bouchon_hex(.62, .30, .27, .62, "inox", 12).T(tra(0, 0, .17))).T(radial(55.1, 236, 7.98)) + bloc(rect(1.1, 1.0, .2, pas=90), 0, .62, .08, "alu_brut").T(radial(33.6, 232, 9.0))
    for th, R, r in ((262, 9.70, .15), (268, 9.75, .19), (275, 9.70, .15)):
        q = coude([P(th, 8.9, 25.6), P(th, R + .4, 26.1), P(th, R + .4, 31.5), P(th + 1, R + .4, 37.6), P(th, 9.36, 40.2), P(th, 9.36, 50.6), P(th - 1, 9.15, 54.4), P(th - 3, 7.95, 58.6)], .6, 32)
        p = p + balaye(q, r, 10, f) + bouchon_hex(3.4 * r, .22, 1.35 * r, .46, "inox", 10).T(repere(P(th, R + .4, 27.1), (0, 0, 1))) + (six_pans(3.4 * r, .26, fin="inox", z0=-.62)).T(repere(q[-1], q[-1] - q[-2])) + six_pans(3.4 * r, .24, fin="inox").T(radial(25.6, th, 9.03)) + manchette(polaire(R + .4, th), r) + passe_paroi(polaire(9.36, th), r)
    for e, a, b in ((27.9, 10.10, 10.15),):
        p = p + bride(P(262, a, e), (0, 0, 1), .15, polaire(1, 280) + (0,), l=.5, lp=.35, vis=False) + bride(P(268, b, e), (0, 0, 1), .19, polaire(1, 270) + (0,), l=.5, lp=.35)
    return p + manchette(polaire(9.97, 232), .24) + passe_paroi(polaire(9.42, 236), .24)


def raccords_superieurs():
    """Au sommet du reservoir [P] : raccord coude de mise a l'air, bouche, et sonde de temperature d'huile sur sa bride a deux ecrous."""
    b = K.E_VOYANT + .65; f = "alu_brut"; p = (six_pans(.86, .42, fin=f, z0=0, deux_faces=True) + plein([(.41, .40), (.62, .38)], 14, f)).T(repere(pe(-1.6, 8.5, b), (0, 1, 0)))
    p = p + balaye(coude([pe(-1.6, 9.0, b), pe(-1.6, 10.42, b), pe(-1.6, 10.42, b + .95)], .36, 30), .37, 14, f) + (plein([(-.10, .44), (.36, .42)], 14, f) + six_pans(.92, .30, fin="nickel", z0=.34, deux_faces=True) + plein([(.62, .34), (.70, .28)], 10, "nickel")).T(repere(pe(-1.6, 10.42, b + .75), (0, 0, -1)))
    M = repere(pe(.9, 8.62, b - .20), norme((.10, .93, .35)), (1, 0, 0)); p = p + bloc(enveloppe([(0, 0, .56), (-.66, 0, .20), (.66, 0, .20)], 10), -.16, .10, 0, f).T(M) + aux(boulon(.15, tige_=.08, rondelle=False), [(-.66, 0), (.66, 0)], .10).T(M)
    return p + plein([(.08, .46), (.76, .46), (.78, .52), (1.16, .50)], 16, f, seuil=40).T(M)


# ================================================================== harnais electriques
def passe_cable(a, r):
    """Passe-cable de caoutchouc au point a du cone avant du plenum."""
    return garde_sens(revolution([(-.13, r * .94), (-.11, r + .20), (.11, r + .20), (.13, r * .94)], 14, "gaine_noire", seuil=60)).T(repere(a, (*norme(np.array([a[0], a[1], 0]))[:2], .4306)))


def _sondes_agb():
    """Les deux capteurs de tours, sur le flanc droit du boitier d'accessoires [P] : (pied, normale de la semelle, repere de la prise : z vers le cable)."""
    out = []
    for th, e, R1, d in ((206, 58.75, 7.75, (.02, .93, -.37)), (184, 58.45, 7.95, (.03, .96, -.27))):
        n = np.array((*polaire(1, th), 0)); a = np.array(pol(5.9, th, e)); b = np.array(pol(R1, th, e)); d = norme(d); out.append((a, n, b, repere(b + d * .62, d, n)))
    return out


CONNECTEURS_AR = ((-6.56, -10.58), (-8.02, -9.98)); S_CONNECTEURS = 58.1; R_CONNECTEURS = .60; PRISE_AGB = .42      # x, y et station des deux gros connecteurs du bas [P] ; faisceaux_cloison repart de leur dos


def bride(p, d, r, patte=(0, 1, 0), fin="silicone_bleu", acier="inox", l=.42, lp=.42, vis=True, ep=.095, n=None):
    """Collier coussine leger : bourrelet de silicone a bords abattus et feuillard, enfonces dans ce qu'ils serrent, patte repliee et vis."""
    n = n or (10 if r < .2 else 13); M = repere(p, d, patte); R = r + ep; q = garde_sens(revolution([(-l / 2, r * .94), (-l * .46, R), (l * .46, R), (l / 2, r * .94)], n, fin, seuil=60)) + anneau(-l * .27, l * .27, R - .02, R + .025, n, acier)
    q = q + boite((R * .75, R + lp), (-.16, .16), (-.035, .035), acier); return (q + (tete_vis(.13, 7, "inox").T(tra(R + lp - .14, 0, .035)) if vis else Piece())).T(M)


def harnais():
    """Faisceaux blancs du moteur, colliers bleus et connecteurs. Trois maillages : cables, colliers, connecteurs. Chaque cable va d'une prise a une prise, a un passage de la cloison ou se fond dans le grand faisceau sous un manchon noir."""
    c, k, q = Piece(), Piece(), Piece(); P = lambda th, R, e: pol(R, th, e); g = "gaine_noire"

    def fil(pts, r, cols=(), pas=None, n=None, fin="cable_blanc", patte=None):
        nonlocal c, k
        n = n or (14 if r > .235 else 12 if r > .098 else 8); S = chemin(pts, r, .055 if r > .1 else .07, 20.0); c = c + balaye(S, r, n, fin, lg=10.5)
        for f in cols:
            a, t = au_long(S, f * longueur(S)[-1]); pt = patte or tuple(-np.array([a[0], a[1], 0]) / max(np.hypot(a[0], a[1]), 1e-6)); pose_ = 37.4 < A_E - a[2] < 50 and np.hypot(a[0], a[1]) > 12; k = k + bride(a, t, r, pt, lp=.10 if pose_ else .42, vis=not pose_)      # pose_ : couche sur la virole du plenum
        return S
    X = lambda M, *v: (M @ np.array([*v, 1.0]))[:3]; L1 = L_FICHE * R_CONNECTEURS - .04
    # avant : un seul cable, du reducteur au grand manchon noir (ce qui precede ne se voit jamais) ; deux fils des sondes T5 et leurs bornes dorees, en haut a droite de la bride C
    G0 = fil([P(213, 6.6, 9.5), P(215, 8.0, 10.6), P(222, 9.6, 13.5), P(228, 10.1, 18.5)], .26, n=8)
    F1, F2 = ([X(repere((*CONNECTEURS_AR[i], A_S - S_CONNECTEURS), (0, 0, 1)), 0, 0, z) for z in (L1 + .55, L1)] for i in (0, 1))
    G1 = fil([P(228, 10.1, 18.5), P(218, 10.25, 22.0), P(200, 10.2, 24.4), P(180, 10.0, 25.0), P(160, 10.0, 25.3), P(142, 10.2, 26.4), P(133, 11.1, 30.0), P(129, 11.6, 33.0), P(128, 12.05, 35.85), P(128, 12.68, 38.2), P(129, 12.66, 41.0), P(134, 12.64, 45.4), P(144, 12.64, 47.4), P(157, 12.64, 48.3), P(174, 12.64, 48.6), P(190, 12.64, 48.7), P(204, 12.6, 48.9), P(216, 12.5, 50.2), P(230, 12.95, 51.6), P(237.2, 12.85, 53.4)] + F1,
        .33, (.13, .22, .30, .40, .48, .60, .69, .76))
    AG = radial(57.35, 92, 7.05); ag = PRISE_AGB * L_FICHE     # il part d'une prise droite au sommet du boitier d'accessoires [E]
    G2 = fil([X(AG, 0, 0, ag - .04), X(AG, 0, 0, ag + .55), P(96, 10.5, 57.0), P(105, 11.1, 56.2), P(116, 12.1, 54.4), P(135, 12.35, 52.3), P(160, 12.1, 51.3), P(182, 12.05, 51.3), P(204, 12.05, 51.1), P(216, 12.4, 51.6), P(226, 12.85, 52.6), P(230.6, 12.85, 53.9)] + F2, .33, (.42, .60))
    a, b = au_long(G0, longueur(G0)[-1] - 1.0)[0], au_long(G0, longueur(G0)[-1] - .85)[0]; q = q + balaye(np.array([a, b, au_long(G0, longueur(G0)[-1] - .3)[0], G1[0], au_long(G1, .45)[0], au_long(G1, 1.05)[0], au_long(G1, 1.2)[0]]), [.30, .42, .44, .44, .43, .42, .35], 14, g)      # manchon de jonction, dans l'axe des deux cables
    q = q + fiche(PRISE_AGB, .33, 14, embase=1.2, fin="nickel", fine=False).T(AG) + gaine_sur(G2, .12, 1.45, .33, g, 14, .06)      # les deux cables des capteurs de tours le rejoignent sous ce manchon
    # rameau de la vanne de decharge : du grand faisceau, par le passe-cable du plenum, a sa prise droite, vue par la grille
    fil([P(128, 12.0, 35.7), P(128, 11.6, 36.3), P(131, 10.95, 37.4), P(141, 10.8, 38.2), P(154, 11.0, 38.55), P(166, 11.15, 38.75), P(172, 10.9, 38.8), P(172, 10.12, 38.8)], .165, n=10); q = q + passe_cable(P(128, 11.6, 36.35), .165) + fiche(.30, .165, 11, embase=1.25, fine=False, fin="inox").T(radial(38.8, 172, 8.74))
    # cables des deux allumeurs, de leur manchon aux deux sorties haute tension du boitier d'allumage
    (oa, da), (ob, db) = _allumeurs(); (h1, h2) = _sorties_ht()
    fil([ob - db * .12, ob + db * .55, P(223, 11.5, 30.0), P(226, 12.4, 33.2), P(226, 13.08, 35.85), P(225.6, 12.6, 38.3), P(225.4, 12.46, 42.0), P(225.2, 12.45, 47.0), P(225, 12.42, 50.0), P(225, 12.15, 53.4), P(224.6, 12.15, 60.0), pe(-8.55, -8.2, 63.6), pe(-8.45, -7.4, 66.4), pe(-8.55, -6.78, 68.2)] + [X(h2, 0, 0, .55), X(h2, 0, 0, 0)], .17, (0.4742, 0.6502, 0.8064), n=10)
    fil([oa - da * .12, oa + da * .55, P(-22, 11.2, 27.6), P(-34, 11.6, 28.6), P(-42, 12.0, 31.2), P(-45, 12.6, 33.6), P(-45.4, 13.08, 35.85), P(-45.4, 12.6, 38.3), P(-45.3, 12.47, 42.0), P(-45.2, 12.46, 47.0), P(-44.6, 12.42, 50.2), P(-43, 12.1, 53.4), P(-41.5, 12.3, 60.0), pe(8.75, -7.7, 63.2), pe(6.9, -7.05, 65.7), pe(3.2, -6.8, 66.8), pe(-2.0, -6.7, 66.9), pe(-6.2, -5.9, 67.4), pe(-8.0, -5.15, 68.5)] + [X(h1, 0, 0, .55), X(h1, 0, 0, 0)], .175, (0.404, 0.5313, 0.6487), n=10)
    # cable des capteurs du reducteur, du reducteur au passage gauche de la cloison
    fil([P(-54, 7.0, 10.7), P(-55, 8.3, 11.6), P(-57, 8.9, 14.0), P(-57, 9.6, 21.0), P(-54, 10.7, 25.5), P(-51, 11.6, 30.5), P(-49.8, 12.6, 33.6), P(-49.6, 13.08, 35.85), P(-49.4, 12.6, 38.3), P(-49.3, 12.47, 42.0), P(-49.2, 12.46, 47.0), P(-48.6, 12.42, 50.2), P(-47, 12.1, 53.4), P(-45.6, 12.05, 60.0), P(-44.8, 12.03, 66.0), (8.55, -8.45, A_S - 69.6), (8.55, -8.45, A_S - 71.0)], .175, (.10, .5561, .7579), n=10)
    # alimentation du boitier d'allumage : de sa prise au passage droit de la cloison
    K_ = _prise_allumage(); fil([X(K_, 0, 0, L_FICHE * .36 - .03), X(K_, 0, 0, L_FICHE * .36 + .30), pe(-15.35, -9.75, 69.1), pe(-14.2, -9.95, 68.9), pe(-11.4, -9.45, 68.9), pe(-9.5, -8.75, 69.3), (-8.75, -8.45, A_S - 70.1), (-8.7, -8.45, A_S - 71.0)], .13, (.45,), fin=g)
    for i, (t, col) in enumerate(((124, "rouge_vif"), (128, "vert_vif"), (134, "or_anodise"), (138, "or_anodise"))):
        a = np.array(P(t, 9.75, 24.75)); q = q + (boite((-.21, .21), (-.15, .15), (-.30, .14), "or_anodise") + boulon(.13, tige_=.08, fin="or_anodise", rondelle=False).T(tra(0, 0, .14))).T(repere(a, (*polaire(1, t), 0), (0, 0, 1))) + plein([(-.05, .075), (.42, .075)], 7, col).T(repere(a + np.array((*polaire(.12, t), 0)), (0, 0, -1)))
        fil([a + np.array((*polaire(.12, t), -.36)), P(t, 10.1, 25.8), P(t * .5 + 66, 10.6, 27.4), P(132, 11.0, 29.8)], .07, pas=.6, n=6)
    q = q + boite((-.8, .8), (-1.8, 1.8), (9.35, 9.55), "noir_satin").T(radial(24.9, 131))
    # les deux gros connecteurs du bas [P] : equerre commune serree sur le tube bas droit du bati [E], une fiche devant, une derriere
    (x1, y1), (x2, y2) = CONNECTEURS_AR; Y = repere((0, 0, A_S - S_CONNECTEURS), (0, 0, 1), (1, 0, 0)); T_ = repere((-9.63, -10.72, A_S - S_CONNECTEURS), (.0106, -.156, -1)); r = R_CONNECTEURS
    q = q + bloc(enveloppe([(x1, y1, .84), (x2, y2, .84), (-9.10, -10.48, .34)], 14), -.05, .05, 0, "inox").T(Y) + anneau(-.32, .32, .60, .655, 18, "inox").T(T_) + bloc(rect(.62, .60, .08, -9.12, -10.49, pas=90), -.34, -.04, 0, "inox").T(Y) + aux(boulon(.15, tige_=.05), [(-9.10, -10.30), (-9.10, -10.68)], .05).T(Y)
    for x, y in CONNECTEURS_AR:
        for s_ in (1, -1): q = q + fiche(r, .33, 16, embase=1.12, fin="acier_usine", cannelures=14, fine=s_ > 0).T(repere((x, y, A_S - S_CONNECTEURS + .05 * s_), (0, 0, s_)))
    # capteurs de tours du boitier d'accessoires [P] : pied noir, ecrou frein, coude nickele, fiche a large bague, cable blanc jusqu'au faisceau du dessus
    for (a, n, b, K_), rf, suite in zip(_sondes_agb(), (.16, .20), ([pe(-6.7, 3.4, 61.3), pe(-5.8, 6.4, 61.2), pe(-4.0, 8.5, 59.3), P(99, 9.85, 57.7), P(94, 9.80, 57.35)], [pe(-7.3, 5.1, 59.8), pe(-5.4, 7.6, 59.2), P(108, 9.7, 58.1), P(93, 9.70, 57.40)])):
        M = repere(a, n); w = K_[:3, 2]; q = q + plein([(-.3, .56), (.66, .48)], 14, "fonte_sombre").T(M @ tra(0, 0, .35)) + six_pans(.78, .34, fin="nickel", z0=1.02, deux_faces=True).T(M) + balaye(coude([a + n * 1.2, b, b + w * .66], .40, 30), .27, 12, "nickel") + bloc(enveloppe([(0, 0, .30), (.62, 0, .16)], 10), .80, .98, 0, "nickel").T(M) + boulon(.13, tige_=0).T(M @ tra(.62, 0, .98))
        q = q + plein([(-.05, .41), (.44, .41)], 14, "nickel").T(K_) + fiche(.42, rf, 14, embase=0, fin="nickel", fine=False, cannelures=13).T(K_ @ tra(0, 0, .38)); z = .38 + L_FICHE * .42; fil([X(K_, 0, 0, z - .04), X(K_, 0, 0, z + .6)] + suite, rf, (.62,))
    q = q + plein([(-.02, .24), (.25, .38), (1.5, .39), (1.7, .34)], 12, g, seuil=50).T(repere(P(91, 9.62, 57.55), np.subtract(P(103, 10.7, 56.3), P(92, 9.6, 57.2))))
    # du regulateur de carburant : un cable a la prise du coude de carburant, l'autre au capteur de la pompe d'huile
    A_, B_ = _prises_fcu(); o1, o2 = (X(M, u, 0, 2.85 * R_FCU) for M, u in ((A_, 1.44), (B_, 1.44))); u1, u2 = A_[:3, 0], B_[:3, 0]; E_ = PRISE_CARBURANT(); z = L_FICHE * .27
    fil([o1, o1 + u1 * .4, pe(.75, 2.4, 67.95), pe(1.55, 1.2, 67.75), X(E_, 0, 0, z + .45), X(E_, 0, 0, z - .03)], .12, (.38,), patte=(1, 0, 0)); fil([o2, o2 + u2 * .4, pe(.1, 1.4, 68.2), pe(.8, -1.8, 68.0), pe(1.9, -4.4, 66.8), pe(2.4, -5.85, 65.0), pe(2.4, -5.85, 63.2 + L_FICHE * .23 - .02)], .10)
    return c, k, q


# ================================================================== calculateur
BOITIER_A = (-14.2, -5.75)            # [E] place du boitier d'allumage sur la face avant de la cloison, cote droit, entre le puits du train et le condenseur


def _prise_allumage(): return repere(pe(BOITIER_A[0] - 1.5, BOITIER_A[1] - 1.655, 69.2), (0, -1, 0), (1, 0, 0))      # prise d'alimentation, sous le boitier


def _sorties_ht():
    """Sorties des deux cables haute tension : reperes, z vers le cable, origine au bout du manchon."""
    x, y = BOITIER_A; return [repere(pe(x + 2.80 + 2.12, y + dy, 69.2), (1, 0, 0), (0, 1, 0)) for dy in (.78, -.78)]


def boitier_allumage():
    """Boitier d'allumage haute energie [P], sur quatre plots contre la face avant de la cloison pare-feu [E] : il envoie les etincelles aux deux allumeurs pendant le demarrage. Deux sorties haute tension blindees, une prise d'alimentation, une tresse de masse."""
    x, y = BOITIER_A; M = repere(pe(x, y, 71.19), (0, 0, 1), (1, 0, 0)); g = "noir_satin"
    p = bloc(rect(7.0, 3.1, .30, pas=45), .34, .46, 0, "alu_brut").T(M) + bloc(rect(5.6, 3.3, .18, pas=45), .46, 3.45, .10, g).T(M) + bloc(rect(5.75, 3.45, .20, pas=45), 2.66, 2.78, 0, g).T(M) + bloc(rect(5.75, 3.45, .20, pas=45), .46, .62, 0, g).T(M)
    # nervures verticales du boitier [P] et vis du couvercle
    p = p + somme([bloc(rect(.22, 3.42, .05, x_, 0, pas=45), .60, 2.68, .03, g).T(M) for x_ in (-1.4, 0, 1.4)]) + aux(creuse(.13), [(a * 2.5, b * 1.36) for a in (-1, 0, 1) for b in (-1, 1)], 3.45).T(M)
    p = p + aux(plein([(-.02, .35), (.32, .35)], 12, "gaine_noire") + plein([(.44, .28), (.49, .27)], 9, "visserie") + tete_vis(.19, 8).T(tra(0, 0, .48)), [(a * 3.16, b * 1.12) for a in (-1, 1) for b in (-1, 1)], 0).T(M)
    for K_ in _sorties_ht():                                                                                                  # origine de K_ : le bout du manchon, a 2,12 in de la face du boitier
        p = p + (plein([(-2.14, .46), (-2.03, .45)], 14, "inox") + six_pans(.78, .40, fin="inox", z0=-2.04, deux_faces=True) + plein([(-1.65, .30), (-1.15, .30)], 12, "inox") + molette(-1.34, -.86, .36, 11, .07, .02, "inox", deux=False) + plein([(-.88, .29), (0, .19)], 11, "gaine_noire")).T(K_)
    p = p + fiche(.36, .13, 14, fin="nickel").T(_prise_allumage())
    # tresse de masse, du plot bas gauche a la cloison
    a, b = (M @ np.array([-3.16, -1.12, .72, 1]))[:3], (M @ np.array([-3.95, -1.75, .10, 1]))[:3]; w = balaye(souple([a, a * .6 + b * .4 + np.array([0, .10, .30]), b], .25), .11, 8, "tresse_metal")
    return p + w + (plein([(0, .20), (.05, .20)], 12, "nickel") + boulon(.16, tige_=.06, n=8).T(tra(0, 0, .05))).T(M @ tra(-3.95, -1.75, .04)) + plein([(0, .20), (.06, .20)], 12, "nickel").T(M @ tra(-3.16, -1.12, .69))


