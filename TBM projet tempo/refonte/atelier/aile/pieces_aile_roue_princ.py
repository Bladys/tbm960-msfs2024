# -*- coding: utf-8 -*-
"""Module roue_princ (train principal gauche) : pneu 18 x 5.5 a 10 plis, jante Parker 40-489 en deux moities, roulements, ecrou et bouchon d'essieu, disque 159-02700, frein Parker 30-311.

Repere de la roue : origine sur l'axe, dans le plan de joint des deux demi-jantes ; X vers l'arriere, Y vers le haut, Z vers l'exterieur (fourche et frein). Vu de l'exterieur de l'avion, les angles sont ceux d'un dessin ordinaire.
Les demi-jantes sont decrites dans le repere du dessin Parker (tirants a 15 degres + 60 k), tourne ensuite de CALE autour de Z.
Repere d'une face (p, q, s), pour les lettres et les marques : p vers le haut, q vers la gauche de l'observateur, s vers lui ; angle horaire phi, 0 = haut.

Sources : [O] plans Parker AWBPC0001 et SB7109, vues isometriques redressees puis mesurees au trait (rayons et profondeurs) ; [P] photo Daher « trappe basse » b, vrai 960, camera calee ; N961PG et N11MA, cote fuselage ; N101NX, frein et cles d'une jambe deposee."""
import math, os, hashlib, inspect
import numpy as np
import bpy, bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt
from geo import *
from formes import *
import fonte as fd
from fonte import boule, capsule, cylindre, pave, prisme, tourne, plan as demi_espace, union, moins, inter, coule
import cotes_aile as G

XJ, YE, AE = float(G.ROUE_X["joint"]), float(G.ESSIEU[1]), float(G.ESSIEU[2])
ROUE = repere((XJ, YE, AE), (1, 0, 0), (0, 0, -1))       # repere de la roue -> H
CALE = 52.0                                              # angle du dessin Parker, roue au repos : met la valve a 264 deg de la photo b, en face d'une petite fenetre [P]
JANTE = ROUE @ rot("Z", CALE)
FACE = {1: np.array([[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]]), -1: np.array([[0, 1, 0, 0], [1, 0, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1.0]])}      # repere d'une face -> repere de la roue ; 1 : exterieur, -1 : fuselage
ZR = (1.86 - 2.39) / 2                                   # milieu des faces de rebord = milieu du pneu : x 76,435 [O]
JEU = .012                                               # entre deux pieces posees l'une contre l'autre
RT, T_TIRANTS = 3.0, [15.0 + 60 * k for k in range(6)]   # cercle de 6,0 in [O]
T_CLES = [5.1 + 40 * k for k in range(9)]                # milieu des neuf encoches de la couronne [O]


# ================================================================== revolution a segments variables, faces planes, lettres (outils de la roue avant)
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
    """Face plane a trous dans le plan z ; la premiere boucle est le contour. Triangulation de Delaunay contrainte : aucun point du bord n'est saute."""
    plat = [tuple(q) for b in boucles for q in b]; E, k = [], 0
    for b in boucles: E += [(k + i, k + (i + 1) % len(b)) for i in range(len(b))]; k += len(b)
    v, _, F, orig, _, _ = delaunay_2d_cdt([Vector(q) for q in plat], E, [], 0, 1e-7); num = [o[0] if o else None for o in orig]; A = np.array(plat); a, b = A[[e[0] for e in E]], A[[e[1] for e in E]]; T = []
    for f in F:
        f = [num[i] for i in f]
        if None in f or len(set(f)) < 3: raise ValueError("contours croises dans plan() : z = %.3f" % z)
        c = A[f].mean(0); h = (a[:, 1] > c[1]) != (b[:, 1] > c[1]); x = a[h, 0] + (c[1] - a[h, 1]) * (b[h, 0] - a[h, 0]) / (b[h, 1] - a[h, 1])
        if np.count_nonzero(x > c[0]) % 2: T.append(tuple(f))
    return Piece().ajoute([(x, y, z) for x, y in plat], T, [[(plat[i][0] + dec, plat[i][1]) for i in f] for f in T], fin)


def paroi(A, za, B, zb, fin, dec=0.0):
    """Bande entre deux boucles de meme nombre de points."""
    n = len(A); F, UV = [], []; u = [0.0]
    for i in range(n): u.append(u[-1] + math.dist(A[i], A[(i + 1) % n]))
    l = max(math.hypot(zb - za, math.dist(A[0], B[0])), .01)
    for i in range(n):
        j = (i + 1) % n; F.append((i, j, n + j, n + i)); UV.append([(dec + u[i], 0), (dec + u[i + 1], 0), (dec + u[i + 1], l), (dec + u[i], l)])
    return Piece().ajoute([(x, y, za) for x, y in A] + [(x, y, zb) for x, y in B], F, UV, fin)


def _surface(P):
    """Interpole une demi-section [(s, r)] : r -> (s, normale (ns, nr)), normale lissee sur 0,12 in."""
    Q = sorted((r, s) for s, r in P); R, S = np.array(Q).T; f = lambda r: float(np.interp(r, R, S))

    def g(r, lisse_=True):
        e = .06 if lisse_ else 1e-3; a = math.atan2(-(f(r + e) - f(r - e)), 2 * e); return f(r), (math.cos(a), math.sin(a))
    return g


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
    "-": (.26, [[(0, .48), (.26, .48)]]), ".": (.16, [[(0, .07), (.16, .07)]]), " ": (.42, []),
    "X": (.56, [[(0, 0), (.56, 1)], [(0, 1), (.56, 0)]]), "8": (.52, [[(.26, .53), (.06, .74), (.16, 1), (.36, 1), (.46, .74), (.26, .53), (.52, .26), (.38, 0), (.14, 0), (0, .26), (.26, .53)]])}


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


def _ovale(cx, cy, a, b, n, d0=-180.0, d1=180.0, p=2.35):
    """Ovale un peu carre, comme les O moules du flanc."""
    plein = abs(d1 - d0) >= 360; T = [math.radians(d0 + (d1 - d0) * i / (n if plein else n - 1)) for i in range(n)]; s = lambda v: math.copysign(abs(v) ** (2 / p), v)
    return [(cx + a * s(math.cos(t)), cy + b * s(math.sin(t))) for t in T]


_O = (_ovale(.625, .5, .625, .5, 20), [_ovale(.625, .5, .215, .26, 10)])
GRASSES = {
    "G": ([(1.25, .28), (1.25, .55), (.66, .55), (.66, .38), (.84, .38)] + _ovale(.625, .5, .205, .26, 9, 300, 60) + [(.86, .64), (1.24, .64)] + _ovale(.625, .5, .625, .5, 22, 42, 310), []), "O": _O,
    "D": ([(0, 0)] + _ovale(.74, .5, .49, .5, 13, -90, 90) + [(0, 1)], [[(.42, .25)] + _ovale(.60, .5, .20, .25, 9, -90, 90) + [(.42, .75)]]),
    "Y": ([(.31, 0), (.92, 0), (.92, .40), (1.23, .84), (1.23, 1), (.78, 1), (.78, .86), (.69, .68), (.60, .86), (.60, 1), (0, 1), (0, .84), (.31, .40)], []),
    "E": ([(0, 0), (1.2, 0), (1.2, .23), (.50, .23), (.50, .40), (1.0, .40), (1.0, .60), (.50, .60), (.50, .77), (1.2, .77), (1.2, 1), (0, 1)], []),
    "A": ([(0, 0), (.60, 0), (.60, .15), (.49, .15), (.54, .25), (1.01, .25), (1.06, .15), (.95, .15), (.95, 0), (1.55, 0), (1.55, .15), (1.43, .15), (1.06, 1), (.48, 1), (.12, .15), (0, .15)], [[(.63, .44), (.91, .44), (.79, .74), (.75, .74)]]),
    "R": ([(0, 0), (.62, 0), (.62, .15), (.53, .15), (.53, .35), (.70, .35), (.90, 0), (1.5, 0), (1.5, .15), (1.37, .15), (1.23, .41), (1.40, .57), (1.40, .83), (1.16, 1), (0, 1), (0, .85), (.10, .85), (.10, .15), (0, .15)], [[(.53, .56), (.84, .56), (.92, .67), (.84, .78), (.53, .78)]]),
    "*": ([(-.71, .14), (-.58, -.04), (-.30, .10), (.09, .43), (.25, .58), (.24, .72), (.48, .78), (.42, .88), (.68, .93), (.62, 1.01), (.88, 1.08), (.76, 1.13), (-.10, 1.12), (-.38, .82), (-.60, .47)], [])}      # pied aile, deja penche, centre en u = 0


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


