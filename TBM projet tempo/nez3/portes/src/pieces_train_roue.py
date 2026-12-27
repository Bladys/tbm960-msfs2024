# -*- coding: utf-8 -*-
"""Roue du train avant du TBM 960 : jante Cleveland en deux moities, pneu Goodyear Flight Eagle 5.00-5 a 10 plis, boulons, valve, roulements, inscriptions.

Repere de la roue : origine au centre, Z local = X de la jambe (vers la gauche de l'avion), X local = vers le haut le long de la jambe, Y local = vers l'avant.
Repere d'une face (p, q, s) : s vers l'exterieur de la roue. Face gauche = repere de la roue ; face droite = le meme, tourne de 180 deg autour de X local.
Dans les deux cas un observateur place devant la face voit p vers le haut et q vers sa gauche ; un angle horaire phi (0 = haut) correspond a l'angle local t = -phi.

Sources : [P] profil du pneu releve sur le TBM 960 de 2024 vu de face (recalage de la roue seule, 1 px d'ecart) ; [V] video du TBM 960, face gauche : place des inscriptions,
des events et des barbes ; [P] TBM 850 N842MA : forme des lettres du flanc ; [C] jante 40-262 de TBM 700 photographiee (profil, faces, interieur, boulons, valve, masses) ;
[D] eclate du fabricant ; [O] cotes du pneu et de la jante, cotes_train.py."""
import math
import numpy as np
import bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from geo import Piece, somme, revolution, tige, objet, lisse, cercle, polaire, rot, tra, RAD, IN, VERS_BLENDER
from formes import repere, adouci, rect, bloc, balaye, norme
import cotes_train as K
import atlas as AT

ROUE = K.T2H @ repere(K.AXE, (1, 0, 0), (0, 1, 0))
FACE = {1: np.eye(4), -1: rot("X", 180)}                    # repere d'une face -> repere de la roue
JEU = .012                                                  # entre deux pieces posees l'une contre l'autre

# ------------------------------------------------------------------ cotes propres a la roue (pouces)
R_BOULON = 1.83                                             # cercle des boulons, 93 mm [D]
T_BOULONS = (28.0, 148.0, 268.0)                            # angle local des trois boulons, repere de la roue [V]
T_VALVE = 328.0                                             # valve a mi-chemin de deux boulons, demi-jante exterieure [C]
S_VOILE = 1.02                                              # face exterieure du voile, de |X| [C] serrage de 2,125 in de la vis MS21250-04034
S_MOYEU = 1.93                                              # bout du moyeu [C] 1,92 a 1,97 ; [P] N842MA 1,80 a 1,93 ; eclate 1,87
X_FENTE = .19                                               # fente visible entre les deux moities, a gauche du milieu [C] [D]
X_PORTEE = -.08                                             # plan de contact, cache dans l'emboitement [C]
S_POCHE = .66                                               # fond de la poche interieure [C]
NC = 32                                                     # segments des anneaux caches sous le pneu et entre les deux moities
R_FENTE = 2.335                                             # rayon du fut a la fente [C] ; 110 a 113 mm sur l'eclate [D]


# ================================================================== surfaces de revolution a nombre de segments variable
def tournee(P, N, fin, ferme=False, seuil=35.0, repet=1, dec0=0.0, saute=(), uniques=()):
    """Revolution autour de Z du profil P = [(z, r)] ; N : segments de chaque anneau ; fin : une finition ou une par bande.
    Deux anneaux de nombres differents sont raccordes par des triangles. saute : (bande, segment) laisses ouverts."""
    k = len(P); N = [N] * k if isinstance(N, int) else list(N); nb = k if ferme else k - 1; fins = [fin] * nb if isinstance(fin, str) else list(fin); V, idx = [], []
    for (z, r), n in zip(P, N):
        idx.append(len(V)); V += [(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z) for j in range(n)]
    d = [(P[(i + 1) % k][0] - P[i][0], P[(i + 1) % k][1] - P[i][1]) for i in range(nb)]
    typ = ["plat" if abs(b) > 1.5 * abs(a) and min(P[i][1], P[(i + 1) % k][1]) < .72 * max(P[i][1], P[(i + 1) % k][1]) else "cyl" for i, (a, b) in enumerate(d)]
    ilots, cour = [], [0]
    for i in range(1, nb):
        a = math.degrees(abs(math.atan2(d[i - 1][0] * d[i][1] - d[i - 1][1] * d[i][0], d[i - 1][0] * d[i][0] + d[i - 1][1] * d[i][1])))
        if typ[i] == typ[i - 1] and a < seuil and fins[i] == fins[i - 1]: cour.append(i)
        else: ilots.append(cour); cour = [i]
    ilots.append(cour); F, UV, M, dec = [], [], [], dec0; sec = 360.0 / repet
    for il in ilots:
        Rm = max(max(P[i][1], P[(i + 1) % k][1]) for i in il); arc = 0.0; mc = max(1, math.ceil(2 * math.pi * Rm / repet / 10.0)) if typ[il[0]] == "cyl" else 1
        for i in il:
            h = (i + 1) % k; na, nb_ = N[i], N[h]; l = math.hypot(*d[i]); fs = []
            if na == nb_:
                fs = [((0, j), (0, j + 1), (1, j + 1), (1, j)) for j in range(na) if (i, j) not in saute]
            else:
                g = math.gcd(na, nb_); pa, pb = na // g, nb_ // g
                for s in range(g):
                    a = b = 0
                    while a < pa or b < pb:
                        if b >= pb or (a < pa and (a + 1) / pa <= (b + 1) / pb + 1e-9): fs.append(((0, s * pa + a), (0, s * pa + a + 1), (1, s * pb + b))); a += 1
                        else: fs.append(((0, s * pa + a), (1, s * pb + b + 1), (1, s * pb + b))); b += 1
            for f in fs:
                an = [360.0 * j / (nb_ if c else na) for c, j in f]; m = sum(an) / len(an); q = int(m // sec); an = [x - q * sec for x in an]; m -= q * sec; pc = min(int(m // (sec / mc)), mc - 1); part = 500.0 * q if fins[i] in uniques else 0.0      # uniques : finitions dont les tours repetes gardent des UV distinctes
                F.append([idx[h if c else i] + j % (nb_ if c else na) for c, j in f]); M.append(fins[i])
                UV.append([(x * RAD * Rm + dec + part + 60 * pc, arc + (l if c else 0)) if typ[i] == "cyl" else (P[h if c else i][1] * math.cos(x * RAD) + dec + part, P[h if c else i][1] * math.sin(x * RAD)) for x, (c, _) in zip(an, f)])
            arc += l
        dec += 1000.0
    return Piece().ajoute(V, F, UV, M)


def boucle(r, n, p=0.0, q=0.0, t0=0.0):
    """Cercle de n points : memes sommets que l'anneau correspondant de tournee()."""
    return [(p + r * math.cos(2 * math.pi * j / n + t0 * RAD), q + r * math.sin(2 * math.pi * j / n + t0 * RAD)) for j in range(n)]


def plan(boucles, z, fin, dec=0.0):
    """Face plane a trous dans le plan z ; la premiere boucle est le contour."""
    plat = [q for b in boucles for q in b]; F = [t for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in b] for b in boucles]) if abs((plat[t[1]][0] - plat[t[0]][0]) * (plat[t[2]][1] - plat[t[0]][1]) - (plat[t[1]][1] - plat[t[0]][1]) * (plat[t[2]][0] - plat[t[0]][0])) > 1e-9]
    return Piece().ajoute([(x, y, z) for x, y in plat], F, [[(plat[i][0] + dec, plat[i][1]) for i in f] for f in F], fin)


