# -*- coding: utf-8 -*-
"""Phare de roulage et d'atterrissage à diodes du TBM 960 de 2024 (Whelen Aerospace Technologies, taille PAR-36, huit optiques), son collier, son support et ses fils.
Tout appartient à la partie fixe de la jambe (JAMBE).

Repères locaux, donnés en matrices vers T (repère de la jambe) :
  MC  repère C du phare : origine au centre de la lèvre avant du collier, x vers la gauche de l'avion, y vers le haut, z = axe du phare, vers l'avant
  ML  le même, tourné de ROULIS autour de l'axe : la platine des optiques n'est pas montée tout à fait droite dans son collier
  MS  repère du support : X et Y de la jambe dans le plan de la face avant (Z = FACE), profondeur suivant z, dessus du bras parallèle à l'axe du phare
La face visible (optiques, textes, vis, joint, lèvre, pattes, bras, écrous) est relevée sur la photo de face du TBM 960 de 2024 [P].
L'arrière du phare, la profondeur du boîtier, la selle cachée du berceau et le trajet des fils ne sont visibles sur aucune photo : [E]."""
import math
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from geo import *
from formes import *
import finitions
import cotes_train as K

# ------------------------------------------------------------------ pose lue sur la photo de face, exprimée par rapport à celle de K
DECAL = (-.030, .084, 0.0)                         # [P] centre du collier dans le plan de la glace de K : un peu à droite et plus haut
PENTE = (.113, .015)                               # [P] pentes de l'axe par rapport à la normale de K : 6,4° de lacet vers la droite de l'avion, 0,9° vers le bas
ROULIS = -2.04                                     # [P] rotation de la platine des optiques dans le collier
OEIL = (2.822, -9.353, 29.033)                     # appareil photo de la vue de face, dans ML : ce qui est lu dans le plan z = 0 est ramené à sa vraie profondeur par vise()
_c, _s = math.cos(math.radians(K.PHARE_INCL)), math.sin(math.radians(K.PHARE_INCL)); _GK = np.stack([[1, 0, 0], [0, _c, _s], [0, -_s, _c]], 1)


def _base(a, b):
    n = norme((-a, -b, 1.0)); x = norme(np.array([1.0, 0, 0]) - n[0] * n); return np.stack([x, np.cross(n, x), n], 1)


MC = np.eye(4); MC[:3, :3] = _GK @ _base(*PENTE); MC[:3, 3] = np.array(K.PHARE_T) + _GK @ np.array(DECAL)
ML = MC @ rot("Z", ROULIS)
AXE = MC[:3, 2]                                    # axe réel du phare dans T
FAISCEAU = dict(o=K.PHARE_T, d=(0, -.218, .976))   # demandé par la fiche, pour placer la lumière (T) ; l'axe lu sur la photo est AXE
R_GLACE, R_COLLIER = 1.935, K.PHARE_R[1]           # [P] la partie vitrée fait 1,94 de rayon ; les 2,17 de K comprennent le joint noir
R_LEVRE = 2.245                                    # [P] bord intérieur de la lèvre blanche du collier
PLATINE = "phare_platine" if "phare_platine" in finitions.F else "gris_boitier"      # la platine réelle est gris lavande : finition demandée à l'intégrateur, gris_boitier en attendant
TOUR = 46                                          # segments des grands cercles


def vise(x, y, z):
    """Point lu dans le plan z = 0 de ML -> position à la profondeur z qui se projette au même endroit de la photo."""
    k = z / OEIL[2]; return x + (OEIL[0] - x) * k, y + (OEIL[1] - y) * k


# ------------------------------------------------------------------ outils propres au module
def secteur(profil, a0, a1, n, fin):
    """Profil fermé [(z, R)] tourné de a0 à a1 degrés autour de Z, bouts pleins."""
    k = len(profil); P = np.array(profil, float); per = np.r_[0, np.cumsum(np.hypot(*(np.roll(P, -1, 0) - P).T))]; Rm = P[:, 1].max(); V, F, UV = [], [], []; pas = math.radians(a1 - a0) / n * Rm; bande = max(1, int(9.0 / pas))
    for j in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * j / n); V += [(r * math.cos(t), r * math.sin(t), z) for z, r in profil]
    for j in range(n):
        u = (j % bande) * pas + 60.0 * (j // bande)
        for i in range(k):
            h = (i + 1) % k; F.append((j * k + i, j * k + h, (j + 1) * k + h, (j + 1) * k + i)); UV.append([(u, per[i]), (u, per[i + 1]), (u + pas, per[i + 1]), (u + pas, per[i])])
    p = Piece().ajoute(V, F, UV, fin)
    for j, d in ((0, 3000), (n, 3010)):
        t = math.radians(a0 + (a1 - a0) * j / n); p.ajoute([(r * math.cos(t), r * math.sin(t), z) for z, r in profil], [tuple(range(k))], [[(d + z, r) for z, r in profil]], fin)
    return p


def tole(P, ep, z0, z1, fin, ch=.012):
    """Tôle pliée : ligne moyenne P dans le plan XY, épaisseur ep, largeur de z0 à z1 (nombres, ou un par point) ; arêtes cassées."""
    P = np.asarray(P, float); m = len(P); z0, z1 = np.broadcast_to(np.asarray(z0, float), m), np.broadcast_to(np.asarray(z1, float), m); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1)
    N = np.vstack([n[:1], n[1:] + n[:-1], n[-1:]]); N /= np.linalg.norm(N, axis=1)[:, None]; N[1:-1] /= np.maximum((N[1:-1] * n[1:]).sum(1), .6)[:, None]; e = ep / 2; c = min(ch, ep * .3); L = longueur(P); V, F, UV = [], [], []
    for i in range(m):
        V += [(*(P[i] + N[i] * x), z) for x, z in ((-e, z0[i] + c), (-e + c, z0[i]), (e - c, z0[i]), (e, z0[i] + c), (e, z1[i] - c), (e - c, z1[i]), (-e + c, z1[i]), (-e, z1[i] - c))]
    l = float((z1 - z0).max()); s = np.cumsum([0, c * 1.4, ep - 2 * c, c * 1.4, l - 2 * c, c * 1.4, ep - 2 * c, c * 1.4, l - 2 * c])
    for i in range(m - 1):
        for j in range(8):
            h = (j + 1) % 8; F.append((i * 8 + j, i * 8 + h, (i + 1) * 8 + h, (i + 1) * 8 + j)); UV.append([(s[j], L[i]), (s[j + 1], L[i]), (s[j + 1], L[i + 1]), (s[j], L[i + 1])])
    for i in (0, m - 1):
        F.append(tuple(i * 8 + j for j in range(8))); UV.append([(50 + 10 * (i > 0) + s[j] % l, j * .01) for j in range(8)])
    return Piece().ajoute(V, F, UV, fin)


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def six(plat, h, fin, z0=0.0, **k):
    """six_pans sans ses sommets inutilisés."""
    return propre(six_pans(plat, h, fin=fin, z0=z0, **k))