# ================================================================== petits assemblages de faces
def tourne2(P, a):
    c, s = math.cos(a * RAD), math.sin(a * RAD); return [(x * c - y * s, x * s + y * c) for x, y in P]


def bande_ouverte(A, B, fin, dec=0.0, ferme=False):
    """Bande entre deux lignes de points 3D de meme longueur ; les faces nulles sont sautees."""
    A, B = np.asarray(A, float), np.asarray(B, float); n = len(A); u = np.r_[0, np.cumsum(np.linalg.norm(np.roll(A, -1, 0) - A, axis=1))]; h = float(np.linalg.norm(A - B, axis=1).max()); F, UV = [], []
    for i in range(n if ferme else n - 1):
        j = (i + 1) % n; q = [(i, u[i], 0.0), (j, u[i + 1], 0.0), (n + j, u[i + 1], h), (n + i, u[i], h)]; P = [(A[k] if k < n else B[k - n]) for k, _, _ in q]; g = [k for k in range(4) if np.linalg.norm(P[k] - P[k - 1]) > 1e-6]
        if len(g) > 2: F.append(tuple(q[k][0] for k in g)); UV.append([(dec + q[k][1], q[k][2]) for k in g])
    return propre(Piece().ajoute(np.vstack([A, B]), F, UV, fin))


def polygone(P, fin, dec=0.0):
    """Face plane quelconque, donnee par son contour 3D."""
    P = np.asarray(P, float); o = P.mean(0); n = np.zeros(3)
    for a, b in zip(P, np.roll(P, -1, 0)): n += np.cross(a - o, b - o)
    n = norme(n); x = norme(P[1] - P[0]); y = np.cross(n, x); q = [((v - o) @ x, (v - o) @ y) for v in P]; return Piece().ajoute(P, [tuple(range(len(P)))], [[(a + dec, b) for a, b in q]], fin)


def decale(C, w):
    """Contour ferme (sens direct) agrandi de w, une largeur par sommet."""
    P = np.asarray(C, float); e = np.roll(P, -1, 0) - P; e /= np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]; n = np.stack([e[:, 1], -e[:, 0]], 1); m = n + np.roll(n, 1, 0); m /= np.maximum((m * n).sum(1), .45)[:, None]
    return [tuple(q) for q in P + m * np.broadcast_to(np.asarray(w, float), len(P))[:, None]]


def z3(P, z): z = np.broadcast_to(z, len(P)); return [(x, y, float(h)) for (x, y), h in zip(P, z)]
def sym(P): return [(x, -y) for x, y in P[::-1]] + [(x, y) for x, y in P if y > 1e-9]                      # demi-contour donne depuis l'axe de la fenetre -> contour entier, dans le sens direct


# ================================================================== 1. pneu
_CP = np.array(courbe([(w, r) for r, w in G.PNEU[::-1]], 14, ferme=False))                                   # G.PNEU lisse : (demi-largeur, rayon) du milieu de la bande au talon
_KP = int(np.argmin(np.abs(_CP[:, 1] - 8.1))); r_bande = lambda w: float(np.interp(w, _CP[:_KP, 0], _CP[:_KP, 1])); w_flanc = lambda r: float(np.interp(r, _CP[_KP - 14:, 1][::-1], _CP[_KP - 14:, 0][::-1]))
RAINURES, CREUX = ((.53, .135), (1.63, .125)), .27        # quatre rainures : milieu, demi-largeur ; profondeur [P] bande deroulee de la photo b
NB, NF, NE, NT = 60, 60, 44, 20                           # segments : bande de roulement (fleche .31 mm), flanc cote fuselage, flanc cote porte et fourche, talons et cavite


def profil_pneu():
    """Demi-section du pneu gonfle, rond : [(demi-largeur, rayon, segments)] du milieu de la bande a la pointe du talon, puis la cavite [E]"""
    P = []
    for m, e in RAINURES: P += [(m - e, r_bande(m - e), NB), (m - e + .035, r_bande(m) - CREUX, NB), (m + e - .035, r_bande(m) - CREUX, NB), (m + e, r_bande(m + e), NB)]
    P += [(w, r_bande(w), NB) for w in (2.05, 2.32)] + [(w_flanc(r), r, n) for r, n in ((8.10, NB), (7.82, NB), (7.60, NF))] + [(w_flanc(7.5) + .032, 7.50, NF)] + [(w_flanc(r), r, NF) for r in (7.40, 6.9, 6.3, 5.6, 5.05)]      # cordon du flanc a 7,5 [P]
    return P, [(2.095, 4.72, NF), (2.11, 4.42, NT), (2.08, 4.15, NT), (1.25, 4.045, NT)], [(2.30, 6.4, NT), (1.90, 8.02, NT)]


def pneu():
    e, t, c = profil_pneu(); D = [(q, 0) for q in e + t] + [(q, 1) for q in c]; D = [((w, r, NE if n == NF and r < 7.7 else n), z) for (w, r, n), z in D if r != 5.6] + [((-w, r, n), z) for (w, r, n), z in D[::-1]]; k = len(D); P = [(w, r) for (w, r, _), _ in D]; N = [n for (_, _, n), _ in D]; fins = []
    for i in range(k):
        (x0, r0), (x1, r1) = P[i], P[(i + 1) % k]; xm, rm = abs(x0 + x1) / 2, (r0 + r1) / 2; creux = any(abs(xm - m) < b + .001 for m, b in RAINURES)
        fins.append("interieur_noir" if D[i][1] or D[(i + 1) % k][1] else "pneu_use" if rm > 8.38 and (not creux or i == k - 1) else "pneu")
    return tournee(P, N, fins, ferme=True, repet=2, uniques=("pneu", "pneu_use")).T(tra(0, 0, ZR))


FLANC = _surface([(w_flanc(r), r) for r in (5.05, 5.6, 6.3, 6.9, 7.4)])


def lettres_pneu(c):
    """GOODYEAR en lettres penchees, places et hauteurs relevees sur le flanc deroule de la photo b [P] ; petit texte : place [P], teneur [O] ; cote exterieur identique [E]"""
    R = Relief(FLANC, "pneu"); H, rc, pente = .60, 6.80, .27
    for ch, d in zip("GOODYEAR", (13.0, 23.0, 32.0, 41.0, 50.5, 59.5, 69.0, 78.0)):
        ext, trous = GRASSES[ch]; w = max(x for x, _ in ext); m = lambda P: [((x - w / 2 + pente * (y - .5)) * H * .92, (y - .5) * H) for x, y in P]; R.plate(m(ext), [m(t) for t in trous], d, rc, .028)
    if c > 0: return R.p.T(tra(0, 0, ZR) @ FACE[c])                       # le petit texte ne sert que du cote que l'on voit : l'autre flanc est contre la fourche et la porte
    R.traits("18 X 5.5", .21, 6.86, -48.5, -33.0, .022, .020); R.traits("10 PR", .19, 6.42, -58.0, -48.0, .021, .019); R.traits("TUBELESS", .19, 6.42, -43.5, -27.5, .021, .019)
    return R.p.T(tra(0, 0, ZR) @ FACE[c])