def paroi(A, za, B, zb, fin, dec=0.0):
    """Bande entre deux boucles de meme nombre de points."""
    n = len(A); F, UV = [], []; u = [0.0]
    for i in range(n): u.append(u[-1] + math.dist(A[i], A[(i + 1) % n]))
    l = max(math.hypot(zb - za, math.dist(A[0], B[0])), .01)
    for i in range(n):
        j = (i + 1) % n; F.append((i, j, n + j, n + i)); UV.append([(dec + u[i], 0), (dec + u[i + 1], 0), (dec + u[i + 1], l), (dec + u[i], l)])
    return Piece().ajoute([(x, y, za) for x, y in A] + [(x, y, zb) for x, y in B], F, UV, fin)


# ================================================================== profils (demi-sections : |X|, rayon)
GORGE = [((S_VOILE, 2.02), 48), ((1.068, 2.128), 48), ((1.185, 2.18), 48), ((1.858, 2.262), 48), ((1.918, 2.335), 48)]                                                            # conge du voile, paroi en depouille, epaulement [C]
LEVRE = [((2.135, 2.94), 96), ((2.18, 3.02), 96), ((K.JANTE["demi_largeur"], 3.14), 96), ((2.15, 3.217), 96), ((2.085, K.JANTE["r_rebord"]), 96)]                            # bord du cone, levre arrondie [C] [P]
SIEGE = [((1.94, K.JANTE["r_rebord"]), NC), ((1.76, 2.74), NC), ((1.52, K.JANTE["r_siege"]), NC)]                       # face interieure du rebord (3,50 in entre rebords [O]), siege du talon
FUT = GORGE + LEVRE + SIEGE
MOYEU = [((S_POCHE, 1.02), 32), ((1.275, 1.02), 32), ((1.275, 1.165), 32), ((S_MOYEU - .065, 1.165), 48), ((S_MOYEU, 1.205), 48), ((S_MOYEU, 1.285), 48), ((S_MOYEU - .04, 1.322), 48),
         ((1.25, 1.336), 48), ((1.09, 1.385), 48), ((S_VOILE, 1.50), 48)]                                                                                                        # alesages, bout du bossage, conge [C] [D]


def _pneu():
    """Section du pneu gonfle, non ecrase : (|X|, rayon) du milieu de la bande au talon, puis la cavite. Releve sur la photo de face du TBM 960 [P] ; sous r = 4,7 et dedans [E]."""
    g, R, L = K.PNEU["rainures"][1], K.PNEU["r"], K.PNEU["demi_largeur"]
    ext = [(0, R), (g - .135, R - .011), (g - .058, R - .224), (g + .058, R - .224), (g + .132, R - .052), (1.30, 6.80), (1.60, 6.65), (1.82, 6.443), (2.00, 6.19), (2.139, 5.915), (2.171, 5.868),
           (2.325, 5.42), (2.425, 5.08), (L, 4.76), (2.445, 4.38), (2.375, 4.03), (2.255, 3.73), (2.02, 3.262), (1.80, 3.13)]
    talon = [(1.738, 2.74), (1.50, 2.512), (1.03, 2.468)]; cavite = [(2.07, 4.62), (1.60, 6.08)]
    return ext, talon, cavite


PNEU_EXT, PNEU_TALON, PNEU_CAVITE = _pneu()


def profil_pneu():
    """Contour exterieur du pneu, du talon gauche (X > 0) au talon droit : [(X, rayon)]."""
    P = PNEU_EXT[:18]; return [(x, r) for x, r in P[::-1]] + [(-x, r) for x, r in P[1:]]


def profil_jante():
    """Contour exterieur visible de la jante, du moyeu gauche au moyeu droit en passant par les rebords : [(X, rayon)]."""
    P = [q for q, _ in MOYEU[4:]] + [q for q, _ in GORGE + LEVRE + SIEGE[:1]]; return P + [(-x, r) for x, r in P[::-1]]


def _surface(P):
    """Interpole une demi-section [(s, r)] : r -> (s, normale (ns, nr)), normale lissee sur 0,12 in."""
    Q = sorted((r, s) for s, r in P); R, S = np.array(Q).T; f = lambda r: float(np.interp(r, R, S))

    def g(r, lisse_=True):
        e = .06 if lisse_ else 1e-3; a = math.atan2(-(f(r + e) - f(r - e)), 2 * e); return f(r), (math.cos(a), math.sin(a))
    return g


NOEUDS = PNEU_EXT[10:18]; FLANC = _surface(NOEUDS)
CONE = _surface([GORGE[-1][0], LEVRE[0][0]]); VOILE = lambda r: (S_VOILE, (1.0, 0.0))


# ================================================================== lettres
def ligne(chaine, larg, H, r, phi0, phi1):
    """Repartit une ligne de lettres de hauteur H entre deux angles horaires, au rayon r : [(caractere, angle)]. larg : largeur de chaque caractere, en hauteurs."""
    w = [larg(c) * H for c in chaine]; L = (phi1 - phi0) * RAD * r; e = (L - sum(w)) / max(len(chaine) - 1, 1); u, out = 0.0, []
    for c, x in zip(chaine, w):
        if c != " ": out.append((c, phi0 + (u + x / 2) / r / RAD))
        u += x + e
    return out


# lettres au trait (caracteres coules ou moules de petite taille) : largeur, puis polylignes dans une boite de hauteur 1
TRAITS = {
    "A": (.62, [[(0, 0), (.31, 1), (.62, 0)], [(.11, .34), (.51, .34)]]), "B": (.55, [[(0, .53), (0, 1), (.40, 1), (.52, .77), (.40, .53), (0, .53), (0, 0), (.42, 0), (.55, .27), (.40, .53)]]),
    "C": (.56, [[(.55, .82), (.40, 1), (.17, 1), (0, .75), (0, .25), (.17, 0), (.40, 0), (.55, .18)]]), "D": (.56, [[(0, 0), (0, 1), (.32, 1), (.56, .72), (.56, .28), (.32, 0), (0, 0)]]),
    "E": (.50, [[(.50, 1), (0, 1), (0, 0), (.50, 0)], [(0, .52), (.40, .52)]]), "F": (.50, [[(.50, 1), (0, 1), (0, 0)], [(0, .52), (.40, .52)]]),
    "G": (.58, [[(.55, .84), (.41, 1), (.17, 1), (0, .75), (0, .25), (.17, 0), (.42, 0), (.58, .16), (.58, .46), (.34, .46)]]), "H": (.56, [[(0, 0), (0, 1)], [(.56, 0), (.56, 1)], [(0, .52), (.56, .52)]]),
    "I": (.0, [[(0, 0), (0, 1)]]), "K": (.56, [[(0, 0), (0, 1)], [(.54, 1), (.06, .46), (.56, 0)]]), "L": (.48, [[(0, 1), (0, 0), (.48, 0)]]), "N": (.56, [[(0, 0), (0, 1), (.56, 0), (.56, 1)]]),
    "O": (.58, [[(.17, 0), (0, .25), (0, .75), (.17, 1), (.41, 1), (.58, .75), (.58, .25), (.41, 0), (.17, 0)]]), "P": (.54, [[(0, 0), (0, 1), (.38, 1), (.54, .76), (.38, .50), (0, .50)]]),
    "Q": (.58, [[(.17, 0), (0, .25), (0, .75), (.17, 1), (.41, 1), (.58, .75), (.58, .25), (.41, 0), (.17, 0)], [(.34, .26), (.60, -.04)]]), "R": (.55, [[(0, 0), (0, 1), (.38, 1), (.54, .77), (.38, .53), (0, .53)], [(.30, .53), (.55, 0)]]),
    "S": (.54, [[(.52, .86), (.26, 1), (.02, .78), (.10, .56), (.44, .44), (.52, .22), (.28, 0), (.02, .14)]]), "T": (.56, [[(0, 1), (.56, 1)], [(.28, 1), (.28, 0)]]), "U": (.56, [[(0, 1), (0, .22), (.16, 0), (.40, 0), (.56, .22), (.56, 1)]]),
    "W": (.86, [[(0, 1), (.22, 0), (.43, .80), (.64, 0), (.86, 1)]]), "Y": (.58, [[(0, 1), (.29, .46), (.58, 1)], [(.29, .46), (.29, 0)]]), "0": (.52, [[(.15, 0), (0, .24), (0, .76), (.15, 1), (.37, 1), (.52, .76), (.52, .24), (.37, 0), (.15, 0)]]),
    "1": (.22, [[(0, .78), (.20, 1), (.20, 0)]]), "2": (.52, [[(0, .78), (.26, 1), (.52, .74), (0, 0), (.52, 0)]]), "5": (.52, [[(.50, 1), (.06, 1), (.02, .55), (.32, .62), (.52, .32), (.30, 0), (0, .10)]]),
    "6": (.52, [[(.46, .94), (.14, .86), (0, .34), (.24, 0), (.52, .28), (.26, .54), (.02, .42)]]), "9": (.52, [[(.06, .06), (.38, .14), (.52, .66), (.28, 1), (0, .72), (.26, .46), (.50, .58)]]),
    "-": (.26, [[(0, .48), (.26, .48)]]), ".": (.16, [[(0, .07), (.16, .07)]]), " ": (.42, [])}