def filets(z0, z1, r, pas, fin, n=8, creux=.018):
    """Tige filetée simplifiée : un anneau en V par filet."""
    n = min(n, 6)
    k = max(2, round((z1 - z0) / pas)); q = [(z0, 0)]; d = (z1 - z0) / k
    for i in range(k):
        q += [(z0 + d * i, r - creux), (z0 + d * (i + .5), r)]
    return revolution(q + [(z1, r - creux), (z1, 0)], n, fin, seuil=20)


# ------------------------------------------------------------------ la face : platine, optiques, diodes, textes
Z_FOND, Z_OPT, Z_DIODE = -.065, .005, -.054        # dans ML : platine ; dessus des optiques, en saillie de 0,07 ; diodes au fond de leur trou [P : décalages apparents entre diode, hexagone et bord du trou]
PAS_X, PAS_Y, CX, CY = .9396, .8175, -.005, .023  # [P] réseau hexagonal serré : pas de 0,94 in, lu sur les huit diodes (écart quadratique 0,5 pixel)
OPTIQUES = [(CX + PAS_X * i, CY + PAS_Y * j) for i, j in ((-1, 1), (0, 1), (1, 1), (-1.5, 0), (1.5, 0), (-1, -1), (0, -1), (1, -1))]
LAMAGES = [(-.490, 1.406), (.472, 1.410), (-.473, -1.338), (.450, -1.350)]       # [P] centres des quatre puits de vis ; rayon 0,25
R_LAMAGE, Z_LAMAGE = .250, -.365                   # [P] rayon au bord ; profondeur 0,30 in, déduite du décalage apparent des vis au fond
R_LAMAGE_BAS, Z_LAMAGE_BAS = .240, -.275           # [P] les deux puits du bas, à peine plus sombres que la platine : 26,4 px de rayon sur 28kemb, contre 27,5 en haut ; [E] profondeur, sans repère sur une paroi aussi claire


CRETES = (-.383, -.303, -.223, -.137, -.063, .017, .108, .177, .257, .337, .417)      # [P] aretes claires entre les cannelures : pas de 0,080 in, le même calage sur les huit optiques ; deux sont décalées de 0,01 pour encadrer le trou de la diode
BOMBE = .030                                       # [E] flèche de l'optique, du centre au bord : le haut regarde le ciel, le bas le sol ; c'est ce qui donne les dents claires du haut et le bas plus sombre de la photo