# ================================================================== 2. demi-jante cote fuselage (161/162 : celle qui porte la valve)
F = "jante_grise"; LV = "jante_levre"                     # peinture gris brun satinee, .4 fois la clarte de la porte blanche ; levre plus claire [M] photo Daher b
ZS, ZPO, ZF, RH = -.25, -.83, -1.16, 1.72                 # face des bras cote joint, fond du moyeu et des petites poches, face du voile cote fuselage, pied du moyeu [O]
COTE = [(2.60, 1.005), (2.27, 1.10), (2.08, 1.03), (1.95, .985)]; PIED = [(1.80, .86), (1.68, .75)]; BOUT, POINTE = (1.86, 1.005), 2.096      # bord d'un bras, repere de la fenetre (axe x au milieu) [O] contour superpose des trois secteurs
GRANDE, GRANDE_F = [(3.41, 0), (3.402, .24), (3.375, .45), (3.345, .625), (3.30, .77), (3.235, .868), (3.15, .925), (3.03, .945), (2.90, .945)], [(3.505, 0), (3.495, .25), (3.465, .47), (3.433, .65), (3.385, .80), (3.31, .902), (3.21, .965), (3.07, .988), (2.92, .985)]      # fenetre a 45, 165, 285 deg : cote joint, cote fuselage
PETITE = [(3.005, 0), (2.985, .30), (2.955, .53), (3.035, .66), (3.005, .87), (2.87, .985)]      # a 105, 225, 345 deg : poche ouverte cote joint [O]
moyeu_pt = lambda a, r=RH: polaire(r, a)
OVALE = [(2.14 + .285 * math.copysign(abs(math.cos(t)) ** .88, math.cos(t)), .56 * math.copysign(abs(math.sin(t)) ** .88, math.sin(t))) for t in np.linspace(0, 2 * math.pi, 22, endpoint=False)]      # petites fenetres vues du fuselage : trou ovale de r 1,86 a 2,42 [P] photo b, face du voile redressee
CUVETTE = [(-2.93, 4.705), (-2.81, 4.685), (-2.71, 4.53), (-2.54, 4.466), (-2.53, 4.04), (-2.43, 3.93), (-2.14, 3.815), (-1.36, 3.585)]      # cote fuselage, de la levre au voile : bourrelet, creux sombre (r 4,466, 0,40 derriere la levre), marche plate, arete claire (r 4,04) [P] photo b deroulee


def jante_int():
    """Voile a six bras : trois grandes fenetres traversantes, trois poches dont le fond est perce d'un trou ovale"""
    N = 48; n0 = 24; H = 36; K = 64; p = tournee([(ZS, 3.594), (-JEU / 2, 3.76), (-JEU / 2, 3.862), (-1.20, 3.85), (-1.60, 4.0), (-2.29, 4.025), (-2.39, 4.13), (-2.39, 4.45), (-2.465, 4.70), (-2.61, 4.845), (-2.78, 4.88), (-2.885, 4.88), (-2.93, 4.84)] + CUVETTE + [(ZF, 3.562)],
                                  [n0] * 8 + [K] * 12 + [N] * 2, [F] * 9 + [LV] * 5 + [F] * 7, seuil=40)      # K : la levre, la marche et le haut du cone, ronds a 25 cm ; le passage a N se fait sur le cone lisse
    p = p + tournee([(ZF, RH), (-1.28, 1.60), (-2.36, 1.50), (-2.41, 1.455), (-2.41, 1.345), (-2.08, 1.283), (-2.08, 1.072), (ZPO, 1.072)], [48] + [H] * 3 + [24] * 4, [F] * 4 + ["alu_brut"] * 3, seuil=40, dec0=20000)
    etoile, largeur, haut, fond, trous, trous_f = [], [], [], [], [], []; m_ = lambda P: [(x, -y) for x, y in P]
    for k in range(6):
        c = 45 + 60 * k; T = lambda P: tourne2(P, c); grand = k % 2 == 0; dec = 30000 + 200 * k; ha = T(sym((GRANDE if grand else PETITE) + COTE)); arc = [moyeu_pt(c + a) for a in np.arange(-22.5, 22.6, 7.5)]; h = z3(ha, ZS); n = len(ha)
        haut += ha + [T([BOUT])[0], polaire(POINTE, c + 30), tourne2(m_([BOUT]), c + 60)[0]]
        if grand:
            demi = GRANDE_F + COTE + PIED; w = [.045] * (len(demi) - 2) + [.035, .018]; w = w[:0:-1] + w; C = T(sym(demi)); m0, m1 = arc[0], arc[-1]; etoile += [m0] + C + [m1]; largeur += [0] + w + [0]
            fond += T(m_([COTE[-1], PIED[0], PIED[1]])) + arc + T([PIED[1], PIED[0], COTE[-1]]); b = z3(C, [ZF + v for v in w]); q = len(b); p = p + bande_ouverte(h[1:n - 1], b[3:q - 3], F, dec)      # parois de la fenetre
            for h0, h1, b0, b1 in ((h[1], h[0], b[3], b[2]), (h[-2], h[-1], b[-4], b[-3])): p = p + polygone([h0, h1, (*h1[:2], ZPO), b1, b0], F, dec + 60)
            for a, zz in (([m0, *C[:3]], [ZF, *[v[2] for v in b[:3]]]), ([*C[-3:], m1], [*[v[2] for v in b[-3:]], ZF])): p = p + bande_ouverte(z3(a, ZPO), z3(a, zz), F, dec + 70)      # pied du bras, sous le fond du moyeu
            p = p + bande_ouverte(z3(arc, ZPO), z3(arc, ZF), F, dec + 80)
        else:
            etoile += [moyeu_pt(c + a) for a in np.arange(-30, 30.1, 7.5)]; largeur += [0] * 9; fond += ha; p = p + bande_ouverte(h, z3(ha, ZPO), F, dec)
            o = T(OVALE); e = T([(2.14 + (x - 2.14) * 1.20, y * 1.10) for x, y in OVALE]); trous.append(o); trous_f.append(e); p = p + bande_ouverte(z3(o, ZPO), z3(o, ZF + .07), F, dec + 30, True) + bande_ouverte(z3(o, ZF + .07), z3(e, ZF), F, dec + 45, True)
        fond += [T([BOUT])[0], polaire(POINTE, c + 30), tourne2(m_([BOUT]), c + 60)[0]]
        e = [T(COTE[-1:])[0], T([BOUT])[0], polaire(POINTE, c + 30), *tourne2(m_([BOUT, COTE[-1]]), c + 60)]; p = p + bande_ouverte(z3(e, ZS), z3(e, ZPO), F, dec + 85)
    ch = decale(etoile, largeur); p = p + bande_ouverte(z3(ch, ZF), z3(etoile, [ZF + v for v in largeur]), F, 32000, True)
    bos = [boucle(.41, 12, *polaire(RT, t)) for t in T_TIRANTS]
    p = p + plan([boucle(3.562, N), ch] + bos + trous_f, ZF, F, 34000) + plan([boucle(3.594, n0), haut], ZS, F, 35000) + plan([fond, boucle(1.072, 24)] + trous, ZPO, F, 36000)
    for i, t in enumerate(T_TIRANTS): s = boucle(.375, 12, *polaire(RT, t)); p = p + paroi(bos[i], ZF, s, -1.36, F, 37000 + 20 * i) + plan([s], -1.36, F, 38000 + 5 * i)      # bossages sous les ecrous
    return lisse(p, 40)


# ================================================================== 3. demi-jante cote frein, sa couronne a dix-huit tenons
ZW, ZB, R_E, R_I = .671, ZS + JEU, 4.84, 4.65             # face du voile, dos du voile (emboite dans l'autre moitie), rayons de la couronne [O]
FENETRE = [(3.505, 0), (3.45, .62), (3.31, 1.09), (3.10, 1.155), (2.62, .98), (2.24, 1.01), (2.14, .85), (2.07, .40)]      # six fenetres pareilles [O], contour allege : ce cote est cache par le disque
TENONS = [(-20, 2.46), (-15.5, 2.47), (-12.9, 2.56), (-11.5, 2.72), (-10.74, 2.90), (-4.71, 2.90), (-4.71, 2.35), (4.71, 2.35), (4.71, 2.90), (10.74, 2.90), (11.5, 2.72), (12.9, 2.56), (15.5, 2.47), (20, 2.46)]      # bord de la couronne autour d'une encoche : (degres, z) [O]