def _libres(L):
    """Pour chaque polyligne d'une lettre : son debut et sa fin sont-ils a l'air libre (et donc a fermer), ou poses sur un autre trait ?"""
    def loin(q, a, b): q, a, b = (np.array(x, float) for x in (q, a, b)); u = b - a; return math.dist(q, a + float(np.clip((q - a) @ u / max(u @ u, 1e-12), 0, 1)) * u) > .035
    return [tuple(all(loin(P[e], a, b) for m, R in enumerate(L) for i, (a, b) in enumerate(zip(R, R[1:])) if (m, i) != (k, 0 if e == 0 else len(P) - 2)) for e in (0, -1)) for k, P in enumerate(L)]


LIBRES = {c: _libres(L) for c, (_, L) in TRAITS.items()}


class Relief:
    """Lettres en relief posees sur une surface de revolution d'une face. Sans dessous : leur pied est noye dans la surface qui les porte."""

    def __init__(self, surface, fin):
        self.s, self.fin, self.p = surface, fin, Piece()

    def point(self, phi, r, h):
        s, (ns, nr) = self.s(r); r2, t = r + nr * h, -phi * RAD; return (r2 * math.cos(t), r2 * math.sin(t), s + ns * h)

    def pose(self, V, F, UV, phi, rc):
        """V : (u, v, hauteur) autour du centre de la lettre ; u dans le sens de lecture, v vers le bord de la roue."""
        sert = sorted({i for f in F for i in f}); k = {i: j for j, i in enumerate(sert)}; self.p.ajoute([self.point(phi + V[i][0] / (rc + V[i][1]) / RAD, rc + V[i][1], V[i][2]) for i in sert], [[k[i] for i in f] for f in F], UV, self.fin)

    def cordon(self, P, phi, rc, demi, haut, bouts=(True, True), pied=-.008):
        """Cordon arrondi le long d'une polyligne (lettre au trait) : deux versants qui montent a la crete."""
        P = [np.array(q, float) for q in P]; ferme = np.linalg.norm(P[0] - P[-1]) < 1e-9; P = P[:-1] if ferme else P; n = len(P); V, F, UV = [], [], []
        D = [norme2(P[(i + 1) % n] - P[i]) for i in range(n if ferme else n - 1)]; N = [np.array([-d[1], d[0]]) for d in D]
        for i in range(n):
            a = N[i - 1] if i or ferme else N[0]; b = N[i] if i < len(N) else N[-1]; m = (a + b) / max(1 + a @ b, .55) * demi; V += [(*(P[i] - m), pied), (*P[i], haut), (*(P[i] + m), pied)]
        u = lambda i: V[3 * (i % n) + 0][:2]
        for i in range(len(D)):
            j = (i + 1) % n
            for a, b in ((0, 1), (1, 2)):
                f = (3 * i + a, 3 * j + a, 3 * j + b, 3 * i + b); F.append(f); UV.append([V[k][:2] for k in f])
        if not ferme:
            for f, d, b in (((2, 0, 1), -D[0], bouts[0]), ((3 * n - 3, 3 * n - 1, 3 * n - 2), D[-1], bouts[1])):
                if b: F.append(f); UV.append([V[q][:2] if q % 3 != 1 else tuple(np.array(V[q][:2]) + d * .8 * demi) for q in f])
        self.pose(V, F, UV, phi, rc)

    def traits(self, chaine, H, r, phi0, phi1, demi=.021, haut=.021, chasse=1.0):
        """Mot en lettres au trait, etire sur l'arc phi0..phi1 ; chasse : elargissement des lettres."""
        for c, phi in ligne(chaine, lambda c: TRAITS[c][0] * chasse, H, r, phi0, phi1):
            w, L = TRAITS[c]
            for q, b in zip(L, LIBRES[c]): self.cordon([((x - w / 2) * H * chasse, (y - .5) * H) for x, y in q], phi, r, demi, haut, b)

    def tablette(self, phi0, phi1, r, demi, haut=.020, pente=.022):
        """Pastille plate a bords en pente, courbee suivant le cercle : case de numero, laissee vide."""
        w = (phi1 - phi0) / 2 * RAD * r; u = np.linspace(-1, 1, 5); V = []
        for k, h in ((0.0, haut), (pente, -.01)): V += [(x * (w + k), -demi - k, h) for x in u] + [(x * (w + k), demi + k, h) for x in u[::-1]]
        n = 10; F = [(k, k + 1, 8 - k, 9 - k) for k in range(4)] + [((i + 1) % n, i, i + n, (i + 1) % n + n) for i in range(n)]; self.pose(V, F, [[V[i][:2] for i in f] for f in F], (phi0 + phi1) / 2, r)

    def plate(self, ext, trous, phi, rc, haut, coupes=(), pied=-.02):
        """Lettre a dessus plat et flancs droits. coupes : rayons ou la surface change de pente ; la lettre y est pliee."""
        ext = [tuple(q) for q in ext]; ext = ext if _aire(ext) > 0 else ext[::-1]; B = [ext] + [[tuple(q) for q in t] for t in trous]; plat = [q for b in B for q in b]; bm = bmesh.new(); vs = [bm.verts.new((x, y, 0)) for x, y in plat]
        for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in b] for b in B]):
            if len(set(t)) == 3: bm.faces.new([vs[i] for i in t])
        Y = [c - rc for c in coupes if min(v[1] for v in ext) + .05 < c - rc < max(v[1] for v in ext) - .05]
        for y in Y: bmesh.ops.bisect_plane(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces), dist=1e-5, plane_co=(0, y, 0), plane_no=(0, 1, 0))
        bmesh.ops.dissolve_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) == 2 and not any(abs(e.verts[0].co.y - y) < 1e-4 and abs(e.verts[1].co.y - y) < 1e-4 for y in Y)], use_verts=False)
        bm.normal_update(); bm.verts.index_update(); V = [(v.co.x, v.co.y, haut) for v in bm.verts]; F, UV = [], []; n = len(V); V += [(x, y, pied) for x, y, _ in V]; e_ = haut - pied
        for f in bm.faces:
            q = [v.index for v in f.verts]; q = q if f.normal.z > 0 else q[::-1]; F.append(q); UV.append([V[i][:2] for i in q])
        for e in bm.edges:
            if len(e.link_faces) != 1: continue
            m = (e.verts[0].co + e.verts[1].co) / 2
            if not _sur(ext, m.x, m.y): continue                                       # flancs interieurs des lettres fermees : invisibles a cette taille
            f = e.link_faces[0]; q = [v.index for v in f.verts]; q = q if f.normal.z > 0 else q[::-1]; i, j = e.verts[0].index, e.verts[1].index; k = q.index(i); i, j = (i, j) if q[(k + 1) % len(q)] == j else (j, i)
            a, b = np.array(V[i][:2]), np.array(V[j][:2]); d = norme2(b - a); o = np.array([d[1], -d[0]]) * e_; F.append((i, i + n, j + n, j)); UV.append([tuple(a), tuple(a + o), tuple(b + o), tuple(b)])
        bm.free(); self.pose(V, F, UV, phi, rc)