def optique():
    """Une optique, centrée sur sa diode [P] : disque strié (R 0,495) rogné par un hexagone pointe en haut, un peu bombé. Tout est en RELIEF dans une seule matière claire (refonte du 25/12/2026) :
    des cannelures verticales au pas de 0,08 in, à fond bombé, séparées par des arêtes vives ; chacune finit en haut par une pointe, d'où les dents claires ; le bord du bas est abattu ; la diode est au fond d'un puits.
    Les huit optiques ont les mêmes UV : l'atlas les empile, ce qui permet une texture fine."""
    s, d, e, R = .0125, .028, .018, .495; w = PAS_X / 2 - .0012; t = math.tan(math.radians(30)); Rc = w * 2 / math.sqrt(3); zb = Z_FOND - .040; X = (-w, *CRETES, w); n = len(X) - 1
    clair, vif, gris, sombre = "phare_optique", "phare_filet", "phare_facette", "phare_fond"; p = Piece(); T4 = (.012, .1199, .1344, .0818); trou = lambda x: float(np.interp(x, X[4:8], T4)); disque = lambda x: math.sqrt(max(R * R - x * x, 0)); bord = lambda x: Rc - abs(x) * t
    bas = lambda x: -min(bord(x) - .017, disque(x)); haut = lambda x: min(.385, bord(x) - .045, disque(x) - .020); pied = lambda x: max(haut(x) - min(.06 + .9 * max(abs(x) - .08, 0), .25), bas(x) + .10); S = lambda x, y: Z_OPT - BOMBE * (x * x + y * y) / (R * R)
    P = lambda x, y, h=0.0: (x, y, S(x, y) - h); plat = lambda q: (5 + q[0], 5 + q[1]); entre = lambda a, b, m: [a + (b - a) * k / m for k in range(m + 1)]

    def face(C, fin, uv=plat):                                            # polygone en éventail depuis son premier point
        p.ajoute(C, [(0, i, i + 1) for i in range(1, len(C) - 1)], [[uv(C[j]) for j in (0, i, i + 1)] for i in range(1, len(C) - 1)], fin)

    def ruban(A, B, fin):                                                 # bande entre deux lignes, de nombres de points différents au besoin
        i = j = 0; F = []; a = [q[1] for q in A]; b = [q[1] for q in B]; na, nb = len(A), len(B)
        while i < na - 1 or j < nb - 1:
            if i < na - 1 and j < nb - 1 and abs(a[i + 1] - b[j + 1]) < .03: F.append((i, i + 1, na + j + 1, na + j)); i += 1; j += 1
            elif j >= nb - 1 or (i < na - 1 and a[i + 1] <= b[j + 1]): F.append((i, i + 1, na + j)); i += 1
            else: F.append((i, na + j + 1, na + j)); j += 1
        C = A + B; p.ajoute(C, F, [[plat(C[k]) for k in f] for f in F], fin)

    def crete(i):
        """Hauteurs des points de l'arête i : d'un seul tenant, ou en deux morceaux de part et d'autre du trou de la diode."""
        a, b = bas(X[i]), pied(X[i]); return [entre(a, -T4[i - 4], 2), entre(T4[i - 4], b, 1)] if 4 <= i <= 7 else [entre(a, b, 2)]

    def cannelure(i, g, r, dessous, dessus):
        """Entre les arêtes i et i+1 ; g, r : hauteurs à gauche et à droite. dessous : True si elle finit sur le bord du bas, False si elle part du trou ; dessus : pointe, ou bord du trou."""
        x0, x1 = X[i], X[i + 1]; xc = (x0 + x1) / 2; eb, eh = e if dessous else .002, .012 if dessus else .002; G = [P(x0, y) for y in g]; D = [P(x1, y) for y in r]; q = [g[0] + eb] + g[1:-1] + [g[-1] - eh]; u = [r[0] + eb] + r[1:-1] + [r[-1] - eh]
        g_, d_ = [P(x0 + s, y, d) for y in q], [P(x1 - s, y, d) for y in u]; m = max(len(q), len(u)) - 1; yc = haut(xc); c0 = (q[0] + u[0]) / 2; c1 = (q[-1] + u[-1]) / 2; C = [P(xc, y, .45 * d) for y in entre(c0, c1, min(m, 2))]
        ruban(G, g_, vif); ruban(d_, D, vif); ruban(g_, C, gris); ruban(C, d_, gris); face([G[0], g_[0], C[0], d_[0], D[0]], clair)
        if dessus: T = P(xc, yc); face([g_[-1], G[-1], T, C[-1]], vif); face([C[-1], T, D[-1], d_[-1]], vif)          # les deux bords clairs d'une pointe dessinent le « V » que montre la photo
        else: face([D[-1], d_[-1], C[-1], g_[-1], G[-1]], clair)
    for i in range(n):
        a, b = crete(i), crete(i + 1)
        if 4 <= i <= 6: cannelure(i, a[0], b[0], True, False); cannelure(i, a[1], b[1], False, True)
        else: cannelure(i, sum(a, []), sum(b, []), True, True)
    # dents claires au-dessus des pointes ; limite haute : le disque, rogné par l'hexagone
    c = disque(w); r3 = math.sqrt(3) / 2; A, B, m1 = (w * .5 + c * r3, w * r3 - c * .5), (w * .5 - c * r3, w * r3 + c * .5), (R * r3, R * .5); C = [P(*q) for i in range(n) for q in ((X[i], pied(X[i])), ((X[i] + X[i + 1]) / 2, haut((X[i] + X[i + 1]) / 2)))]
    C += [P(w, pied(w))] + [P(*q) for q in ((w, c), m1, A, B, (0, R), (-B[0], B[1]), (-A[0], A[1]), (-m1[0], m1[1]), (-w, c))]; T = tessellate_polygon([[Vector((q[0], q[1], 0)) for q in C]]); p.ajoute(C, T, [[plat(C[j]) for j in q] for q in T], clair)
    # coins de l'hexagone hors du disque : matière lisse, de la couleur de la platine ; bord abattu des deux côtés du bas ; flancs
    zh = S(0, R); zr = S(0, R) - .018; h = lambda x, y: (x, y, zh); r = lambda x, y: (x, y, zr); face([h(0, Rc), h(*B), P(0, R), h(-B[0], B[1])], PLATINE); face([r(0, -Rc), P(X[5], bas(X[5])), P(X[6], bas(X[6]))], vif); flanc = lambda o: (lambda q: (20 + o + (q[0] + q[1]) * .7, q[2]))
    for g, L in ((1, X[6:-1]), (-1, X[5:0:-1])):
        x1 = L[-1]; face([h(g * w, Rc / 2)] + [P(g * q[0], q[1]) for q in ((w, c), m1, A)], PLATINE); face([r(g * w, -Rc / 2), P(g * w, bas(w)), P(x1, bas(x1)), r(x1, -bord(x1))], PLATINE)
        face([r(0, -Rc)] + [P(x, bas(x)) for x in L] + [r(x1, -bord(x1))], vif); face([(0, -Rc, zb), r(0, -Rc), r(x1, -bord(x1)), r(g * w, -Rc / 2), (g * w, -Rc / 2, zb)], clair, flanc(0))
        cw = crete(n if g > 0 else 0)[0]; face([(g * w, Rc / 2, zb), h(g * w, Rc / 2), P(g * w, c)] + [P(g * w, y) for y in cw[::-1]] + [r(g * w, -Rc / 2), (g * w, -Rc / 2, zb)], PLATINE, flanc(3)); face([(0, Rc, zb), (g * w, Rc / 2, zb), h(g * w, Rc / 2), P(g * A[0], A[1]), P(g * B[0], B[1]), h(0, Rc)], PLATINE, flanc(6))
    face([(Rc * math.sin(math.radians(60 * i)), Rc * math.cos(math.radians(60 * i)), zb) for i in range(6)], PLATINE, lambda q: (30 + q[0], q[1]))
    # puits de la diode : paroi à huit pans cachée sous une bague au bord poli, fond clair, embase noire, puce jaune de 2,3 mm ; le fond reste juste au-dessus de la platine
    O = [(X[j], g * T4[j - 4]) for g, J in ((1, (7, 6, 5, 4)), (-1, (4, 5, 6, 7))) for j in J]; zp = Z_FOND + .003; face([(*q, zp) for q in O], vif)
    for j in range(8):
        a, b = O[j], O[(j + 1) % 8]; face([P(*a), P(*b), (*b, zp), (*a, zp)], gris, lambda q: (40 + q[0] + q[1], q[2]))
    p = p + revolution([(zp - .004, .110), (Z_OPT - .006, .108), (Z_OPT + .006, .116), (Z_OPT + .006, .132), (Z_OPT - .004, .148), (Z_OPT - .034, .160)], 16, clair, ferme=True, seuil=80, fins=[gris, vif, vif, vif, clair, clair])
    return p + extrusion(cercle(0, 0, .076, 12), zp - .006, zp + .003, fin=sombre) + boite((-.045, .045), (-.042, .042), (zp - .005, Z_DIODE), fin="phare_diode")


def optiques():
    return somme([optique().T(tra(*vise(x, y, Z_DIODE), 0)) for x, y in OPTIQUES])


