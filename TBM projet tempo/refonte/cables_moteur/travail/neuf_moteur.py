# @tete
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


# @tete
def bride_coussin(p, d, r, patte=(0, 1, 0), lp=.55, l=.40, ep=.10, fin="silicone_bleu", acier="inox", vis=True, n=16):
    """Collier coussine : bourrelet de silicone, feuillard, patte repliee et sa vis, orientee vers 'patte'."""
    M = repere(p, d, patte); R = r + ep; q = revolution([(-l / 2, r * .985), (-l / 2, R - .03), (-l * .40, R), (l * .40, R), (l / 2, R - .03), (l / 2, r * .985)], n, fin, ferme=True) + anneau(-l * .28, l * .28, R - .02, R + .026, n, acier)
    q = q + bloc(enveloppe([(R * .7, 0, .16), (R + lp - .16, 0, .17)], 12), -.035, .035, .008, acier)
    return (q + ((six_pans(.30, .13, fin="visserie") + tige(.10, .24, .075, 8, "visserie")).T(tra(R + lp - .16, 0, .035)) + six_pans(.30, .10, fin="visserie").T(tra(R + lp - .16, 0, -.035) @ rot("X", 180)) if vis else Piece())).T(M)