def jante_ext():
    N, nb, n0 = 72, 36, 24; dph = T_CLES[0] % 5; c, s_ = math.cos(dph * RAD), math.sin(dph * RAD); M = np.array([[c, -s_, 0, 0], [s_, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]])      # double precision : ces anneaux se soudent aux secteurs de la couronne
    p = tournee([(ZB, 3.582), (JEU / 2, 3.748), (JEU / 2, 3.874), (.75, 3.93), (1.76, 4.025), (1.86, 4.13), (1.86, 4.45), (1.93, 4.70), (2.04, R_E)], [n0] * 6 + [nb, N, N], F, seuil=40).T(M)
    p = p + tournee([(2.30, R_I), (2.065, 4.39), (2.065, 4.18), (1.66, 3.80), (.74, 3.70), (ZW, 3.56)], [N] + [nb] * 5, F, seuil=40, dec0=10000).T(M)
    p = p + tournee([(ZW, 1.98), (.76, 1.72), (1.80, 1.515), (1.868, 1.45), (1.868, 1.334), (1.40, 1.30), (1.40, 1.073), (ZB, 1.073)], [24] * 8, [F] * 4 + ["alu_brut"] * 3, seuil=40, dec0=20000)
    for k, t0 in enumerate(T_CLES):                                                                         # couronne : deux parois et une tranche par secteur de 40 degres
        B = [(a, 0) for a in range(-20, 21, 5)] + TENONS[::-1]
        for r, z0, dec in ((R_E, 2.04, 30000), (R_I, 2.30, 31000)):
            q = plan([[(a * RAD * r, z or z0) for a, z in B]], 0, F, dec + 40 * k); q.v = np.array([(*polaire(r, t0 + a), z or z0) for a, z in B]); p = p + q
        p = p + bande_ouverte([(*polaire(R_E, t0 + a), z) for a, z in TENONS], [(*polaire(R_I, t0 + a), z) for a, z in TENONS], F, 32000 + 40 * k)
    W = [tourne2(FENETRE + [(x, -y) for x, y in FENETRE[:0:-1]], 45 + 60 * k) for k in range(6)]
    p = p + plan([boucle(3.56, nb, t0=dph), boucle(1.98, 24)] + W, ZW, F, 40000) + plan([boucle(3.582, n0, t0=dph), boucle(1.073, 24)] + W, ZB, F, 41000)
    for k in range(6): p = p + bande_ouverte(z3(W[k], ZW), z3(W[k], ZB), F, 43000 + 40 * k, True)
    return lisse(p, 40)


# ================================================================== 4. tirants, cles, vis et fil a freiner
def etoile12(z0, z1, re, ri, fin, trou=None):
    """couronne a douze pointes"""
    C = [polaire(re if i % 2 == 0 else ri, 15 * i) for i in range(24)]; return paroi(C, z0, C, z1, fin) + plan([C] + ([trou] if trou else []), z1, fin, 5) + plan([C], z0, fin, 8)


def tirants():
    """Six tirants de 3/8 in : la tete cote frein, cachee par le disque et les garnitures, n'est pas faite ; rondelle et ecrou sombres a douze pointes cote fuselage, bout beige dore du filet a 1,1 in derriere la levre [O] [P]"""
    w = "ecrou_sombre"; q = revolution([(-1.345, 0), (-1.345, .325), (-1.395, .325), (-1.41, .31), (-1.41, 0)], 18, w, seuil=30) + etoile12(-1.70, -1.39, .262, .222, w) + revolution([(-1.68, 0), (-1.68, .186), (-1.85, .186), (-1.88, .155), (-1.88, 0)], 12, "cadmium_pale", seuil=40)
    return somme([q.T(tra(*polaire(RT, t)) @ rot("Z", t + 8)) for t in T_TIRANTS])


EP_CLE, T_VIS = .125, 7.72                                # epaisseur d'une cle ; vis au milieu du tenon


def cles():
    """Dix-huit cles d'acier coiffant les tenons, de part et d'autre de chaque encoche [P] N101NX [O] ; la languette du disque (.51) y passe avec .012 de jeu"""
    e = .39; C = [(e - EP_CLE, 2.372), (e + .02, 2.372), (e + .02, 2.88), (.915, 2.88), (.915, 2.945), (.90, 2.965), (e - EP_CLE + .035, 2.965), (e - EP_CLE, 2.93)]; q = Piece()
    for s in (1, -1): q = q + extrusion([(s * y, z) for y, z in C], 4.615, 4.875, fin="inox").T(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    return somme([q.T(rot("Z", t)) for t in T_CLES])


def vis_cles():
    """Vis radiales des cles, tete six pans percee, tenues par un fil a freiner qui fait le tour [P] N101NX"""
    s = revolution([(-.01, .142), (.125, .142), (.145, .118), (.145, 0)], 6, "cadmium_jaune", seuil=20); q = Piece(); A = []      # dorees [P] photo Daher d
    for t in T_CLES:
        for a in (-T_VIS, T_VIS): q = q + s.T(repere((*polaire(R_E, t + a), 2.60), (*polaire(1, t + a), 0), (0, 0, 1)) @ rot("Z", 17 * a))
        for a, z, r in ((-T_VIS, 2.60, 4.985), (-T_VIS + 2.6, 2.44, 4.925), (T_VIS - 2.6, 2.44, 4.925), (T_VIS, 2.60, 4.985), (T_VIS + 4, 2.44, 4.925), (40 - T_VIS - 4, 2.44, 4.925)): A.append((*polaire(r, t + a), z))
    return q, balaye(np.array(A), .017, 3, "inox")


# ================================================================== 5. disque 159-02700
Z_DISQUE = (2.37, 2.75)                                   # x 79,07 a 79,45 : les languettes tournent dans les encoches de la couronne [O] ; G.ROUE_X["disque"] le mettait dans le voile


def trou_serrure(r_bord, r_trou, r0, demi, n, a):
    """Fente radiale terminee par un trou rond, ouverte sur le bord : points dans le sens direct du contour exterieur, au droit de l'angle a."""
    t = math.degrees(math.asin(demi / r0)); C = [(r_bord, -demi)] + [(r_trou + r0 * math.cos(b * RAD), r0 * math.sin(b * RAD)) for b in np.linspace(-t, t - 360, n + 1)] + [(r_bord, demi)]; return tourne2(C, a)


def disque():
    """Neuf languettes au droit des encoches, neuf fentes en trou de serrure a mi-chemin [O] ; les lamages des trous, caches par les garnitures, ne sont pas faits"""
    r, C = 4.53, []; s, a = "disque_acier", "acier_sombre"
    for t in T_CLES: C += [polaire(r, t - 19.3), polaire(r, t - 11.7)] + tourne2([(4.515, -.325), (4.60, -.255), (4.85, -.255), (4.85, .255), (4.60, .255), (4.515, .325)], t) + [polaire(r, t + 11.7), polaire(r, t + 19.3)] + trou_serrure(r - .004, 3.56, .14, .04, 7, t + 20)
    b = boucle(2.80, 36); z0, z1 = Z_DISQUE; return lisse(plan([C, b], z0, s) + plan([C, b], z1, s, 20) + paroi(C, z0, C, z1, a, 100) + paroi(b, z0, b, z1, a, 40), 40)


# ================================================================== 6. frein : plateau de reaction, garnitures, plateau de pression
X_FREIN = 80.83                                           # face du corps de frein ; empilement des plans Parker cale sur la fourche de G [O]
ZQ = X_FREIN - XJ                                         # z du corps -> repere de la roue
Z_PLATEAU, Z_PRESSION = (2.11, 2.24), (2.87, 3.00)
BLOCS = [(2.80, -.45), (2.80, .45), (4.29, .745), (4.45, .60), (4.45, -.60), (4.29, -.745)]      # garniture, 16 par face [O], coins allegés


def plateau():
    """Plateau de reaction et tube de couple, boulonnes au corps par six vis [O] ; forme du tube simplifiee"""
    p = revolution([(2.11, 2.09), (2.11, 4.34), (2.15, 4.40), (2.24, 4.475), (2.24, 2.74), (2.42, 2.36), (3.038, 2.34), (3.038, 1.84), (2.93, 1.84), (2.93, 2.09)], 24, "acier_phosphate", ferme=True, seuil=40)
    for t in (72, 162, 252, 342): p = p + boite((2.30, 2.67), (-.22, .22), (2.44, 3.02), "acier_nu").T(rot("Z", t))       # cles du tube, qui guident le plateau de pression [O]
    return p


def garnitures(): return somme([extrusion(BLOCS, a, b, fin="garniture_frein").T(rot("Z", 22.5 * k)) for a, b in ((2.225, 2.355), (2.763, 2.885)) for k in range(16)])


def pression():
    """Plateau de pression : quatre fentes radiales en trou de serrure ; rivets des garnitures, seulement ceux que le corps ne cache pas [O]"""
    C = []; a, b = Z_PRESSION
    for k in range(4): t = 10.5 + 90 * k; C += [polaire(4.51, t - 90 + d) for d in np.linspace(1.4, 88.6, 10)] + trou_serrure(4.506, 3.65, .155, .045, 7, t)
    i = boucle(2.74, 36); f = "acier_phosphate"; p = plan([C, i], a, f) + plan([C, i], b, f, 20) + paroi(C, a, C, b, f, 40) + paroi(i, a, i, b, f, 80); r = revolution([(b - .01, 0), (b - .01, .165), (b + .012, .15), (b + .012, 0)], 7, "bronze"); return p + somme([r.T(tra(*polaire(4.13, t))) for t in (67.5, 90, 112.5, -22.5, -45, -67.5, -112.5, -135, -157.5)])


# ================================================================== 7. corps du frein, fonderie
def _aretes(f, V, F, pas, tours=3):
    n = len(V)
    for _ in range(tours):
        C = fd._projette(f, V[F].mean(1), 2, pas); N = fd.gradient(f, C, .003); d = (N * C).sum(1); A = np.zeros((n, 3, 3)); b = np.zeros((n, 3)); k = np.bincount(F.ravel(), minlength=n).astype(float)
        for i in range(3):
            for p in range(3):
                b[:, p] += np.bincount(F[:, i], N[:, p] * d, n)
                for q in range(3): A[:, p, q] += np.bincount(F[:, i], N[:, p] * N[:, q], n)
        l = .02 * np.maximum(k, 1); A[:, [0, 1, 2], [0, 1, 2]] += l[:, None]; W = np.linalg.solve(A, (b + l[:, None] * V)[..., None])[..., 0]; Q = W - V; m = np.linalg.norm(Q, axis=1, keepdims=True); V = V + Q * np.minimum(1, .7 * pas / np.maximum(m, 1e-9))
    return V


def _ferme(V, F):
    """soude les levres des fentes laissees par les facettes nulles, rebouche le reste, garde les grandes coques"""
    def bord(F):
        E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); m = len(V); return E[~np.isin(E[:, 0] * m + E[:, 1], E[:, 1] * m + E[:, 0])]
    L_ = bord(F)
    if len(L_):
        B = np.unique(L_); d = np.linalg.norm(V[B][:, None] - V[B][None], axis=2); k = np.arange(len(V)); k[B] = B[(d < 1e-3).argmax(1)]; F = k[k][F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 2] != F[:, 0])]
    suite = {int(q): int(p) for p, q in bord(F)}; R = []
    while suite:
        a, p = suite.popitem(); B = [a]
        while p is not None and p != a: B.append(p); p = suite.pop(p, None)
        R += [(B[0], B[n], B[n + 1]) for n in range(1, len(B) - 1)]
    F = np.vstack([F, np.array(R, F.dtype)]) if R else F; e = np.arange(len(V))
    while True:
        m = np.repeat(e[F].min(1), 3); q = e.copy(); np.minimum.at(q, F.ravel(), m); q = q[q]
        if (q == e).all(): break
        e = q
    c = e[F[:, 0]]; u, n = np.unique(c, return_counts=True); F = F[np.isin(c, u[n > .02 * n.max()])]; u, F = np.unique(F, return_inverse=True); return V[u], F.reshape(-1, 3)