def platine():
    """Platine grise des optiques : un seul volume fermé, avec ses quatre puits de vis borgnes, évasés vers l'avant, et le rebord qui porte la glace ; puis les quatre vis."""
    n = TOUR; f = PLATINE; R0 = 1.893; m = 18; ronds = [cercle(*vise(x, y, Z_FOND), R_LAMAGE_BAS if y < 0 else R_LAMAGE, m) for x, y in LAMAGES]; e = extrusion(cercle(0, 0, R0, n), 0, 1, ronds, f); g = [i for i, a in enumerate(e.f) if all(x < n + 4 * m for x in a)]
    p = Piece(); v = e.v.copy(); v[:, 2] = Z_FOND; p.v = v; p.f = [e.f[i] for i in g]; p.uv = [e.uv[i] for i in g]; p.m = [f] * len(g); p = propre(p)
    p = p + revolution([(Z_FOND, R0), (.040, 1.905), (.042, 1.926), (-.395, 1.930), (-.395, 0)], n, f, fins=[f] * 3 + ["phare_corps"])
    for (x, y), q in zip(LAMAGES, ronds):                # puits : bord à R 0,25, fond à R 0,12, paroi un peu creuse
        zm, zb, o, ft = (-.139, Z_LAMAGE_BAS, 20, "phare_lettres") if y < 0 else (-.170, Z_LAMAGE, 0, "phare_puits"); r = (.25, .39, .59) if y > 0 else (.24, .33, .47); s = o + 60; t = o + 70      # en bas : paroi gris clair [P], îlots à part dans l'atlas
        o = np.array(vise(x, y, Z_FOND)); V = [(*(o + (np.array(a) - o) * k), z) for k, z in ((1, Z_FOND), (.80, zm), (.50, zb)) for a in q]; u = [2 * math.pi * i / m for i in range(m + 1)]
        for j in (0, 1):
            p.ajoute(V, [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for i in range(m)], [[(s + r[a] * math.cos(u[i + b]), r[a] * math.sin(u[i + b])) for a, b in ((j, 0), (j, 1), (j + 1, 1), (j + 1, 0))] for i in range(m)], ft)
        p.ajoute(V[2 * m:], [tuple(range(m))], [[(t + .125 * math.cos(u[i]), .125 * math.sin(u[i])) for i in range(m)]], ft)
    # tête de vis : couronne plate et claire, empreinte creuse et sombre
    v = revolution([(-.022, 0), (-.022, .092), (.036, .094), (.040, .062), (.012, .054), (.012, 0)], 12, "inox_poli", seuil=50, fins=["visserie"] * 2 + ["inox_poli", "acier_phosphate", "acier_nu"])
    p = p + somme([v.T(tra(*vise(x, y, Z_LAMAGE + .04), Z_LAMAGE)) for x, y in ((-.455, 1.300), (.482, 1.294))])
    v = revolution([(-.022, 0), (-.022, .104), (.036, .106), (.041, .072), (.018, .062), (.018, 0)], 14, "train_blanc", seuil=50, fins=["train_blanc"] * 3 + ["visserie"] * 2)      # en bas, têtes de goujon blanches, un peu plus larges ; elles touchent le haut des lettres [P]
    return p + somme([v.T(tra(*vise(x, y, Z_LAMAGE_BAS + .04), Z_LAMAGE_BAS)) for x, y in ((-.432, -1.410), (.478, -1.408))])


def lettres(contours, z0, z1, fin):
    return somme([extrusion(c[0], z0, z1, c[1:], fin) for c in contours])


# « WAT » : trois lettres larges accolées, relevées sommet par sommet [P]
WAT = [[[(-.700, .203), (-.500, -.176), (-.432, -.176), (-.347, .045), (-.215, -.176), (-.142, -.176), (.030, .203), (-.082, .203), (-.186, -.012), (-.283, .203), (-.397, .203), (-.474, -.010), (-.586, .203)]],
       [[(.047, .203), (.140, .203), (.304, -.176), (.205, -.176), (.166, -.082), (.050, -.082), (.010, -.176), (-.124, -.176)]],
       [[(.152, .203), (.600, .203), (.586, .127), (.420, .126), (.420, -.176), (.330, -.176), (.330, .126), (.184, .127)]]]
# « FLYWAT.COM » : caractères bâtons tracés dans une case de 0,125 in de haut, largeur en dernier ; angle = position sur l'arc, depuis le bas [P]
_H, _t = .125, .021
_O = lambda rx, ry, a0=0, a1=360, n=12: [(rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (abs(a1 - a0) < 359))]
ALPHABET = {"F": ([[(0, 0), (_t, 0), (_t, .052), (.072, .052), (.072, .073), (_t, .073), (_t, _H - _t), (.085, _H - _t), (.085, _H), (0, _H)]], .085),
            "L": ([[(0, 0), (.080, 0), (.080, _t), (_t, _t), (_t, _H), (0, _H)]], .080),
            "Y": ([[(.0355, 0), (.0565, 0), (.0565, .052), (.092, _H), (.068, _H), (.046, .073), (.024, _H), (0, _H), (.0355, .052)]], .092),
            "W": ([[(.022, 0), (.045, 0), (.0625, .078), (.080, 0), (.103, 0), (.125, _H), (.103, _H), (.0905, .047), (.0735, .117), (.0515, .117), (.0345, .047), (.022, _H), (0, _H)]], .125),
            "A": ([[(0, 0), (.022, 0), (.0315, .030), (.0765, .030), (.086, 0), (.108, 0), (.065, _H), (.043, _H)], [(.038, .050), (.070, .050), (.054, .098)]], .108),
            "T": ([[(.0355, 0), (.0565, 0), (.0565, _H - _t - .0006), (.092, _H - _t), (.092, _H), (0, _H), (0, _H - _t), (.0355, _H - _t - .0006)]], .092),
            ".": ([[(0, 0), (.022, 0), (.022, .022), (0, .022)]], .022),
            "C": ([[(x + .049, y + _H / 2) for x, y in _O(.049, _H / 2, 48, 312, 8) + _O(.049 - _t, _H / 2 - _t, 312, 48, 8)]], .092),
            "O": ([[(x + .052, y + _H / 2) for x, y in _O(.052, _H / 2)], [(x + .052, y + _H / 2) for x, y in _O(.052 - _t, _H / 2 - _t)]], .104),
            "M": ([[(0, 0), (_t, 0), (_t, .084), (.053, .012), (.072, .012), (.104, .084), (.104, 0), (.125, 0), (.125, _H), (.098, _H), (.0625, .044), (.027, _H), (0, _H)]], .125)}