def norme2(v): v = np.asarray(v, float); return v / max(float(np.hypot(*v)), 1e-12)
def _aire(P): x, y = np.asarray(P, float).T; return .5 * float(np.sum(x * np.roll(y, -1) - y * np.roll(x, -1)))


def _sur(P, x, y):
    """Le point est-il sur le contour P ?"""
    q = np.array([x, y])
    for a, b in zip(P, P[1:] + P[:1]):
        a, b = np.array(a), np.array(b); u = b - a; t = float(np.clip((q - a) @ u / max(u @ u, 1e-12), 0, 1))
        if np.hypot(*(a + t * u - q)) < 1e-4: return True
    return False


# lettres pleines du flanc : (contour, trous) dressees, hauteur 1 ; elles sont ensuite penchees. Formes relevees sur le flanc du N842MA deroule en polaire [P]
def _ovale(cx, cy, a, b, n, d0=-180.0, d1=180.0, p=2.35):
    """Ovale un peu carre, comme les O moules du flanc."""
    plein = abs(d1 - d0) >= 360; T = [math.radians(d0 + (d1 - d0) * i / (n if plein else n - 1)) for i in range(n)]; s = lambda v: math.copysign(abs(v) ** (2 / p), v)
    return [(cx + a * s(math.cos(t)), cy + b * s(math.sin(t))) for t in T]


_O = (_ovale(.625, .5, .625, .5, 28), [_ovale(.625, .5, .215, .26, 16)])
GRASSES = {
    "G": ([(1.25, .28), (1.25, .55), (.66, .55), (.66, .38), (.84, .38)] + _ovale(.625, .5, .205, .26, 9, 300, 60) + [(.86, .64), (1.24, .64)] + _ovale(.625, .5, .625, .5, 22, 42, 310), []), "O": _O,
    "D": ([(0, 0)] + _ovale(.74, .5, .49, .5, 13, -90, 90) + [(0, 1)], [[(.42, .25)] + _ovale(.60, .5, .20, .25, 9, -90, 90) + [(.42, .75)]]),
    "Y": ([(.31, 0), (.92, 0), (.92, .40), (1.23, .84), (1.23, 1), (.78, 1), (.78, .86), (.69, .68), (.60, .86), (.60, 1), (0, 1), (0, .84), (.31, .40)], []),
    "E": ([(0, 0), (1.2, 0), (1.2, .23), (.50, .23), (.50, .40), (1.0, .40), (1.0, .60), (.50, .60), (.50, .77), (1.2, .77), (1.2, 1), (0, 1)], []),
    "A": ([(0, 0), (.60, 0), (.60, .15), (.49, .15), (.54, .25), (1.01, .25), (1.06, .15), (.95, .15), (.95, 0), (1.55, 0), (1.55, .15), (1.43, .15), (1.06, 1), (.48, 1), (.12, .15), (0, .15)], [[(.63, .44), (.91, .44), (.79, .74), (.75, .74)]]),
    "R": ([(0, 0), (.62, 0), (.62, .15), (.53, .15), (.53, .35), (.70, .35), (.90, 0), (1.5, 0), (1.5, .15), (1.37, .15), (1.23, .41), (1.40, .57), (1.40, .83), (1.16, 1), (0, 1), (0, .85), (.10, .85), (.10, .15), (0, .15)], [[(.53, .56), (.84, .56), (.92, .67), (.84, .78), (.53, .78)]]),
    "*": ([(-.71, .14), (-.58, -.04), (-.30, .10), (.09, .43), (.25, .58), (.24, .72), (.48, .78), (.42, .88), (.68, .93), (.62, 1.01), (.88, 1.08), (.76, 1.13), (-.10, 1.12), (-.38, .82), (-.60, .47)], [])}      # pied aile, deja penche, centre en u = 0
MOYENNES = {                                                # FLIGHT EAGLE : memes lettres larges, moins grasses [P] ; F L I G H caches par la fourche sur la photo : dessines dans le meme style [E]
    "F": ([(0, 0), (.36, 0), (.36, .37), (.98, .37), (.98, .59), (.36, .59), (.36, .78), (1.15, .78), (1.15, 1), (0, 1)], []), "L": ([(0, 0), (1.10, 0), (1.10, .22), (.36, .22), (.36, 1), (0, 1)], []), "I": ([(0, 0), (.36, 0), (.36, 1), (0, 1)], []),
    "G": ([(.36, 0), (.82, 0), (1.15, .22), (1.15, .54), (.62, .54), (.62, .36), (.80, .36), (.70, .21), (.47, .21), (.35, .36), (.35, .64), (.47, .79), (.71, .79), (.81, .68), (1.15, .68), (.84, 1), (.36, 1), (0, .74), (0, .26)], []),
    "H": ([(0, 0), (.36, 0), (.36, .40), (.88, .40), (.88, 0), (1.24, 0), (1.24, 1), (.88, 1), (.88, .61), (.36, .61), (.36, 1), (0, 1)], []), "T": ([(.54, 0), (.90, 0), (.90, .78), (1.44, .78), (1.44, 1), (0, 1), (0, .78), (.54, .78)], []),
    "E": ([(0, 0), (1.15, 0), (1.15, .21), (.36, .21), (.36, .40), (1.02, .40), (1.02, .60), (.36, .60), (.36, .79), (1.15, .79), (1.15, 1), (0, 1)], []), "A": ([(0, 0), (.38, 0), (.50, .20), (1.10, .20), (1.22, 0), (1.60, 0), (1.05, 1), (.55, 1)], [[(.62, .39), (.98, .39), (.80, .72)]])}