def _reduit(f, V, F, n):
    if not n or n >= len(F): return V, F
    me = bpy.data.meshes.new("reduit"); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new("reduit", me); bpy.context.scene.collection.objects.link(o)
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = n / len(F); m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    bm = bmesh.new(); bm.from_mesh(m2); bpy.data.meshes.remove(m2); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-4); bmesh.ops.triangulate(bm, faces=bm.faces); bm.verts.index_update()
    V, F = np.array([v.co for v in bm.verts], float), np.array([[v.index for v in q.verts] for q in bm.faces], np.int64); bm.free(); return fd._projette(f, V, 2, .02), F


def _repare(f, V, F, tours=14):
    """bascule une arete, fond un sommet dans son voisin ou le recentre tant que les faces suivent mieux le champ ensuite"""
    def cout(T):
        Q = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n = np.linalg.norm(Q, axis=1); L_ = np.linalg.norm(np.roll(T, -1, 1) - T, axis=2).max(1); C = T.mean(1); e = np.abs(fd._par_paquets(f, C))
        return L_ * (np.maximum(.93 - (Q * fd.gradient(f, C, .003)).sum(1) / np.maximum(n, 1e-12), 0) + 8 * np.maximum(e - .012, 0) + .6 * np.maximum(1 - n / np.maximum(L_, 1e-9) / .008, 0))
    F = [tuple(int(v) for v in t) for t in F]; c = list(cout(V[np.array(F)])); n0 = len(F)
    for _ in range(tours):
        bord = {(t[k], t[(k + 1) % 3]): i for i, t in enumerate(F) if t for k in range(3)}; tour = {}
        for i, t in enumerate(F):
            for v in t or (): tour.setdefault(v, []).append(i)
        voisins = lambda u: {v for i in tour[u] for v in F[i]} - {u}; L_ = {}; X = []; nv = len(V)
        for i in range(len(F)):
            if F[i] is None or c[i] < .012: continue
            for u in F[i]:
                if (u, -2) not in L_: L_[u, -2] = (tuple(tour[u]), tuple(tuple(nv + len(X) if q == u else q for q in F[m]) for m in tour[u]), (u, *voisins(u))); X.append(V[list(voisins(u))].mean(0))
            for k in range(3):
                a, b, o = F[i][k], F[i][(k + 1) % 3], F[i][(k + 2) % 3]; j = bord.get((b, a))
                if j is None: continue
                d = next(v for v in F[j] if v != a and v != b)
                if (o, d) not in bord and (d, o) not in bord: L_[min(a, b), max(a, b), -1] = ((i, j), ((o, a, d), (d, b, o)), (a, b, o, d))
                if np.linalg.norm(V[a] - V[b]) < .20 and voisins(a) & voisins(b) == {o, d}:
                    for u, v in ((a, b), (b, a)): L_[u, v, 0] = (tuple(tour[u]), tuple(tuple(v if q == u else q for q in F[m]) for m in tour[u] if v not in F[m]), (u, v, o, d))
                    if (min(a, b), max(a, b), 1) not in L_: t = tuple(dict.fromkeys(tour[a] + tour[b])); L_[min(a, b), max(a, b), 1] = (t, tuple(tuple(nv + len(X) if q in (a, b) else q for q in F[m]) for m in t if not (a in F[m] and b in F[m])), (a, b, o, d)); X.append((V[a] + V[b]) / 2)
        if not L_: break
        V = np.vstack([V, fd._projette(f, np.array(X), 3, .03)]); L_ = list(L_.values()); T = [t for q in L_ for t in q[1]]; e = cout(V[np.array(T)]); p = np.cumsum([0] + [len(q[1]) for q in L_]); gain = np.array([sum(c[i] for i in q[0]) - e[p[k]:p[k + 1]].sum() for k, q in enumerate(L_)]); pris = set(); fait = 0
        for k in np.argsort(-gain):
            if gain[k] < .002: break
            vieux, neuf, som = L_[k]; autour = {i for v in som for i in tour[v]} | set(vieux)
            if autour & pris: continue
            pris |= autour; fait += 1; vieux = list(vieux)
            for m, i in enumerate(vieux): F[i], c[i] = (neuf[m], e[p[k] + m]) if m < len(neuf) else (None, 0)
        if not fait: break
    F = np.array([t for t in F if t], np.int64); print("   fonte reparee : %d faces ramenees a %d, ecart restant %.2f" % (n0, len(F), sum(c)), flush=True); u, F = np.unique(F, return_inverse=True); return V[u], F.reshape(-1, 3)



_TRAVAIL = os.environ.get("CACHE_FONTE") or os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "travail", "aile", "roue_princ"))      # maillages deja calcules, seulement pour gagner du temps ; tout se refait sans eux


def forge(fonction, lo, hi, nom, triangles, fin, M, pas=.05, vif=.03):
    """fonction() rend (champ, zones) dans le repere du corps de frein"""
    f, zones = fonction(); cle = hashlib.md5((inspect.getsource(fonction) + repr((lo, hi, triangles, pas, CONTOUR, PORT, AXE_PORT)) + inspect.getsource(_aretes) + inspect.getsource(_repare)).encode()).hexdigest()[:16]
    d = os.path.join(_TRAVAIL, "cache"); fic = os.path.join(d, "%s_%s.npz" % (nom, cle)); m0 = fd.maille

    def m1(f_, lo_, hi_, pas_=.05):
        try:                                                    # plusieurs auteurs construisent ce module en meme temps : lecture et ecriture sans heurt
            with np.load(fic) as z: return z["V"], z["F"]
        except Exception: pass
        V, F = _ferme(*m0(f_, lo_, hi_, pas_)); V, F = _repare(f_, *_reduit(f_, _aretes(f_, V, F, pas_), F, triangles))
        try:
            if os.path.isdir(_TRAVAIL):
                os.makedirs(d, exist_ok=True); t = os.path.join(d, "essai_%d.npz" % os.getpid()); np.savez(t, V=V, F=F); os.replace(t, fic)
                for q in os.listdir(d):
                    if q.startswith(nom + "_") and q != os.path.basename(fic): os.remove(os.path.join(d, q))
        except OSError: pass
        return V, F
    fd.maille = m1
    try: return coule(f, lo, hi, nom, None, fin, M, pas, zones=zones, vif=vif)
    finally: fd.maille = m0