TEXTE = (("F", -17.36), ("L", -13.5), ("Y", -9.1), ("W", -4.64), ("A", 0.0), ("T", 3.97), (".", 6.9), ("C", 9.4), ("O", 13.8), ("M", 18.8))
R_TEXTE, C_TEXTE = 1.726, (-.029, .017)            # [P] ligne de base en arc, presque concentrique à la glace


def marquage():
    """Logo « WAT » en léger relief sur la platine, « FLYWAT.COM » imprimé sous la glace."""
    z = Z_FOND + .003; p = lettres([[[vise(x, y, z) for x, y in c] for c in l] for l in WAT], Z_FOND - .023, z, "phare_lettres")
    for l, a in TEXTE:
        C, w = ALPHABET[l]; t = math.radians(a); r, u = np.array([math.cos(t), math.sin(t)]), np.array([-math.sin(t), math.cos(t)]); o = np.array(C_TEXTE) - R_TEXTE * u
        p = p + lettres([[[vise(*(o + (x - w / 2) * r + y * u), .036) for x, y in c] for c in C]], .034, .041, "mastic_noir")
    return p


def glace():
    """Glace mince : face avant plate jusqu'à R 1,79, puis bord abattu ; disque fermé de 0,06 in."""
    return revolution([(.055, 0), (.055, 1.924), (.074, R_GLACE), (.101, 1.870), (.115, 1.790), (.115, 0)], TOUR, "phare_glace", seuil=60)


def joint():
    """Double anneau de caoutchouc à nervures, entre la glace et la lèvre du collier."""
    return revolution([(-.330, 1.946), (-.040, 1.946), (-.016, 1.978), (-.036, 2.022), (-.082, 2.037), (-.048, 2.052), (-.051, 2.076), (-.090, 2.096), (-.047, 2.122), (-.062, 2.170), (-.102, 2.198), (-.098, 2.343), (-.330, 2.343)], TOUR, "caoutchouc_noir", ferme=True, seuil=60)


# ------------------------------------------------------------------ collier fendu et ses pattes
FENTE = (-.034, .163)                              # [P] milieu et demi-largeur de la fente du bas, dans MC
BANDE = .580                                       # [P] largeur visible de la bande du collier, d'après son bord arrière
VIS_Y, VIS_Z = -2.650, -.230                       # [P] vis de serrage : hauteur ; profondeur au milieu des pattes
PATTES = ((-.2265, -2.842), (.1575, -2.826))       # [P] milieu de tôle et bas de chaque patte


def collier_phare():
    R = R_COLLIER; e = .045; a = [math.degrees(math.atan2(s * FENTE[1] + FENTE[0], 2.36)) for s in (-1, 1)]
    p = secteur([(-e, R_LEVRE), (-.002, R_LEVRE + .010), (-.002, R - .058), (-.020, R - .016), (-.056, R), (-BANDE + .022, R), (-BANDE, R - .020), (-BANDE, R - .085), (-BANDE + e, R - .085), (-BANDE + e, R - e), (-e, R - e)], 270 + a[1], 630 + a[0], TOUR, "train_blanc")
    for s, (x, y) in zip((-1, 1), PATTES):
        z0, z1 = VIS_Z - .175, VIS_Z + .175; yb = -math.sqrt((R - .024) ** 2 - x * x); p = p + tole([(x, yb), (x, y + .075), (x, y + .025), (x, y)], e, [z0, z0, z0 + .022, z0 + .070], [z1, z1, z1 - .022, z1 - .070], "train_blanc", .010)
        xo = x + s * e / 2; r = .062; q = [(xo - s * .004, -2.375), (xo - s * .004, -2.375 - .012 - r)] + [(xo + s * r * (1 - math.cos(t)), -2.381 - r * (1 - math.sin(t))) for t in np.radians((0, 30, 60, 90))]; q[-1] = (q[-1][0], -math.sqrt((R - .002) ** 2 - q[-1][0] ** 2)); q.append((q[-1][0], -math.sqrt((R - .03) ** 2 - q[-1][0] ** 2)))
        p = p + bloc(q, z0 + .012, z1 - .012, .004, "train_blanc", bas=.004)
    return p


# ------------------------------------------------------------------ berceau : anneau arrière, selle et deux équerres posées sur le bras
Y_BRAS, EP_BRAS, FACE = -2.561, .262, 2.92         # [P] dessus du bras dans MC, épaisseur du bras ; [P] face avant du support : Z de la jambe, au ras de la nervure
EP_TOLE = .073
Z_G, Z_D = (-1.680, -1.040), (-1.835, -1.170)      # [P] largeur des deux équerres, le long de l'axe du phare
PIED = Y_BRAS + .011 + EP_TOLE / 2                 # ligne moyenne des pieds
EP_LAME = .058; Y_LAME = PIED + EP_TOLE / 2 + .020  # [P] lame pliée en L, serrée sous la tête du boulon vertical : épaisseur, et dessous de sa branche basse


def berceau():
    f = "train_blanc"; p = revolution([(-.645, 2.268), (-.645, 2.325), (-.365, 2.325), (-.365, 2.268)], 40, f, ferme=True)      # anneau, vu dans la fente du collier [P]
    s = [(-.600, 2.300), (-.648, 2.300), (-.690, 2.200), (-.780, 2.075), (-1.690, 2.040), (-1.690, 1.985), (-.760, 2.020), (-.660, 2.130)]
    p = p + secteur(s, 248, 262.5, 2, f) + secteur(s, 276, 289, 2, f)      # selles des deux équerres, cachées derrière le collier [E] ; rien entre elles : sous la fente, l'anneau se détache en clair sur le boîtier sombre [P]
    g = [(-.692, -1.925)] + arc(-.932, PIED + .240, .240, 0, -90, 7) + [(-1.060, PIED), (-1.255, PIED), (-1.300, PIED)]; d = [(.592, -1.935)] + arc(.405, PIED + .187, .187, 0, -90, 7) + [(-.560, PIED)]; n = len(g)
    p = p + tole(g, EP_TOLE, [Z_G[0]] * (n - 3) + [-1.53, -1.48, -1.42], [Z_G[1]] * (n - 1) + [Z_G[1] - .03], f) + tole(d, EP_TOLE, *Z_D, f)
    yl = Y_LAME + EP_LAME / 2; l = [(-.6305, -1.940)] + arc(-.5455, yl + .085, .085, 180, 270, 4) + [(.443, yl)]          # la lame monte contre l'équerre gauche et finit à droite, coupée d'équerre [P]
    return p + tole(l, EP_LAME, [-1.690] * 5 + [-1.800] * 2, -1.215, f)