# ================================================================== pneu
def pneu():
    """Coque fermee : gomme exterieure, talons, paroi interieure. Deux demi-tours identiques partagent leurs UV."""
    e, t, c = PNEU_EXT[1:], PNEU_TALON, PNEU_CAVITE; D = [(q, 96, 0) for q in e[:-1]] + [(q, NC, 0) for q in e[-1:] + t] + [(q, NC, 1) for q in c]; D += [((-x, r), n, z) for (x, r), n, z in D[::-1]]; P, N, Z = zip(*D); k = len(P); fins = []
    for i in range(k):
        (x0, r0), (x1, r1) = P[i], P[(i + 1) % k]; xm, rm = abs(x0 + x1) / 2, (r0 + r1) / 2
        fins.append("interieur_noir" if Z[i] or Z[(i + 1) % k] else "pneu_use" if N[i] == N[(i + 1) % k] == 96 and rm > 6.44 and (i == k - 1 or abs(xm - K.PNEU["rainures"][1]) > .12) else "pneu")
    return tournee(P, N, fins, ferme=True, repet=2, uniques=("pneu", "pneu_use"))


def lettres_pneu(c):
    """Inscriptions d'un flanc ; les memes de chaque cote, phase a part. Angles horaires vus de l'exterieur. GOODYEAR : place sur le TBM 960 [V], angles entre lettres, hauteur et pente [P] N842MA.
    Petit texte entre EAGLE et GOODYEAR : trois lignes visibles mais illisibles sur les photos ; teneur [O], repartition [E]."""
    R = Relief(FLANC, "pneu"); rn = [r for _, r in NOEUDS]; g0 = {1: 237.5, -1: 270.5}[c]                    # a droite [E] : le repere rouge (148 deg) tombe entre EAGLE et le petit texte

    def mot(jeu, L, H, rc, pente, haut):
        for ch, d in L:
            ext, trous = jeu[ch]; w = 0 if ch == "*" else max(x for x, _ in ext); m = lambda P: [((x - w / 2 + (0 if ch == "*" else pente * (y - .5))) * H, (y - .5) * H) for x, y in P]; R.plate(m(ext), [m(t) for t in trous], g0 + d, rc, haut, rn)
    mot(GRASSES, zip("GOOD*YEAR", (-51.0, -38.6, -25.6, -12.6, 0.0, 12.8, 24.3, 37.3, 51.8)), .69, 4.92, .27, .028)
    mot(MOYENNES, zip("FLIGHTEAGLE", (-241.4, -231.8, -224.6, -217.4, -207.0, -196.5, -181.9, -171.5, -161.6, -152.2, -141.9)), .48, 4.85, .22, .024)
    a = g0 - 89.0; R.traits("5.00-5", .24, 5.24, a - 10.5, a + 10.5, .025, .021); R.traits("10 PLY RATING", .17, 4.22, a - 18.0, a + 18.0, .020, .019); R.traits("TUBELESS", .15, 3.97, a - 11.0, a + 11.0, .019, .018)
    return R.p.T(FACE[c])


def barbes():
    """Barbes de moulage : fins poils de gomme restes dans les events du moule. Rangees et pas releves sur la photo de face et sur la video [P] [V]. Pointes a trois faces, sans dessous : le pied est dans la gomme."""
    al = np.random.default_rng(960); S = _surface(PNEU_EXT[5:18]); q = Piece()
    for c in (1, -1):
        for r, n, d0, lg in ((6.43, 12, 4, .19), (5.50, 12, 8, .18), (4.93, 12, 20, .16), (3.62, 12, 24, .15)):
            for k in range(n):
                t = (d0 + 360 * k / n + al.uniform(-3, 3)) * RAD; s, (ns, nr) = S(r); a = np.array([(r - .012 * nr) * math.cos(t), (r - .012 * nr) * math.sin(t), s - .012 * ns]); d = norme(np.array([nr * math.cos(t), nr * math.sin(t), ns]) + al.uniform(-.22, .22, 3)); l = lg * al.uniform(.75, 1.1)
                q = q + Piece().ajoute([(.0135 * math.cos(b), .0135 * math.sin(b), 0) for b in (0, 2.094, 4.189)] + [(0, 0, l)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], [[(0, 0), (.03, 0), (.015, .2)], [(.04, 0), (.07, 0), (.055, .2)], [(.08, 0), (.11, 0), (.095, .2)]], "interieur_noir").T(FACE[c] @ repere(a, d))
    return q


# ================================================================== jante
def contour_poche(R, b, f, T, nb=4, pas=15.0):
    """Contour de la poche : cercle de rayon R entame par des bossages de rayon b centres sur le cercle des boulons, raccords de rayon f."""
    B = R_BOULON; de = math.degrees(math.acos(((R - f) ** 2 + B * B - (b + f) ** 2) / (2 * (R - f) * B))); T = sorted(t % 360 for t in T); out = []

    def arc(c, r, a0, a1, n): return [(c[0] + r * math.cos((a0 + (a1 - a0) * i / n) * RAD), c[1] + r * math.sin((a0 + (a1 - a0) * i / n) * RAD)) for i in range(n + 1)]
    for k, t in enumerate(T):
        s = T[(k + 1) % len(T)] + (360 if k == len(T) - 1 else 0); C = np.array(polaire(B, t)); g = [np.array(polaire(R - f, t + e)) for e in (-de, de)]; h = [math.degrees(math.atan2(*(x - C)[::-1])) for x in g]
        a0, a1 = h[0], h[1]                                                             # le bossage est parcouru par son cote interieur, du cote de l'axe
        if a0 < a1: a0 += 360
        out += arc(C, b, a0, a1, nb); u0, u1 = h[1] + 180, t + de; u1 += 360 * round((u0 - u1) / 360); out += arc(g[1], f, u0, u1, 2)[1:-1]
        out += arc((0, 0), R, t + de, s - de, max(2, round((s - t - 46) / pas))); C2 = np.array(polaire(B, s)); g2 = np.array(polaire(R - f, s - de)); u0 = s - de; u1 = math.degrees(math.atan2(*(C2 - g2)[::-1])); u1 += 360 * round((u0 - u1) / 360); out += arc(g2, f, u0, u1, 2)[1:-1]
    return out