FREIN = ROUE @ tra(0, 0, ZQ)                               # repere du corps : X arriere, Y haut, z = 0 sur sa face exterieure, z < 0 vers la roue
CONTOUR = [(0, -4.16), (.89, -4.16), (1.40, -3.99), (1.64, -3.48), (1.63, -3.20), (3.41, -1.09), (3.81, -1.03), (4.10, -.81), (4.25, -.48), (4.26, -.20), (4.16, .35), (4.02, 1.14), (3.80, 2.43), (3.85, 2.51), (2.245, 3.50), (0, 3.50)]      # demi-contour, symetrique [O]
PORT, AXE_PORT = (3.05, 3.03, -.48), (.525, .851, 0)       # raccords sur les epaules [O]
A_BOULONS, A_PISTONS = (24, -6, -75, -105, 186, 156), (26, -4.5, -75.5, -104.5, 184.5, 154)      # degres, sur r 1,99 et 3,52 [O]


def champ_corps():
    I = np.eye(4); D = CONTOUR; C = adouci(D + [(-x, y) for x, y in D[:0:-1] if x > 0], [0, .0, .25, .25, .12, .10, .25, .25, .25, .3, .5, .5, .06, .12, .12, 0] + [.12, .12, .06, .5, .5, .3, .25, .25, .25, .10, .12, .25, .25, 0][:len([1 for x, y in D[:0:-1] if x > 0])], 15)
    f = prisme(C, I, -1.085, 0, .07); m = lambda x: (lambda g: (lambda Q: g(np.column_stack([np.abs(Q[:, 0]), Q[:, 1], Q[:, 2]]))))(x)      # symetrie gauche-droite
    for a in A_PISTONS[:3]: x, y = polaire(3.52, a); f = union(f, m(cylindre((abs(x), y, -1.085), (abs(x), y, -.06), .95, .06, .74)), r=.05)      # chambres des pistons : cones plus larges au dos [O] contour arriere de la vue Parker
    f = union(f, m(cylindre((4.155, .77, -.97), (4.155, .77, -.23), .36, .05)), r=.10)                                                    # bossages des temoins d'usure
    P, A = np.array(PORT), np.array(AXE_PORT); f = union(f, m(pave(repere(P - .55 * A + (0, 0, -.03), A), 1.10, .96, 1.10, .09)), r=.03)      # raccords, en relief sur la face
    f = union(f, tourne([(-1.95, 0), (-1.95, 1.22), (-1.90, 1.27), (-1.68, 1.47), (-1.44, 1.63), (-1.0, 1.66), (-1.0, 0)], I), r=.08)      # moyeu arriere, sur l'essieu ; [E] cote cache
    f = moins(f, tourne([(.5, 0), (.5, 3.19), (0, 2.80), (-.735, 2.16), (-.875, 1.975), (-.905, 1.85), (-1.03, 1.532), (-1.10, 1.492), (-1.32, 1.491), (-1.514, 1.348), (-1.54, 1.29), (-1.54, 1.075), (-1.43, 1.05), (-1.31, 1.03), (-1.29, 1.0), (-1.29, 0)], I), r=.04)      # cuvette, puis gorge autour du bossage central [O] arcs du dessin
    f = moins(f, prisme([(-1.75, 0), (1.75, 0), (1.75, 4.5), (-1.75, 4.5)], I, -.845, .5, .02), r=.05)                                      # passage de la demi-fourche, 3,5 in
    f = moins(f, cylindre((0, 4.194, -2), (0, 4.194, 1), 1.484, .01), r=.05)                                                               # haut de la paroi arriere, creux
    f = moins(f, m(prisme(adouci([(1.60, 2.05), (2.68, 2.05), (2.68, 3.9), (1.60, 3.9)], [.10, .30, 0, 0]), I, -.25, .5, .02)), r=.03)      # logement des cales
    for a in A_BOULONS: x, y = polaire(1.99, a); f = moins(f, cylindre((x, y, -1.045), (x, y, .3), .30, .02), r=.03)
    f = moins(f, cylindre((0, 0, -2.2), (0, 0, 0), .835, .01), r=.02); f = moins(f, m(cylindre(P + .02 * A, P + .4 * A, .43, .01)), r=.02)
    return f, []


def p_corps(): return forge(champ_corps, (-4.6, -4.3, -2.0), (4.6, 3.75, .25), "ROUEP_FREIN_CORPS", 2650, "frein_gris", FREIN, vif=.09)


# ================================================================== 8. frein : pistons, vis, cales, temoins, raccords (repere du corps)
def pistons():
    q = revolution([(-1.118, 0), (-1.118, .548), (-1.05, .548), (-1.05, 0)], 14, "inox", seuil=30); return somme([q.T(tra(*polaire(3.52, a))) for a in A_PISTONS])


def boulons_frein():
    """six tetes a douze pointes au fond de la cuvette, sur r 1,99 [O]"""
    q = revolution([(-1.056, 0), (-1.056, .25), (-1.012, .25), (-1.012, 0)], 10, "acier_usine") + etoile12(-1.02, -.875, .205, .172, "cadmium_jaune"); return somme([q.T(tra(*polaire(1.99, a)) @ rot("Z", a)) for a in A_BOULONS])


def cales():
    """cales d'acier contre la demi-fourche, chacune tenue par une vis [O] logement ; [E] forme"""
    q = Piece()
    for s in (-1, 1): q = q + boite(sorted((s * 1.685, s * 1.738)), (2.36, 3.42), (-.80, -.18), "acier_usine", .012) + bloc([(s * x, y) for x, y in ((1.70, 2.36), (2.36, 2.36), (2.52, 2.52), (2.52, 3.36), (1.70, 3.36))], -.238, -.178, .012, "acier_usine") + (revolution([(-.19, 0), (-.19, .20), (-.15, .20), (-.15, 0)], 12, "visserie") + six_pans(.28, .13, fin="visserie", z0=-.155, deux_faces=True)).T(tra(s * 2.11, 3.0))
    return q


def temoins():
    """tiges temoins d'usure, au milieu de leurs bossages [O]"""
    q = revolution([(-.32, 0), (-.32, .20), (-.255, .20), (-.255, .10), (-.085, .10), (-.065, .08), (-.065, 0)], 12, "inox", seuil=30); return somme([q.T(tra(s * 4.155, .77)) for s in (-1, 1)])


PORT_AV, PORT_AR = [repere(np.array([s * PORT[0], PORT[1], PORT[2]]), (s * AXE_PORT[0], AXE_PORT[1], 0), (0, 0, 1)) for s in (-1, 1)]
R_FREIN = np.array([-(float(G.RACCORD_FREIN[2]) - AE), float(G.RACCORD_FREIN[1]) - YE, float(G.RACCORD_FREIN[0]) - X_FREIN])      # bout du flexible de la jambe, repere du corps
HAUT = R_FREIN[1] > 3.4                                    # vrai quand le raccord est a sa place de la photo b (h 4,15) ; faux avec la cote actuelle (h 1,3), trop basse


def purgeur():
    """vis de purge au raccord arriere, capuchon de caoutchouc noir"""
    q = six_pans(.62, .20, fin="inox", z0=.0, deux_faces=True) + revolution([(.18, 0), (.18, .20), (.30, .17), (.36, .125), (.60, .115), (.60, 0)], 10, "inox", seuil=30)
    return (q + revolution([(.44, 0), (.44, .19), (.52, .175), (.86, .165), (.95, .11), (.97, 0)], 12, "caoutchouc_noir", seuil=50)).T(PORT_AR)


def bouchon_hydr(): return revolution([(-.02, 0), (-.02, .30), (.06, .30), (.06, 0)], 14, "inox") + six_pans(.44, .20, fin="inox", z0=.05, deux_faces=True)


def _pied_lobe(s):
    """point de l'etrier sous (s, -4.15, -.58) et sa normale : le champ du corps, suivi jusqu'a zero"""
    f, h = champ_corps()[0], 1e-3; P = np.array([s * 1.0, -4.25, -.58])
    for _ in range(12):
        v = np.asarray(f(np.vstack([P, P + np.eye(3) * h, P - np.eye(3) * h])), float).ravel(); n = v[1:4] - v[4:]; n /= np.linalg.norm(n); P = P - v[0] * n
    n[2] = 0; n /= np.linalg.norm(n); return P, n