# ------------------------------------------------------------------ support : équerre taillée dans une plaque, face avant au ras de la nervure
N_ = K.NERVURE_PHARE; PENTE_S = float(MC[2, 1] / MC[1, 1]); PROF = .78              # pente du bras et profondeur du bras, suivant Z [P]
MS = np.eye(4); MS[1, 2] = -PENTE_S; MS[2, 3] = FACE
X_P = (N_["x"][1] + .004, .457)                    # plaque verticale : serrée contre le flanc gauche de la nervure, un simple trait entre les deux [P] ; face intérieure lue à X 0,44
_q = MC @ np.array([0, Y_BRAS, 0, 1]); Y_ARETE = float(_q[1] + (_q[2] - FACE) * PENTE_S)         # dessus du bras au droit de la face avant
BOULON_Z = -1.530                                  # [P] boulon vertical, dans MC : au milieu du bras, sur l'axe du phare


def support():
    yb = min(16.271, N_["trous_y"][1] - PENTE_S * (FACE - N_["trous_z"]) - .225); yt = max(18.40, N_["trous_y"][0] - PENTE_S * (FACE - N_["trous_z"]) + .26); a, b = X_P; h = Y_ARETE; e = EP_BRAS / .9725; x = 2.311
    c = [tuple(q) for q in adouci([(a, yb), (b, yb), (b, h - e), (x, h - e), (x, h), (b, h), (b, yt), (a, yt)], [.05, .05, .075, .05, .05, .075, .12, .05], 30)]
    for y, g, u in ((h, .0008, (.90, .81)), (h - e, -.0008, (.81, .90))):                # deux points de plus sur le dessus et le dessous du bras : la profondeur change entre la plaque et lui
        j = [j for j, q in enumerate(c) if abs(q[1] - y) < 1e-6 and q[0] > b + .01][0] + 1; c[j:j] = [(u[0], y + g), (u[1], y + g)]
    p = bloc(c, -PROF, 0, .018, "train_blanc", bas=.018); m = (p.v[:, 2] < -PROF + .03) & (p.v[:, 0] < .85); p.v[m, 2] += PROF - .56; p = p.T(MS)                       # la plaque est moins profonde que le bras : elle passe devant la jupe
    g = [(1.829, 16.846), (1.920, 16.846), (1.912, 16.905), (1.893, 16.955), (1.874, 16.985), (1.856, 16.952), (1.836, 16.900)]                                             # coulure de peinture rouge au-dessus de l'écrou [P]
    return p + extrusion(g, FACE - .025, FACE + .009, fin="rouge_vif")


# ------------------------------------------------------------------ boulonnerie
def boulons():
    jaune, sombre, gris, poli = "cadmium_jaune", "acier_phosphate", "visserie", "inox_poli"; p = Piece(); face = lambda x, s, y, z: repere((x, y, z), (s, 0, 0), (0, 0, 1))
    # deux boulons transversaux M5 : tête et rondelles à gauche, grande rondelle, écrou noirci et bout fileté à droite, touches de peinture rouge
    for y in N_["trous_y"]:
        z = N_["trous_z"]; l = N_["x"][0] - X_P[1] - .21
        p = p + (revolution([(.010, 0), (.010, .188), (.029, .195), (.032, .178), (.035, .195), (.052, .188), (.052, 0)], 10, jaune, seuil=20) + six(.315, .118, jaune, .050) + revolution([(l, 0), (l, .095), (.07, .095), (.07, 0)], 8, sombre)).T(face(X_P[1], 1, y, z))
        q = revolution([(.010, 0), (.010, .295), (.020, .309), (.042, .309), (.052, .295), (.052, 0)], 13, jaune, seuil=20) + revolution([(.045, 0), (.045, .170), (.066, .170), (.078, .150), (.078, 0)], 8, sombre, seuil=30) + six(.236, .152, sombre, .072) + filets(.216, .362, .088, .050, sombre, 8)
        q = q + secteur([(.004, .290), (.004, .3145), (.058, .3145), (.058, .160), (.046, .160), (.046, .290)], -5, 17, 2, "rouge_vif") + secteur([(.284, .068), (.284, .093), (.349, .093), (.349, .068)], -34, 29, 2, "rouge_vif")
        q = q + extrusion([(.112, -.046), (.150, -.057), (.215, -.058), (.215, .052), (.172, .056), (.152, .030), (.112, .040)], -.006, .005, fin="rouge_vif").T(repere((.118, 0, 0), (1, 0, 0), (0, 0, 1)))
        p = p + q.T(face(N_["x"][0], -1, y, z))
    # vis de serrage du collier : acier aux filets brunis, tête bombée cruciforme à gauche de l'avion, écrou carré peint, filets apparents ; seule sa rondelle à dents est dorée [P]
    xg, xd = PATTES[0][0] - .0225, PATTES[1][0] + .0225; p = p + (tige(-xd - .02, .50, .054, 6, "acier_chaud") + filets(-xd + .040, -xg - .040, .069, .055, "acier_chaud", 6, .015) + filets(.368, .553, .069, .055, "acier_chaud", 6, .015)).T(MC @ face(0, -1, VIS_Y, VIS_Z))
    t = revolution([(.004, 0), (.004, .134), (.040, .134), (.078, .108), (.100, .062), (.106, 0)], 12, gris, seuil=60) + boite((-.060, .060), (-.013, .013), (.070, .1075), fin=sombre) + boite((-.013, .013), (-.060, .060), (.070, .1078), fin=sombre)
    p = p + t.T(MC @ face(xd, 1, VIS_Y, VIS_Z)); ec = MC @ face(xg, -1, VIS_Y + .012, VIS_Z) @ rot("Z", 4)
    p = p + extrusion([polaire(.160 if i % 2 else .128, 360 * i / 24) for i in range(24)], .003, .021, [cercle(0, 0, .062, 6)], jaune).T(ec) + bloc(rect(.300, .285, .02, pas=90), .025, .131, .014, "train_blanc", bas=.014).T(ec)
    # boulon vertical : tête ronde plate sur la lame, écrou frein sous le bras, trait de peinture rouge
    y1 = Y_BRAS - EP_BRAS; y2 = Y_LAME + EP_LAME; B = MC @ repere((0, y1, BOULON_Z), (0, -1, 0), (0, 0, 1))
    p = p + revolution([(0, 0), (0, .17), (.012, .20), (.060, .20), (.076, .17), (.076, 0)], 12, gris, seuil=30).T(MC @ repere((0, y2 + .010, BOULON_Z), (0, 1, 0), (0, 0, 1))) + revolution([(y1 - y2 - .03, 0), (y1 - y2 - .03, .122), (.03, .122), (.03, 0)], 8, gris).T(B)
    q = six(.4375, .232, poli, .010, deux_faces=True) + revolution([(.222, 0), (.222, .205), (.262, .205), (.300, .186), (.318, .160), (.318, .128), (.285, .122), (.285, 0)], 12, poli, seuil=40, fins=[poli] * 5 + ["teflon"] * 2) + filets(.24, .345, .118, .040, sombre, 8, .014)
    q = q.T(rot("Z", 21)) + extrusion([(.028, .040), (.058, .020), (.098, .024), (.114, .062), (.104, .128), (.108, .200), (.080, .222), (.052, .200), (.046, .120)], .205, .2235, fin="rouge_vif").T(rot("Z", -9) @ repere((0, 0, 0), (1, 0, 0), (0, 1, 0)))
    p = p + q.T(B)
    # rivet du pied gauche : tête épaisse sur le pied, bout creux refoulé de travers sous le bras [P]
    x, z = -1.040, -1.305; p = p + revolution([(0, 0), (0, .126), (.045, .120), (.064, .086), (.074, .036), (.074, 0)], 12, "train_blanc", seuil=40).T(MC @ repere((x, PIED + EP_TOLE / 2 - .015, z), (0, 1, 0), (0, 0, 1)))
    return p + revolution([(-.045, 0), (-.045, .084), (.102, .092), (.114, .084), (.114, .050), (.080, .044), (.080, 0)], 12, "train_blanc", seuil=40).T(MC @ repere((x, y1, z), (-.36, -.933, 0), (0, 0, 1)))