def demi_jante(c):
    """c = 1 : moitie interieure (cote fourche), a emboitement male et joint torique ; c = -1 : moitie exterieure, qui porte la valve et une jupe. Repere de la face, s vers l'exterieur."""
    TB = [c * t for t in T_BOULONS]; TV = c * T_VALVE if c < 0 else c * T_BOULONS[0] + 180; f = "jante_argent"; po = c * X_PORTEE - (JEU / 2 if c < 0 else -JEU / 2); fe = c * X_FENTE
    p = tournee([q for q, _ in MOYEU], [n for _, n in MOYEU], ["alu_brut"] * 2 + [f] * (len(MOYEU) - 3), seuil=50)
    if c > 0: bas, m_ext = [((fe, R_FENTE), NC), ((fe, 2.02), NC), ((po + .03, 2.02), NC), ((po, 1.99), NC)], 1.99
    else: bas, m_ext = [((fe + JEU, R_FENTE), NC), ((fe + JEU, 2.15), NC), ((po, 2.15), NC)], 2.15
    Q = FUT + bas; i_f = len(FUT) - 1; j_v = int(((T_VALVE * c) % 360) * NC / 360); trou = c < 0                                                                                               # petit trou d'air du fut, a l'aplomb de la valve [C]
    p = p + tournee([q for q, _ in Q], [n for _, n in Q], [f] * (len(FUT)) + ["mastic_creme"] * (len(bas) - 1), seuil=50, dec0=20000, saute=((i_f, j_v),) if trou else ())
    vis = [boucle(.133, 10, *polaire(R_BOULON, t)) for t in TB]; web = [boucle(FUT[0][0][1], 48), boucle(MOYEU[-1][0][1], 48)] + vis
    if c < 0:
        v = boucle(.17, 10, *polaire(R_BOULON, TV)); web.append(v); p = p + paroi(v, S_VOILE, v, S_VOILE - .34, f, 41000) + plan([v], S_VOILE - .34, "interieur_noir", 41500)
    p = p + plan(web, S_VOILE, f, 40000); T4 = TB + [TV]; H, B2 = contour_poche(1.73, .32, .14, T4), contour_poche(1.62, .39, .10, T4); assert len(H) == len(B2), (len(H), len(B2))
    p = p + plan([boucle(m_ext, NC), H] + vis, po, "mastic_creme", 42000) + paroi(H, po, B2, S_POCHE, f, 43000) + plan([B2, boucle(1.02, 32)], S_POCHE, f, 44000)
    for k, v in enumerate(vis): p = p + paroi(v, S_VOILE, v, po, "alu_brut", 45000 + 20 * k)
    if trou:                                                                            # facette du fut percee d'un trou de 0,10 in
        A = [np.array([r * math.cos(2 * math.pi * j / NC), r * math.sin(2 * math.pi * j / NC), z]) for (z, r), j in ((Q[i_f][0], j_v), (Q[i_f][0], j_v + 1), (Q[i_f + 1][0], j_v + 1), (Q[i_f + 1][0], j_v))]; o = sum(A) / 4; x = norme(A[1] - A[0]); y = A[3] - A[0]; y = norme(y - (y @ x) * x); z = np.cross(x, y); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, o
        coin = [((a - o) @ x, (a - o) @ y) for a in A]; h = boucle(.05, 8); d = plan([coin, h], 0, f, 46000); n4 = len(coin); g = d.T(M); g.v[:n4] = A; s_ = -1 if float(z @ np.array([*o[:2], 0])) > 0 else 1; p = p + g + (paroi(h, 0, h, s_ * .12, f, 46100) + plan([h], s_ * .12, "interieur_noir", 46200)).T(M)
    return lisse(p.T(FACE[c]), 50)


def normales_jante(o, c):
    """Normales de la jante : ponderees par l'aire des faces, puis rendues identiques tout autour de chaque anneau ; le voile est exactement plat.
    Sans cela, les longs triangles du voile font des reflets en rayons."""
    AT.normales_ponderees(o); me = o.data; nl = len(me.loops); vi, co, n = np.zeros(nl, np.int32), np.zeros(3 * len(me.vertices)), np.zeros(3 * nl); me.loops.foreach_get("vertex_index", vi); me.vertices.foreach_get("co", co); me.corner_normals.foreach_get("vector", n)
    M = np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER @ ROUE @ FACE[c]; R = M[:3, :3] / IN; P = ((co.reshape(-1, 3) - M[:3, 3]) @ R / IN)[vi]; n = n.reshape(-1, 3) @ R; r = np.hypot(P[:, 0], P[:, 1]); er = np.c_[P[:, :2] / np.maximum(r, 1e-9)[:, None], np.zeros(nl)]
    a, b = (n * er).sum(1), n[:, 2]; meridien = np.hypot(a, b) > .93; cle = np.round(P[:, 2] * 500).astype(np.int64) * 100000 + np.round(r * 500).astype(np.int64); _, anneau, nb = np.unique(cle, return_inverse=True, return_counts=True)
    for k in np.nonzero(nb >= 2 * NC)[0]:
        I = np.nonzero((anneau == k) & meridien)[0]; I = I if len(I) >= 2 * NC and len(np.unique(np.round(np.arctan2(P[I, 1], P[I, 0]), 3))) >= NC else I[:0]
        while len(I):                                                                   # un paquet par cote d'une arete vive
            pris = a[I] * a[I[0]] + b[I] * b[I[0]] > math.cos(28 * RAD); J = I[pris]; m = norme(np.array([a[J].sum(), b[J].sum()])); n[J] = er[J] * m[0]; n[J, 2] = m[1]; I = I[~pris]
    n[(np.abs(P[:, 2] - S_VOILE) < 1e-3) & (b > .72)] = (0, 0, 1); me.normals_split_custom_set((n @ R.T).tolist()); me.update(); o["normales"] = "champ"; return o


def lettres_jante(c):
    """Inscriptions coulees d'une demi-jante. Places, hauteurs et rayons relevees sur les deux demi-jantes photographiees, deroulees en polaire (moyenne des deux) ; angles comptes depuis un boulon [C], phase sur l'avion [V].
    Les deux cases de numero (lot, serie) sont laissees vides."""
    a = {1: -28.0, -1: 148.0}[c]; R = Relief(CONE, "jante_argent"); W = Relief(VOILE, "jante_argent"); R.traits("WARNING", .185, 2.625, a - 41.3, a - 10.4, .031, .027, 1.35)
    for x, r, p0, p1 in (("DEFLATE", 2.615, -8.0, 15.4), ("TIRE", 2.615, 20.1, 32.8), ("BEFORE", 2.412, -41.7, -20.6), ("LOOSENING", 2.412, -15.4, 14.6), ("NUTS", 2.412, 20.0, 34.2), ("ASSY.", 2.775, 66.0, 81.0), ("TSO-C26C", 2.418, 74.5, 103.0),
                         ("TORQUE", 2.665, 135.2, 153.7), ("NUTS", 2.665, 157.0, 170.7), ("TO", 2.665, 174.4, 180.4), ("90", 2.665, 184.1, 189.3), ("IN-LBS", 2.665, 193.2, 212.9),
                         ("PARKER", 2.655, 229.6, 248.4), ("HANNIFIN", 2.655, 252.3, 275.8), ("USA", 2.655, 279.2, 291.2), ("5.00-5", 2.428, 238.5, 257.0), ("TYPE", 2.428, 260.4, 273.8), ("III", 2.428, 278.2, 283.4)):
        R.traits(x, .135, r, a + p0, a + p1, .020, .022, 1.35)
    for x, r, p0, p1 in (("SERIAL", 1.735, 19.7, 46.5), ("NO.", 1.735, 50.4, 61.0), ("LOT", 1.755, 271.5, 283.9), ("NO.", 1.755, 288.0, 298.5)): W.traits(x, .145, r, a + p0, a + p1, .020, .021, 1.3)
    W.tablette(a + 64.3, a + 91.5, 1.735, .100); W.tablette(a + 301.7, a + 327.5, 1.755, .096)
    return (R.p + W.p).T(FACE[c])