def bouchons_frein():
    """bouchons des canaux perces : un au pied de chaque lobe bas [E]"""
    b = revolution([(-.05, 0), (-.05, .19), (.055, .19), (.055, 0)], 10, "inox") + revolution([(.045, 0), (.045, .125), (.12, .125), (.12, 0)], 6, "visserie", seuil=20); return (Piece() if HAUT else bouchon_hydr().T(PORT_AV)) + somme([b.T(repere(*_pied_lobe(s), (0, 0, 1))) for s in (-1, 1)])


def coude_frein():
    """Coude bleu : du raccord avant du corps jusqu'au bout du flexible, que la jambe amene par le haut [P] photo b (couleur, place) ; [E] detail"""
    b, R = "silicone_bleu", R_FREIN
    if HAUT: p0 = PORT_AV[:3, 3]; d = PORT_AV[:3, 2]; c = np.array([R[0], R[1] - .46, R[2]]); M = PORT_AV; Q = coude([p0 - d * .05, p0 + d * .30, c, R], [.25, .22])
    else: p0 = np.array([R[0] + .30, R[1] - .40, R[2]]); d = np.array([-1.0, 0, 0]); c = np.array([R[0], R[1] - .40, R[2]]); M = repere(p0, d, (0, 0, 1)); Q = coude([p0 - d * .05, c, R], [.20])
    up = norme(R - c); q = balaye(np.array(Q), .185, 12, b) + six_pans(.60, .17, fin=b, z0=.0, deux_faces=True).T(M) + revolution([(-.03, 0), (-.03, .32), (.02, .32), (.02, 0)], 16, "inox").T(M)
    return q + six_pans(.52, .15, fin=b, z0=-.20, deux_faces=True).T(repere(R, up, (0, 0, 1))) + revolution([(-.07, 0), (-.07, .205), (.10, .205), (.10, 0)], 14, b).T(repere(R, up, (0, 0, 1)))


# ================================================================== 9. essieu cote fuselage : roulements, arret, ecrou, bouchon ; valve
def roulement_int(): return revolution([(-2.275, .772), (-2.275, .94), (-2.25, .95), (-2.25, 1.285), (-2.10, 1.268), (-2.10, .772)], 22, None, ferme=True, fins=["feutre", "acier_sombre", "acier_sombre", "acier_usine", "acier_usine", "acier_poli"], seuil=30)
def roulement_ext(): return revolution([(1.42, .772), (1.42, 1.275), (1.80, 1.31), (1.80, .772)], 16, None, ferme=True, fins=["acier_poli", "acier_usine", "feutre", "acier_poli"], seuil=30)


def arret():
    """anneau d'arret a trois oreilles percees, au bout du moyeu [P] photo b"""
    C = []; O_ = [(1.565, -.27), (1.67, -.185), (1.79, -.15), (1.865, -.08), (1.89, 0), (1.865, .08), (1.79, .15), (1.67, .185), (1.565, .27)]
    for t in (46, 166, 286): C += [polaire(1.475, t + d) for d in np.linspace(-93, -27, 9)] + tourne2(O_, t)
    H = [boucle(1.30, 36)] + [boucle(.095, 10, *polaire(1.70, t)) for t in (46, 166, 286)]; f = "moyeu_clair"; return plan([C] + H, -2.475, f) + plan([C] + H, -2.425, f, 10) + paroi(C, -2.475, C, -2.425, f, 20) + somme([paroi(h, -2.475, h, -2.425, f, 40 + 10 * i) for i, h in enumerate(H)])


def ecrou_essieu():
    """ecrou d'essieu : bague mince a tranche claire, deux fentes opposees et leur goupille [P] photo b, agrandie ; [E] fond de la bague, forme de la goupille"""
    v = "acier_sombre"; q = revolution([(-2.30, .757), (-2.30, 1.075), (-2.32, 1.095), (-2.62, 1.095), (-2.62, .757)], 28, v, ferme=True, seuil=30); A = 62.0
    for s in (0, 180): E = [polaire(1.095, A + s + x) for x in np.linspace(5.6, 174.4, 14)]; I_ = [polaire(1.0, A + s + x) for x in np.linspace(173.8, 6.2, 14)]; C = E + I_; q = q + plan([C], -2.93, "moyeu_clair", 3 + s) + plan([C], -2.60, v, 6 + s) + paroi(C, -2.93, C, -2.60, v, 10 + s)
    g = "anodise_brun"; g1 = np.array([polaire(r, A) for r in (.70, 1.13)]); q = q + balaye(np.array([(*g1[0], -2.80), (*g1[1], -2.80)]), .075, 8, g) + revolution([(-.05, 0), (-.05, .10), (0, .125), (.05, .10), (.05, 0)], 10, g, seuil=60).T(repere((*polaire(1.20, A), -2.80), (*polaire(1, A + 90), 0), (0, 0, 1)))
    for s in (-1, 1): q = q + balaye(np.array([(*polaire(r, A + 180 + x), z) for r, x, z in ((.70, 0, -2.80 + .035 * s), (1.10, 0, -2.80 + .035 * s), (1.17, s * 4, -2.80 + .10 * s), (1.18, s * 12, -2.80 + .16 * s))]), .036, 5, g)
    return q


def bouchon():
    """bout filete de l'essieu, brun, et son bouchon blanc de 1,5 in au cercle central en creux [P] photo b"""
    b = "plastique_blanc"; return revolution([(-2.836, 0), (-2.836, .725), (-3.12, .725), (-3.12, 0)], 24, "anodise_brun", seuil=30) + revolution([(-3.11, 0), (-3.11, .745), (-3.165, .745), (-3.185, .715), (-3.185, .40), (-3.135, .375), (-3.135, 0)], 24, b, seuil=30)


def valve():
    """valve de gonflage au travers du voile : embase sombre, bague claire, bouchon jaune [P] photo b, zone agrandie"""
    q = revolution([(-.02, 0), (-.02, .36), (.17, .36), (.21, .31), (.21, 0)], 16, "acier_sombre", seuil=50) + revolution([(.20, 0), (.20, .175), (.43, .175), (.43, 0)], 10, "inox")
    return q + revolution([(.41, 0), (.41, .20), (.98, .195), (1.08, .13), (1.09, 0)], 14, "jaune_vif", seuil=40)


def securite():
    """bouchon a disque de rupture, cuivre, sur le meme voile [P] photo b"""
    return revolution([(-.02, 0), (-.02, .27), (.03, .27), (.03, 0)], 14, "cuivre") + six_pans(.46, .15, fin="bronze", z0=.02, deux_faces=True) + revolution([(.16, 0), (.16, .15), (.22, .13), (.235, 0)], 12, "cuivre", seuil=50)


def sur_voile(r, t): return tra(*polaire(r, t), ZF) @ np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 0], [0, 0, 0, 1.0]])


# ================================================================== 10. repere rouge de glissement, a cheval sur la levre et le pneu
PHI_REPERE = 5.5                                          # angle horaire vu du fuselage [P] photo b
LEVRE = [(-z, r) for z, r in CUVETTE[2::-1]] + [(2.93, 4.84), (2.885, 4.88), (2.78, 4.88), (2.61, 4.845), (2.465, 4.70)]
def repere_jante(): return bande(LEVRE, .29, .83, PHI_REPERE, .95, "repere_rouge").T(FACE[-1])
def repere_pneu():
    """reste au fond du sillon entre levre et pneu [P] photo b agrandie ; suit le flanc a facettes du pneu : a mi-facette, le flanc est plus en avant qu'au droit d'une arete"""
    S = [(2.095 - ZR, 4.72)] + [(w_flanc(r) - ZR, r) for r in (5.05, 5.6, 6.3)]; q = bande(S, .03, .20, PHI_REPERE, .95, "repere_pneu", .014); r_, z_ = [b for _, b in S], [a for a, _ in S]; d = 360.0 / NF
    r, t = np.hypot(q.v[:, 0], q.v[:, 1]), np.degrees(np.arctan2(q.v[:, 1], q.v[:, 0])); q.v[:, 2] += np.interp(r * np.cos(((t % d) - d / 2) * RAD) / math.cos(d / 2 * RAD), r_, z_) - np.interp(r, r_, z_); return q.T(FACE[-1])