# ------------------------------------------------------------------ boîtier : arrière jamais photographié [E]
PROFIL = [(-.930, 1.900), (-1.150, 1.885), (-1.320, 1.835), (-1.480, 1.710), (-1.620, 1.530), (-1.740, 1.270), (-1.830, .930), (-1.885, .520), (-1.905, 0)]       # enveloppe des ailettes : passe la nervure, le support et l'oreille gauche


def corps():
    f = "phare_corps"; p = revolution([(-.405, 0), (-.405, 2.240), (-.418, 2.255), (-.505, 2.255), (-.522, 1.965), (-.560, 1.925), (-.960, 1.920), (-1.130, 1.720), (-1.290, 1.380), (-1.400, .900), (-1.440, .400), (-1.440, 0)], 36, f, seuil=30)
    for i in range(-6, 7):
        x = .270 * i; q = [(z, math.sqrt(r * r - x * x)) for z, r in PROFIL if r > abs(x) + .03]; zf = float(np.interp(-abs(x), [-r for z, r in PROFIL], [z for z, r in PROFIL])); c = [(-.900, q[0][1])] + q + [(zf, .10)]; c = c + [(z, -y) for z, y in reversed(c)]
        p = p + extrusion([(y, z) for z, y in c], -.034, .034, fin=f).T(repere((x, 0, 0), (1, 0, 0), (0, 1, 0)))
    p = p + revolution([(-1.40, 0), (-1.40, .42), (-1.985, .42), (-2.010, .395), (-2.010, 0)], 20, f, seuil=30)                                                                       # bossage du passage de câble
    p = p + (six(.62, .150, "gris_boitier", .006) + revolution([(.140, 0), (.140, .285), (.190, .285), (.330, .250), (.390, .185), (.390, .125), (.370, 0)], 16, "gaine_noire", seuil=40)).T(repere((0, 0, -2.004), (0, 0, -1), (1, 0, 0)))
    return p.T(rot("Z", ROULIS))


# ------------------------------------------------------------------ fils : du presse-étoupe à la jambe, puis le long du fût jusqu'au bras creux [E]
R_GAINE, ANGLE_FILS = .082, ((21.15, 22.30, 23.90, 24.50), (27.0, 27.0, 34.0, 34.0))      # la gaine monte sur l'arrière gauche du fût : hauteur, angle derrière la gauche. Cachée de face, elle contourne l'étiquette collée derrière le fût
CORDON = (24.10, 24.52, .055)                      # cordon de mastic crème du module corps, que la gaine enjambe : bas, haut, écart de la gaine à cet endroit
PASSE_FIL = (2.50, 26.93, .10)                     # entrée dans le dos du bras gauche, creux jusqu'au tourillon