# ================================================================== boulons, valve, masses
def bout(tete):
    """Une extremite de boulon : rondelle, embase conique, corps douze pans qui se resserre [C]. Ecrou (cote droit) : couronne fendue de six traits, bout filete et touche bleue. Tete (cote fourche) : creux au centre. Coque fermee, posee sur le voile."""
    s = S_VOILE; f = "visserie"; w = "cadmium_jaune"; R0, R1, h, rc, cr = (.186, .163, .295, .072, .060) if tete else (.190, .165, .330, .104, .030)
    g = lambda k: [polaire((R0 if i % 2 == 0 else R1) * k, 15 * i) for i in range(24)]; e = [boucle(.226, 24), g(1.0), g(.95), g(.84)]; z = [s + .055, s + .125, s + .055 + h - .045, s + .055 + h]
    c1 = boucle(.255, 16); p = plan([c1], s - .02, w) + paroi(c1, s - .02, c1, s + .055, w, 5) + plan([c1, e[0]], s + .055, w, 10)
    for i in range(3): p = p + paroi(e[i], z[i], e[i + 1], z[i + 1], f, 20 + 5 * i)
    q = [polaire(rc, 60 * k + d) for k in range(6) for d in (10, 20, 45)]; V = [(x, y, z[3]) for x, y in e[3] + q]; F, M = [], []                                          # dessus : 24 points dehors, 18 dedans ; une fente en pointe tous les 60 deg, au droit d'un creux
    for k in range(6):
        a, b, m, c = (24 + (3 * k + j) % 18 for j in range(4)); o = lambda i: (4 * k + 1 + i) % 24
        F += [(a, o(0), b), (b, o(0), o(1)), (b, o(1), m), (m, o(1), o(2)), (m, o(2), o(3)), (m, o(3), c), (c, o(3), o(4))]; bleu = {1: (2, 3, 4, 5), 2: (1, 2)}.get(k, ()) if not tete else ()
        M += [f if tete else "mastic_noir"] + ["silicone_bleu" if j in bleu else f for j in range(1, 7)]
    p = p + Piece().ajoute(V, F, [[(V[i][0] + 60, V[i][1]) for i in t] for t in F], M)
    return p + paroi(q, z[3], q, z[3] - cr, f if tete else w, 70) + plan([q], z[3] - cr, "acier_phosphate" if tete else "silicone_bleu", 75)


def boulons():
    """Trois vis de 1/4 in a tete douze pans cote fourche, ecrous douze pans cote droit, rondelles [C] [D]."""
    q = Piece()
    for t in T_BOULONS:
        x, y = polaire(R_BOULON, t); c0 = boucle(.125, 10); q = q + (plan([c0], -S_VOILE - .20, "acier_nu") + paroi(c0, -S_VOILE - .20, c0, S_VOILE + .10, "acier_nu", 5) + plan([c0], S_VOILE + .10, "acier_nu")).T(tra(x, y, 0))
        for c in (1, -1): q = q + bout(c > 0).T(FACE[c] @ tra(*polaire(R_BOULON, c * t), 0) @ rot("Z", c * t + 17))
    return q


def valve():
    """Valve de gonflage pour pneu sans chambre : large embase lisse dans son lamage, tige, bouchon jaune [C] forme et place ; [P] N961PG couleur du bouchon."""
    s = S_VOILE; b = revolution([(s - .035, 0), (s - .035, .318), (s + .012, .318), (s + .014, .280), (s + .040, .272), (s + .088, .215), (s + .100, .172), (s + .150, .164), (s + .162, .134), (s + .46, .128), (s + .46, 0)], 16, "alu_brut", fins=["alu_brut"] * 2 + ["mastic_noir"] + ["alu_brut"] * 7, seuil=40)
    b = b + revolution([(s + .40, 0), (s + .40, .156), (s + .69, .156), (s + .75, .120), (s + .75, 0)], 14, "jaune_vif", seuil=50)
    return b.T(FACE[-1] @ tra(*polaire(R_BOULON, -T_VALVE), 0))


def masses():
    """Trois masses de plomb alignees contre la paroi de la gorge et leur mastic, etale jusqu'au bord du cone ; demi-jante interieure [C]. Angles comptes depuis le boulon de reference."""
    q = Piece(); a = -28.0
    for d in (198.6, 211.6, 224.6): q = q + bloc(rect(.42, .405, .03, pas=90), -.10, .21, .03, "fonte_grise").T(repere((*polaire(2.19, -(a + d)), 1.40), (*polaire(-1, -(a + d)), .10), (*polaire(1, 90 - (a + d)), 0)))
    al = np.random.default_rng(7); B = np.array([1.55, 2.215]); V, F, UV, n = [], [], [], 8                                                                       # sections (s, r) du mastic : entre les masses et la paroi, ou en bourrelet aux deux bouts
    BOUT = [(1.10, 2.25), (1.13, 2.10), (1.36, 2.03), (1.60, 2.00), (1.76, 2.04), (1.89, 2.19)]; LONG = [(1.10, 2.25), (1.10, 2.115), (1.575, 2.10), (1.625, 1.985), (1.76, 2.015), (1.89, 2.185)]
    A = [(186.6, BOUT, .30), (188.8, BOUT, .84), (191.4, BOUT, 1)] + [(d, LONG, 1) for d in (193.4, 198, 202.5, 207, 211.5, 216, 220.5, 225, 229.6)] + [(231.6, BOUT, 1), (234.0, BOUT, .86), (236.4, BOUT, .30)]
    for d, S, e in A:
        w = al.uniform(-1, 1, (7, 2)); P = [(s + .016 * w[i, 0] * (i > 2), r + (.022 if i == 5 else .010) * w[i, 1] * (i > 2)) for i, (s, r) in enumerate(S)]; g = max(0.0, min(1.0, (d - 188) / 6, (235 - d) / 6)); rb = 2.340 + (.032 + .024 * w[6, 0]) * g; sb = CONE(rb)[0]
        for s, r in P + [(sb + .016, rb), (sb - .05, rb + .006)]: s, r = B + (np.array([s, r]) - B) * e; V.append((*polaire(r, -(a + d)), s))
    U = np.r_[0, np.cumsum([math.dist(V[6 * n + i], V[6 * n + (i + 1) % n]) for i in range(n)])]
    for k in range(len(A) - 1):
        for i in range(n):
            j = (i + 1) % n; F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i)); UV.append([(A[x][0] * RAD * 2.1, y) for x, y in ((k, U[i]), (k, U[i + 1]), (k + 1, U[i + 1]), (k + 1, U[i]))])
    for f in (tuple(range(n))[::-1], tuple(range((len(A) - 1) * n, len(A) * n))): F.append(f); UV.append([(4 + V[i][2], math.hypot(*V[i][:2])) for i in f])
    m = Piece().ajoute(V, F, UV, "mastic_creme"); return q + m


# ================================================================== roulements
def roulement(c):
    """Cuvette et cone coniques 1,25 x 2,33 in, joint de graisse, jonc d'arret [D] ; repere de la face. Une seule coque : la face interieure montre la cage et le petit bout du cone."""
    m, x = S_MOYEU, "acier_nu"; dedans = [(1.90, .688), (1.878, .66), (1.275, .66), (1.275, .80), (1.35, .89), (1.287, 1.03)]; Fd = [x, x, x, "bronze", "acier_phosphate"]
    if c < 0: P = [(1.287, 1.155), (m - .055, 1.155), (m - .055, .905), (m - .080, .893), (1.90, .880)] + dedans; F = [x, x, x, x, x] + Fd + [x]          # cote droit : cone d'acier decouvert [P]
    else: P = [(1.287, 1.155), (m - .055, 1.155), (m - .020, 1.120), (m - .020, 1.030), (m - .045, 1.008), (m - .020, .985), (m - .020, .770), (1.90, .738)] + dedans; F = [x] + ["caoutchouc_noir"] * 6 + [x] + Fd + [x]        # cote fourche : bague noire a gorge [V]
    p = tournee(P, [40 if s > 1.80 and r > .90 else 32 for s, r in P], F, ferme=True, seuil=30); j = balaye(np.array([(*polaire(1.176, a), m - .032) for a in np.linspace(6, 354, 25)]), .027, 4, "acier_phosphate")                         # jonc fendu, dans l'embouchure du bossage
    return lisse((p + j).T(FACE[c]), 40)