# ================================================================== 11. liste des pieces
def pieces():
    L_ = []

    def a(nom, p, g, T, libelle, ref, dx, **k):
        ang = getattr(p, "angle", k.pop("angle", 35.0)); lettres = k.pop("lettres", False)
        if not hasattr(p, "data"):
            p.v = np.round(p.v, 6); p = garde_sens(p.T(T)) if k.get("ouvert") else p.T(T); p.angle = ang      # arrondi : deux sommets calcules par deux chemins se soudent toujours
            if lettres: p = objet(p, "ROUEP_" + nom, recalcul=False); k["ouvert"] = 1
        L_.append(dict(p=p, nom="ROUEP_" + nom, os_=g, libelle=libelle, ref=ref, eclate=dx if isinstance(dx, tuple) else (dx, 0, 0), atlas="J", **k))
    R, C = "ROUE", "COULISSE"
    a("PNEU", pneu(), R, ROUE, "Pneu 18 x 5.5 à dix plis, sans chambre : cinq nervures, quatre rainures", "[M] profil des cotes ; [P] rainures relevées sur la photo Daher b ; [E] cavité", -9, densite=.9)
    lettres = somme([lettres_pneu(1), lettres_pneu(-1)])                  # aile droite : lettres retournees d'avance (avant <-> arriere) ; le miroir de l'aile les remet a l'endroit
    for c, p in (("g", lettres), ("d", lettres.T(np.diag([-1.0, 1, 1, 1])))): a("LETTRES_PNEU_" + c.upper(), p, R, ROUE, "Inscriptions moulées des deux flancs du pneu : marque, taille, nombre de plis", "[P] photo Daher b, côté fuselage ; [E] petit texte, et côté extérieur", -9, lettres=True, angle=60.0, niv=1, cote=c)
    a("JANTE_INT", jante_int(), R, JANTE, "Demi-jante côté fuselage, à lèvre polie : elle porte la valve", "[O] Parker AWBPC0001 40-489, vue redressée ; [P] photo Daher b", -15, densite=1.25)
    a("JANTE_EXT", jante_ext(), R, JANTE, "Demi-jante côté frein : sa couronne à dix-huit tenons entraîne le disque", "[O] Parker AWBPC0001 40-489, vue redressée", -4, densite=.8)
    a("TIRANTS", tirants(), R, JANTE, "Six tirants qui serrent les deux demi-jantes, écrous sombres et bouts dorés côté fuselage", "[O] cercle de 6,0 in ; [P] photo Daher b", -18)
    a("CLAVETTES", cles(), R, JANTE, "Dix-huit clés d'acier des tenons : elles poussent les languettes du disque", "[O] pas de 40 degrés ; [P] N101NX ; [E] épaisseur", -2)
    v, f = vis_cles(); a("VIS_CLAVETTES", v, R, JANTE, "Vis des clés, têtes percées pour le fil à freiner", "[P] N101NX ; [E] taille", -2, niv=1, ouvert=1)
    a("FIL_FREIN", f, R, JANTE, "Fil à freiner des vis de clés", "[P] N101NX ; [E] trajet", -2, niv=1, angle=100.0)
    a("VALVE", valve(), R, JANTE @ sur_voile(3.06, 223), "Valve de gonflage et son bouchon jaune, côté fuselage", "[P] photo Daher b", -19)
    a("SECURITE", securite(), R, JANTE @ sur_voile(3.08, 208), "Bouchon de sécurité : son disque de cuivre se rompt si la pression monte trop", "[P] photo Daher b", -19)
    a("REPERE_JANTE", repere_jante(), R, ROUE, "Repère rouge de glissement, partie peinte sur la lèvre de la jante", "[P] photo Daher b", -15, angle=50.0, niv=1)
    a("REPERE_PNEU", repere_pneu(), R, ROUE, "Repère rouge de glissement, partie peinte sur le pneu : les deux doivent rester en face", "[P] photo Daher b", -9, angle=50.0, niv=1)
    a("ROULEMENT_INT", roulement_int(), R, ROUE, "Roulement conique côté fuselage et son joint de feutre", "[O] alésage Parker ; [E] intérieur", -21)
    a("ROULEMENT_EXT", roulement_ext(), R, ROUE, "Roulement conique côté frein et son joint de feutre", "[O] alésage Parker ; [E] intérieur", 0)
    a("ARRET", arret(), R, JANTE, "Anneau d'arrêt à trois oreilles : il retient le joint du roulement", "[P] photo Daher b ; [E] fixé au moyeu", -23)
    a("ECROU", ecrou_essieu(), C, ROUE, "Écrou crénelé de l'essieu et sa rondelle", "[P] photo Daher b ; [E] nombre de créneaux", -26)
    a("BOUCHON", bouchon(), C, ROUE, "Bouchon blanc du bout d'essieu", "[P] photo Daher b", -29)
    a("DISQUE", disque(), R, JANTE, "Disque de frein : neuf languettes prises dans la couronne, neuf fentes de dilatation", "[O] Parker 159-02700", 5, densite=.7)
    a("PLATEAU", plateau(), C, ROUE @ rot("Z", -14.0), "Plateau de réaction et tube de couple, boulonnés au corps du frein", "[O] Parker 30-311 ; [E] forme du tube", 3, densite=.5)
    a("GARNITURES", garnitures(), C, ROUE, "Trente-deux garnitures, seize de chaque côté du disque", "[O] Parker 30-311", 7, densite=.4)
    a("PRESSION", pression(), C, ROUE, "Plateau de pression : les pistons le poussent contre le disque", "[O] Parker 30-311", 9, densite=.75)
    a("FREIN_CORPS", p_corps(), C, None, "Corps du frein, fonderie ouverte en haut pour laisser passer la demi-fourche", "[O] Parker 30-311, vue redressée ; [E] fonds cachés", 13, densite=1.15)
    a("PISTONS", pistons(), C, FREIN, "Six pistons du frein, chacun avec son isolant", "[O] diamètre 1,12 in sur un rayon de 3,52 in", 11)
    a("BOULONS_FREIN", boulons_frein(), C, FREIN, "Six vis qui assemblent le corps, le tube de couple et la bride de l'essieu", "[O] places ; [E] têtes", 17)
    a("CALES", cales(), C, FREIN, "Cales d'acier entre le frein et la demi-fourche", "[O] logements ; [E] forme", (13, 4, 0), niv=1)
    a("TEMOINS", temoins(), C, FREIN, "Deux tiges témoins de l'usure des garnitures", "[O] places ; [E] forme", 16, niv=1)
    a("PURGEUR", purgeur(), C, FREIN, "Vis de purge du frein et son capuchon noir", "[O] place du raccord ; [E] forme et côté", (13, 5, -3))
    a("BOUCHONS_FREIN", bouchons_frein(), C, FREIN, "Bouchons des canaux percés dans le corps", "[E]", (13, -4, 0), niv=1)
    a("COUDE", coude_frein(), C, FREIN, "Coude bleu : le flexible de frein de la jambe s'y visse", "[P] photo Daher b : couleur et place ; [E] détail", (13, 5, 4))
    return L_


# ================================================================== 12. etiquettes
def _d(nom, sur, M, o, n, x, l, h, libelle, ref, **k): return dict(nom=nom, sur=sur, o=tuple(float(v) for v in (M @ np.array([*o, 1.0]))[:3]), n=tuple(float(v) for v in M[:3, :3] @ norme(np.array(n, float))), x=tuple(float(v) for v in M[:3, :3] @ norme(np.array(x, float))), l=l, h=h, forme="rect", libelle=libelle, ref=ref, **k)


T_ETIQ = 12.5; _ce, _se = math.cos(T_ETIQ * RAD), math.sin(T_ETIQ * RAD)
DECORS = [
    _d("roue_compteur_disque", "ROUEP_FREIN_CORPS", FREIN, (-3.355, .535, 0), (0, 0, 1), (0, 1, 0), 2.45, .53, "Plaque à cases : on y poinçonne chaque changement de disque", "[O] Parker 30-311 ; [E] côté avant", plat="mediane"),
    _d("roue_etiquette_parker", "ROUEP_JANTE_INT", ROUE, (3.7325 * _ce, 3.7325 * _se, -1.86), (-.927 * _ce, -.927 * _se, -.3746), (_se, -_ce, 0), 2.62, .50, "Étiquette noire du fabricant de la jante", "[P] photo Daher b : place et taille ; [E] texte"),
]