def fils():
    v3 = lambda *q: np.array(q, float); s = (MC @ np.array([0, 0, -2.36, 1]))[:3]; r0 = K.R_CORPS + R_GAINE + .012; A = lambda y: float(np.interp(y, *ANGLE_FILS)); X = np.array(PASSE_FIL)
    fut = lambda t, y, e=0.0: v3((r0 + e) * math.cos(math.radians(t)), y, -(r0 + e) * math.sin(math.radians(t)))
    Q = souple([s, s - .20 * AXE, s - .42 * AXE + v3(.03, .01, 0), v3(2.26, 19.98, 1.58), v3(2.38, 19.88, 1.22), v3(2.44, 19.75, .78), v3(2.37, 19.76, .27), v3(2.18, 19.92, -.23), fut(18, 20.20, .06), fut(24, 20.62), *(fut(A(y), y, e) for y, e in ((21.15, 0), (22.00, 0), (22.90, 0), (CORDON[0] - .42, .012), (CORDON[0] - .02, CORDON[2]), (CORDON[1] + .02, CORDON[2]))),
                v3(1.70, 25.02, -1.02), v3(1.88, 25.72, -.86), v3(2.20, 26.38, -.56), X + (-.06, -.13, -.30), X + (0, 0, .12)], .24); k = int(np.argmin(np.linalg.norm(Q - v3(2.12, 20.0, -.36), axis=1)))
    # deux fils blancs côte à côte jusqu'à la gaine, puis la gaine noire et son manchon rétréci
    W = Q[:k + 2]; o = np.cross(np.gradient(W, axis=0), v3(0, 1, 0)); o /= np.linalg.norm(o, axis=1)[:, None]; t = norme(Q[k + 1] - Q[k])
    p = somme([balaye(allege(W + g * .050 * o, 6.0, 1.0), .046, 6, "cable_blanc") for g in (-1, 1)]) + balaye(allege(Q[k:], 4.6, 2.2), R_GAINE, 8, "gaine_noire") + balaye(np.array([Q[k] - .10 * t, Q[k] + .20 * t]), .108, 8, "gaine_noire")

    def pont(y, l, e, fin):                         # frette qui passe par-dessus la gaine, sur son embase collée au fût
        a = math.radians(A(y)); u = v3(math.cos(a), 0, -math.sin(a)); h = 2 * R_GAINE + .022; q = bloc(rect(.42, .46, .05, pas=45), -.030, .010, .008, "teflon")
        return (q + tole([(-.170, -.02), (-.145, .05), (-.112, h - .045), (-.055, h), (.055, h), (.112, h - .045), (.145, .05), (.170, -.02)], e, -l / 2, l / 2, fin, .006).T(repere((0, 0, 0), (1, 0, 0), (0, 1, 0)))).T(repere(K.R_CORPS * u + (0, y, 0), u, (0, 1, 0)))
    p = p + pont(21.35, .10, .028, "gaine_noire") + pont(23.15, .10, .028, "gaine_noire")
    p = p + revolution([(.03, 0), (.03, .20), (-.045, .20), (-.085, .165), (-.085, 0)], 14, "caoutchouc_noir", seuil=40).T(repere(X, (0, 0, 1), (1, 0, 0)))
    # fil de masse, devant la patte droite du berceau [P] : gaine blanche puis brin brun
    m = np.array([(MC @ np.array([*q, 1]))[:3] for q in ((.515, -1.930, -1.55), (.496, -2.060, -1.55), (.490, -2.140, -1.55), (.475, -2.190, -1.55), (.471, -2.300, -1.55), (.468, PIED + EP_TOLE / 2 + .008, -1.55))])
    return p + balaye(m[:4], [.0205, .0205, .0205, .0125], 6, "cable_blanc") + balaye(np.vstack([m[3] + .3 * (m[2] - m[3]), m[3:]]), .0098, 5, "ruban_brun")


# ------------------------------------------------------------------ liste
def pieces():
    C, L, T = K.T2H @ MC, K.T2H @ ML, K.T2H; n = np.array(K.dt(*AXE)); av = lambda d, *q: tuple(float(v) for v in d * n + np.array(q if q else (0, 0, 0)))
    return [
        dict(p=corps().T(C), nom="PHARE_CORPS", os_="JAMBE", libelle="Boîtier du phare : aluminium anodisé noir, ailettes arrière qui refroidissent les diodes", ref="[E] arrière et profondeur jamais vus en photo ; diamètre et position [P]", eclate=av(1.5), densite=.8),
        dict(p=platine().T(L), nom="PHARE_PLATINE", os_="JAMBE", libelle="Platine du phare, avec ses quatre vis au fond de leurs puits", ref="[P]", eclate=av(4.5), densite=1.3),
        dict(p=optiques().T(L), nom="PHARE_OPTIQUES", os_="JAMBE", libelle="Huit optiques à diodes en trois rangées, qui étalent la lumière pour le roulage et l'atterrissage", ref="[P] photo de face d'un TBM 960 de 2024", eclate=av(6.5), densite=4.0),
        dict(p=marquage().T(L), nom="PHARE_MARQUAGE", os_="JAMBE", libelle="Marque du fabricant du phare, Whelen Aerospace Technologies", ref="[P]", eclate=av(8.0), densite=1.4, niv=1),
        dict(p=glace().T(L), nom="PHARE_GLACE", os_="JAMBE", libelle="Glace qui protège les optiques du phare", ref="[P] contour ; [E] épaisseur", eclate=av(10.5)),
        dict(p=joint().T(C), nom="PHARE_JOINT", os_="JAMBE", libelle="Joint de caoutchouc nervuré qui serre le phare dans son collier et amortit les vibrations", ref="[P]", eclate=av(13.0)),
        dict(p=collier_phare().T(C), nom="PHARE_COLLIER", os_="JAMBE", libelle="Collier fendu qui maintient le phare dans son berceau, serré en bas par une vis", ref="[P]", eclate=av(16.5), densite=1.2),
        dict(p=berceau().T(C), nom="PHARE_BERCEAU", os_="JAMBE", libelle="Berceau du phare : anneau arrière, deux équerres et une lame pliées, serrées sur le bras du support", ref="[P] équerres, lame et anneau ; [E] selle cachée derrière le collier", eclate=av(0.0, 1.5, -.6, 0)),
        dict(p=support().T(T), nom="PHARE_SUPPORT", os_="JAMBE", libelle="Équerre boulonnée sur la nervure de la jambe : elle porte le phare", ref="[P]", eclate=(2.5, -4.0, 0.0), densite=1.1),
        dict(p=boulons().T(T), nom="PHARE_BOULONS", os_="JAMBE", libelle="Boulons du support, vis du collier et écrou frein repéré à la peinture rouge", ref="[P]", eclate=(4.5, -6.5, 1.0), densite=1.3, niv=1),
        dict(p=fils().T(T), nom="PHARE_FILS", os_="JAMBE", libelle="Fils d'alimentation du phare : ils longent la jambe sous gaine et entrent dans le bras creux de l'articulation", ref="[E] trajet non visible sur les photos ; fil de masse [P]", eclate=(5.0, 0.0, -2.5), niv=1),
    ]


DECORS = []                                        # les deux textes sont en vraie matière (PHARE_MARQUAGE) : une étiquette, opaque et rectangulaire, aurait masqué les puits de vis que « FLYWAT.COM » chevauche