def joint():
    """Joint torique entre les deux moities, taille 242 [O]."""
    r = .069; R = 2.02 + r + .002; return revolution([(X_FENTE - .004 - r + r * math.cos(a), R + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 6)[:-1]], 24, "caoutchouc_noir", ferme=True, seuil=80)


# ================================================================== reperes de peinture
def bande(S, r0, r1, phi, larg, fin, ep=.010):
    """Trait de peinture : plaque mince qui epouse une demi-section [(s, r)] entre deux abscisses curvilignes, en passant par chacune de ses cassures."""
    L = np.r_[0, np.cumsum([math.dist(a, b) for a, b in zip(S, S[1:])])]; q = np.array([r0] + [x for x in L if r0 + .03 < x < r1 - .03] + [r1]); n = len(q) - 1; A = np.array(S); P = np.stack([np.interp(q, L, A[:, i]) for i in (0, 1)], 1); D = np.gradient(P, axis=0); m = np.stack([D[:, 1], -D[:, 0]], 1); m /= np.linalg.norm(m, axis=1)[:, None]; m = m if m[len(m) // 2][0] > 0 else -m
    w = 3; V = []
    for h in (ep, -.02):
        for (s, r), (ns, nr) in zip(P, m):
            for j in range(w + 1):
                t = -(phi * RAD + (j / w - .5) * larg / r); V.append(((r + nr * h) * math.cos(t), (r + nr * h) * math.sin(t), s + ns * h))
    k = (n + 1) * (w + 1); g = lambda i, j: i * (w + 1) + j; F, UV = [], []
    for i in range(n):
        for j in range(w):
            f = (g(i, j), g(i, j + 1), g(i + 1, j + 1), g(i + 1, j)); u = [(larg * b / w, float(q[a])) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]; F += [f, tuple(x + k for x in f[::-1])]; UV += [u, [(x + 5, y) for x, y in u[::-1]]]
    tour = [g(0, j) for j in range(w + 1)] + [g(i, w) for i in range(1, n + 1)] + [g(n, j) for j in range(w - 1, -1, -1)] + [g(i, 0) for i in range(n - 1, 0, -1)]
    for a, (i, j) in enumerate(zip(tour, tour[1:] + tour[:1])): F.append((i, i + k, j + k, j)); UV.append([(10 + .1 * a, 0), (10 + .1 * a, .03), (10.1 + .1 * a, .03), (10.1 + .1 * a, 0)])
    return Piece().ajoute(V, F, UV, fin)


def pieces():
    """Toutes les pieces, dans l'etat statique. Vue eclatee : tout sort de l'essieu par la droite, dans l'ordre du demontage."""
    d = {"ROUL_G": 4.9, "BOULONS": 5.6, "JANTE_G": 9.6, "JOINT": 10.2, "PNEU": 13.0, "JANTE_D": 16.3, "VALVE": 17.6, "ROUL_D": 19.6}; e = {k: (-v, 0, 0) for k, v in d.items()}; L = []

    def ajoute(p, nom, libelle, ref, ec, sans_fond=False, **k):
        q = p.T(ROUE); q.angle = getattr(p, "angle", k.pop("angle", 35.0)); jante = {"ROUE_JANTE_INT": 1, "ROUE_JANTE_EXT": -1}.get(nom); L.append(dict(p=objet(q, nom, recalcul=False) if sans_fond else normales_jante(objet(q, nom), jante) if jante else q, nom=nom, os_="ROUE", libelle=libelle, ref=ref, eclate=e[ec], atlas="R", **dict(ouvert=1, **k) if sans_fond else k))
    ajoute(demi_jante(1), "ROUE_JANTE_INT", "Demi-jante intérieure, côté fourche : fonderie de magnésium peinte argent, elle porte le joint torique et reçoit les têtes des boulons", "[C] [D] [V] ; cotes 5.00-5 [O]", "JANTE_G")
    ajoute(demi_jante(-1), "ROUE_JANTE_EXT", "Demi-jante extérieure, côté droit de l'avion : fonderie de magnésium peinte argent, elle porte la valve et les écrous", "[C] [D] [P] ; cotes 5.00-5 [O]", "JANTE_D")
    ajoute(lettres_jante(1), "ROUE_MARQUES_INT", "Inscriptions coulées de la demi-jante intérieure : fabricant, taille, couple de serrage, avertissement de dégonflage ; cases de numéro vides", "[C] [V]", "JANTE_G", True, niv=1, angle=100.0)
    ajoute(lettres_jante(-1), "ROUE_MARQUES_EXT", "Inscriptions coulées de la demi-jante extérieure : fabricant, taille, couple de serrage, avertissement de dégonflage ; cases de numéro vides", "[C]", "JANTE_D", True, niv=1, angle=100.0)
    ajoute(boulons(), "ROUE_BOULONS", "Trois boulons de 1/4 in qui assemblent les deux demi-jantes : têtes et écrous douze pans, rondelles, touches bleues de contrôle du serrage", "[C] [D]", "BOULONS", densite=1.4)
    ajoute(valve(), "ROUE_VALVE", "Valve de gonflage et son bouchon jaune", "[C] [P]", "VALVE", densite=1.4)
    ajoute(masses(), "ROUE_MASSES", "Trois masses d'équilibrage collées au mastic dans la gorge de la demi-jante intérieure", "[C]", "JANTE_G", angle=75.0)
    ajoute(joint(), "ROUE_JOINT", "Joint torique d'étanchéité entre les deux demi-jantes : le pneu est sans chambre", "[C] [O]", "JOINT", densite=.6)
    ajoute(roulement(1), "ROUE_ROULEMENT_INT", "Roulement conique côté fourche, avec son joint de graisse noir et son jonc d'arrêt", "[D] [V] ; intérieur [E]", "ROUL_G")
    ajoute(roulement(-1), "ROUE_ROULEMENT_EXT", "Roulement conique côté droit, avec son joint de graisse et son jonc d'arrêt", "[D] [P] ; intérieur [E]", "ROUL_D")
    ajoute(pneu(), "ROUE_PNEU", "Pneu Goodyear Flight Eagle 5.00-5 à 10 plis, sans chambre : trois nervures, deux rainures", "[P] [O] ; bas des flancs et intérieur [E]", "PNEU")
    ajoute(somme([lettres_pneu(1), lettres_pneu(-1)]), "ROUE_LETTRES_PNEU", "Inscriptions moulées des deux flancs du pneu : marque, modèle, taille, nombre de plis", "[P] [V] ; petit texte : teneur [O], place [E]", "PNEU", True, angle=60.0)
    ajoute(barbes(), "ROUE_BARBES", "Barbes de moulage du pneu : fins poils de gomme laissés par les évents du moule", "[P] [V]", "PNEU", True, niv=1)
    S = [q for q, _ in LEVRE + SIEGE[:1]]; ajoute(bande(S, .11, .40, 148.0, .55, "rouge_brique").T(FACE[-1]), "ROUE_REPERE_JANTE", "Repère rouge de glissement, partie peinte sur le rebord de la jante", "[P] TBM 960 n° 1469 : place par rapport à la valve ; largeur [E]", "JANTE_D", densite=.8, angle=50.0)
    S = NOEUDS[3:][::-1]; ajoute(bande(S, .03, .62, 148.0, .55, "rouge_brique").T(FACE[-1]), "ROUE_REPERE_PNEU", "Repère rouge de glissement, partie peinte sur le pneu, en face de celle de la jante", "[P] TBM 960 n° 1469 : place par rapport à la valve ; largeur [E]", "PNEU", densite=.8, angle=50.0)
    return L
