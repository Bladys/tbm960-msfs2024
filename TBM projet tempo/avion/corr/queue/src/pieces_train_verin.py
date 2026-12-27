# -*- coding: utf-8 -*-
"""Module verin du train avant : verin de rentree Hydro Leduc (corps, contacts de fin de course, tuyaux, tige, oeil), son support arriere et ses flexibles ;
les deux attaches de la jambe (trepieds de tubes d'acier soudes), leurs rotules, la platine du palier de l'arbre des trappes, leurs ferrures.

Sources. Verin : image du fabricant [O], camera calee (0,8 px d'ecart), unite D = diametre des grosses parties ; rendu officiel de Daher [O] pour les contacts, les raccords et les
tuyaux ; puits d'un TBM 900 [V]. Attaches : pieces reelles T700A3220002 de TBM 700 photographiees sous huit angles, cameras calees ensemble [C].
Reperes :
  MV  verin : origine a l'oeil arriere, Z vers l'oeil de tige, X vers le haut, Y vers la paroi droite du puits (l'exterieur)
  ME, MO  oeil arriere et oeil de tige : comme MV, mais axe Y exactement parallele a l'axe x de l'avion
  attaches : decrites pour le cote GAUCHE (x > 0) dans T (noeud) ou dans un repere local (chape, fourches, platine) ; le cote droit est le symetrique"""
import math
import numpy as np
import bpy, bmesh
from geo import *
from formes import *
import fonte as fd
from fonte import boule, capsule, cylindre, pave, prisme, tourne, plan, boudin, union, moins, inter, gonfle, place, miroir, coule
import atlas as AT
import cotes_train as K

OR, BLANC, GRIS, ALU, ACIER, NOIR, SOMBRE = "or_verin", "peinture_blanche", "fonte_grise", "alu_brut", "acier_nu", "acier_phosphate", "acier_sombre"
CORPS, OCRE, NOIR_P = "verin_sombre", "oeil_ocre", "noir_mat"          # corps gris fonce ; oeil de tige et tube intermediaire ocre satine ; palier de l'arbre des trappes noir : photo du 960 et video d'un 900 [P] [V]
I4 = np.eye(4); S4 = np.diag([-1.0, 1, 1, 1]); HAUT = (0, 1, 0)


def v_(p): return np.asarray(p, float)
def pt(M, *p): return v_((np.asarray(M) @ np.r_[v_(p), 1.0])[:3])
def di(M, *d): return np.asarray(M)[:3, :3] @ v_(d)


# ================================================================== outils du module
def loft(niv, fin, trous=()):
    """Coque fermee tendue sur des contours (x, y) de meme nombre de points, poses a des hauteurs z croissantes ; trous : contours identiques d'un bout a l'autre."""
    niv = [(float(z), [tuple(q) for q in C]) for z, C in niv]
    if aire(niv[0][1]) < 0: niv = [(z, C[::-1]) for z, C in niv]
    m = len(niv[0][1]); V = [(x, y, z) for z, C in niv for x, y in C]; F, UV = [], []; R = max((C for _, C in niv), key=lambda C: abs(aire(C))); per = np.r_[0, np.cumsum([math.dist(R[i], R[(i + 1) % m]) for i in range(m)])]; h = 0.0
    for k in range(len(niv) - 1):
        (z0, A), (z1, B) = niv[k], niv[k + 1]; dh = math.hypot(z1 - z0, float(np.mean([math.dist(a, b) for a, b in zip(A, B)])))
        for i in range(m):
            j = (i + 1) % m; F.append((k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i)); UV.append([(3000 + per[i], h), (3000 + per[i + 1], h), (3000 + per[i + 1], h + dh), (3000 + per[i], h + dh)])
        h += dh
    p = Piece().ajoute(V, F, UV, fin)
    for (z, C), haut in ((niv[0], False), (niv[-1], True)):
        e = extrusion(C, 0, 1, trous, fin); n = len(e.v) // 2; g = [i for i, f in enumerate(e.f) if all((a < n) == haut for a in f)]; q = Piece(); w = e.v.copy(); w[:, 2] = z; q.v = w; q.f = [e.f[i] for i in g]; q.uv = [e.uv[i] for i in g]; q.m = [fin] * len(g); p = p + propre(q)
    for t in trous:
        t = t if aire(t) < 0 else t[::-1]; k = len(t); z0, z1 = niv[0][0], niv[-1][0]; F, UV, arc = [], [], 0.0
        for i in range(k): j = (i + 1) % k; l = math.dist(t[i], t[j]); F.append((i, j, k + j, k + i)); UV.append([(7000 + arc, z0), (7000 + arc + l, z0), (7000 + arc + l, z1), (7000 + arc, z1)]); arc += l
        p = p + Piece().ajoute([(x, y, z0) for x, y in t] + [(x, y, z1) for x, y in t], F, UV, fin)
    return p


def anneau(z0, z1, r0, r1, n=14, fin=ALU, c=.02):
    """Bague fermee a aretes exterieures cassees."""
    return revolution([(z0, r0), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0)], n, fin, ferme=True)


def six6(plat, h, fin=ALU, r0=None, c=.03):
    """Ecrou ou manchon a six pans, z de 0 a h, coque fermee ; r0 : rayon du trou (plein si None)."""
    R = plat / math.sqrt(3); P = [(0, R - c), (c, R), (h - c, R), (h, R - c)]
    return revolution([(0, 0)] + P + [(h, 0)], 6, fin, seuil=20) if r0 is None else revolution([(0, r0)] + P + [(h, r0)], 6, fin, ferme=True, seuil=20)


def chc_(d, h, fin="visserie", n=9):
    """Vis a tete cylindrique a six pans creux, coque fermee, posee en z = 0 ; d : rayon de la tete."""
    E, H = cercle(0, 0, d, n), cercle(0, 0, .55 * d, 6)[::-1]; V = [(x, y, -.03) for x, y in E] + [(x, y, h) for x, y in E] + [(x, y, h) for x, y in H] + [(x, y, h * .4) for x, y in H]; a, b, c = n, 2 * n, 2 * n + 6; pl = lambda f, dx=0: [(V[i][0] + dx, V[i][1]) for i in f]
    F = [tuple(range(n))[::-1], tuple(range(c, c + 6))[::-1]]; UV = [pl(F[0], 20), pl(F[1], 40)]
    for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in E], [Vector((x, y, 0)) for x, y in H]]):
        k = tuple(a + i for i in t); s_ = (V[k[1]][0] - V[k[0]][0]) * (V[k[2]][1] - V[k[0]][1]) - (V[k[1]][1] - V[k[0]][1]) * (V[k[2]][0] - V[k[0]][0]); k = k if s_ > 0 else k[::-1]; F.append(k); UV.append(pl(k))
    for i in range(n): j = (i + 1) % n; u = 2 * math.pi * d / n; F.append((i, j, a + j, a + i)); UV.append([(100 + i * u, 0), (100 + (i + 1) * u, 0), (100 + (i + 1) * u, h), (100 + i * u, h)])
    for i in range(6): j = (i + 1) % 6; u = .55 * d; F.append((b + i, c + i, c + j, b + j)[::-1]); UV.append([(140 + (i + 1) * u, h), (140 + (i + 1) * u, 0), (140 + i * u, 0), (140 + i * u, h)])
    return Piece().ajoute(V, F, UV, fin)


def bague(z0, z1, r0, r1, n=12, fin=ALU): return revolution([(z0, r0), (z0, r1), (z1, r1), (z1, r0)], n, fin, ferme=True)


def rond(z0, z1, r, n, fin): return extrusion(cercle(0, 0, r, n), z0, z1, fin=fin)          # cylindre simple, bouts plats


def vis6(d, h, fin="visserie", n=9):
    """Tete six pans posee en z = 0, sur une rondelle a n cotes si n > 0 ; d : cote sur plats."""
    return (rond(-.02, .045, .66 * d, n, fin) if n else Piece()) + six_pans(d, h + (0 if n else .05), fin=fin, z0=.033 if n else -.02)


def ecrou_goupille(d, h, r, fin="cadmium_jaune", saillie=.16, creneaux=True, n=10):
    """Ecrou a creneaux, bout de vis et goupille fendue, pose en z = 0 ; d : cote sur plats, r : rayon de la vis."""
    p = vis6(d, h, fin, n); z = h + .03
    if creneaux:
        for k in range(6): p = p + boite((.28 * d, .46 * d), (-.10 * d, .10 * d), (z - .03, z + .10), fin=fin).T(rot("Z", 60 * k + 30))
    p = p + rond(z - .03, z + saillie, r, n, fin); z += saillie * .45; g = balaye(np.array([(-.44 * d, .05, z), (.40 * d, 0, z), (.62 * d, .10, z - .12)]), .03, 4, "inox"); return p + g


def cordon(p, d, r, w=.11, h=.05, n=13, g=0, fin=BLANC, arc=None):
    """Cordon de soudure : bourrelet un peu irregulier autour d'un tube, coque fermee ; arc = (a0, a1) en degres : le reste du tour est cache, il n'est pas fait."""
    M = repere(p, d); V, F, UV = [], [], []; Q = [(-w, -.04), (0, h), (w, -.04)]; a0, a1 = (0, 360 - 360 / n) if arc is None else arc; pas_ = math.radians(a1 - a0) / (n - 1); per = pas_ * r
    for j in range(n):
        t = math.radians(a0) + pas_ * j; e = .020 * math.sin(5 * t + g) + .012 * math.sin(7 * t + 2 * g); b = .012 * (j % 2); V += [((r + k + (b if k > 0 else 0)) * math.cos(t), (r + k + (b if k > 0 else 0)) * math.sin(t), z + e) for z, k in Q]
    if arc is not None: F += [(0, 1, 2), (3 * n - 1, 3 * n - 2, 3 * n - 3)]; UV += [[(0, 1), (.1, 1), (.1, 1.1)], [(.2, 1), (.3, 1), (.3, 1.1)]]
    for j in range(n if arc is None else n - 1):
        k = (j + 1) % n
        for i in range(3): l = (i + 1) % 3; F.append((j * 3 + i, k * 3 + i, k * 3 + l, j * 3 + l)); UV.append([(j * per, i * .12), ((j + 1) * per, i * .12), ((j + 1) * per, i * .12 + .12), (j * per, i * .12 + .12)])
    return Piece().ajoute(V, F, UV, fin).T(M)


def _vives(f, V, F, pas, tours=3):
    """Ramene les sommets voisins d'une arete vive sur cette arete : point le plus proche des plans tangents des faces voisines."""
    n = len(V); k = np.maximum(np.bincount(F.ravel(), minlength=n).astype(float), 1); l = .02 * k
    for _ in range(tours):
        C = fd._projette(f, V[F].mean(1), 2, pas); N = fd.gradient(f, C, .003); d = (N * C).sum(1); A = np.zeros((n, 3, 3)); b = np.zeros((n, 3))
        for i in range(3):
            for p in range(3):
                b[:, p] += np.bincount(F[:, i], N[:, p] * d, n)
                for q in range(3): A[:, p, q] += np.bincount(F[:, i], N[:, p] * N[:, q], n)
        A[:, [0, 1, 2], [0, 1, 2]] += l[:, None]; W = np.linalg.solve(A, (b + l[:, None] * V)[..., None])[..., 0]; D = W - V; m = np.linalg.norm(D, axis=1, keepdims=True); V = V + D * np.minimum(1, .7 * pas / np.maximum(m, 1e-9))
    return V


def usine(f, lo, hi, nom, triangles, fin, M=None, pas=.05, vif=.06, cote=1, soin=(), plan=0, trous=()):
    """Piece usinee ou forgee dans la masse, decrite par un champ : comme fonte.coule, avec des aretes nettes. cote = -1 : la piece symetrique (cote droit de l'avion).
    trous : cylindres (a, b, r, n) perces apres la reduction, a n cotes reguliers : bords ronds et nets ;
    soin : cylindres (a, b, r[, poids]) dont la surface garde un maillage serre a la reduction (bouts ronds) ;
    plan : angle d'arete vive des pieces a faces planes, dont les normales suivent alors les faces et non le champ."""
    lo, hi = tuple(a - e for a, e in zip(lo, (.0131, .0173, .0117))), tuple(a + e for a, e in zip(hi, (.0331, .0217, .0243)))          # aucune face plane ne doit tomber sur un noeud de la grille : le maillage s'y ouvrirait
    X = np.array([-1.0, 1, 1]); soin = [(v_(q[0]), v_(q[1]), q[2], q[3] if len(q) > 3 else .0015) for q in soin]; trous = [(v_(a), v_(b), q, n) for a, b, q, n in trous]
    if cote < 0: f, lo, hi, M = miroir(f), (-hi[0], lo[1], lo[2]), (-lo[0], hi[1], hi[2]), S4 @ (I4 if M is None else M) @ S4; soin = [(a * X, b * X, r, w) for a, b, r, w in soin]; trous = [(a * X, b * X, r, n) for a, b, r, n in trous]
    V, F = fd.maille(f, lo, hi, pas); V = _vives(f, V, F, pas); w = np.zeros(len(V))
    for a, b, r, q in soin: l = np.linalg.norm(b - a); u = (b - a) / l; y = (V - a) @ u; x = np.linalg.norm(V - a - y[:, None] * u, axis=1); w[(np.abs(x - r) < .6 * pas) & (y > -pas) & (y < l + pas)] = q
    V, F = _reduit(V, F, triangles, w, trous); g = moins(f, *[cylindre(a, b, r, 0) for a, b, r, _ in trous]) if trous else f; m0 = fd.maille; fd.maille = lambda *a, **k: (V, F)          # le reste (normales, UV, finition) est fait par la fonte
    try: o = coule(g, lo, hi, nom, 0, fin, M, pas, vif=vif)
    finally: fd.maille = m0
    if plan: aretes(o, plan); AT.normales_ponderees(o)
    return o


def aretes(o, angle):
    """Marque vives les aretes de plus de angle degres. Les normales imposees sont d'abord retirees : tant qu'elles sont la, Blender mesure l'angle sur elles et se trompe d'aretes."""
    a = o.data.attributes.get("custom_normal")
    if a: o.data.attributes.remove(a)
    o.data.set_sharp_from_angle(angle=math.radians(angle))


def _reduit(V, F, triangles, w, trous):
    """Reduction qui menage les sommets de poids w (la bibliotheque commune ne le permet pas), puis percages et fusion des faces planes voisines. Tout est en pouces."""
    me = bpy.data.meshes.new("champ"); me.from_pydata(V.tolist(), [], F.tolist()); o = bpy.data.objects.new("champ", me); bpy.context.scene.collection.objects.link(o); C = []
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = min(1.0, triangles / len(F)); m.use_collapse_triangulate = True
    if w.any():
        g = o.vertex_groups.new(name="soin"); m.vertex_group = "soin"          # un peu moins de 1 sur les surfaces a soigner, ce qui y raccourcit les aretes
        for q in np.unique(w): g.add(np.nonzero(w == q)[0].tolist(), 1.0 - float(q), "REPLACE")
    for a, b, r, n in trous:
        c = bpy.data.objects.new("foret", en_maillage(rond(0, float(np.linalg.norm(b - a)), r, n, "acier_nu").T(repere(a, b - a)), "foret", vers_blender=False, angle=0)); bpy.context.scene.collection.objects.link(c); C.append(c)
        m = o.modifiers.new("b", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = c; m.solver = "MANIFOLD"
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); m2 = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    for e in (4e-3, 2e-3, 1e-3, 1e-4):                                         # esquilles : la plus forte tolerance qui laisse la coque fermee
        bm = bmesh.new(); bm.from_mesh(m2); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=e); bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.5), use_dissolve_boundaries=False, verts=bm.verts, edges=bm.edges)
        bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
        if all(len(x.link_faces) == 2 for x in bm.edges) and all(x.link_faces for x in bm.verts): break
        bm.free()
    else: raise SystemExit("coque ouverte apres percage")
    V = np.array([v.co[:] for v in bm.verts]); bm.verts.index_update(); F = np.array([[v.index for v in f.verts] for f in bm.faces], np.int64); bm.free(); bpy.data.meshes.remove(m2)
    for x in [o] + C: d = x.data; bpy.data.objects.remove(x); bpy.data.meshes.remove(d)
    return V, F


def perce(o, trous, angle=40):
    """Percages (a, b, r, n) dans un objet deja construit ; reperes en pouces du nez."""
    C = [objet(rond(0, float(np.linalg.norm(v_(b) - a)), r, n, o.data.materials[0].name).T(repere(a, v_(b) - a)), "foret_%d" % i) for i, (a, b, r, n) in enumerate(trous)]; booleen(o, C); jette(*C); aretes(o, angle); return o


def fini(p, nom, angle=44):
    """Objet Blender d'une piece decrite par faces : les cylindres a neuf ou dix cotes restent lisses, les chanfreins et les pans d'un six pans restent vifs ; normales ponderees par la surface."""
    o = objet(propre(p), nom, angle=getattr(p, "angle", angle)); AT.normales_ponderees(o); return o


def reunit(nom, *L):
    """Un seul objet a partir de fonderies et de pieces : coques fermees qui se recouvrent ; chacune garde ses normales."""
    O = []
    for i, p in enumerate(L):
        o = p if hasattr(p, "data") else objet(propre(p), "%s_%02d" % (nom, i), angle=getattr(p, "angle", 44))
        if o.get("normales") != "champ": AT.normales_ponderees(o)
        O.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in O: o.select_set(True)
    bpy.context.view_layer.objects.active = O[0]
    if len(O) > 1: bpy.ops.object.join()
    O[0]["normales"] = "champ"; O[0].name = nom; return O[0]


# ================================================================== VERIN
V0, V1, LS = v_(K.VERIN_AR), v_(K.AXE_VERIN), K.L_SORTI; AXV = (V1 - V0) / LS; D = 2.95          # toutes les cotes du corps sont ecrites pour D = 2,95 in ; ECH les ramene au diametre reel
ECH = 2 * K.R_VERIN / D; ME0 = repere(V0, (0, AXV[1], AXV[2]), HAUT)
MV = repere(V0, AXV, HAUT) @ np.diag([ECH, ECH, ECH, 1]); ME = ME0 @ np.diag([ECH, ECH, ECH, 1]); MO = repere(V1, (0, AXV[1], AXV[2]), HAUT)
RT, RTIGE, LEVRE = .375 * D, .225 * D, 19.18                                    # tube intermediaire, tige chromee [O] ; levre du nez, a 6,5 D
INCL_B = 27.0                                       # les bossages sont tournes de 27 deg autour de l'axe du verin, du sommet vers l'exterieur [O]
MB = MV @ rot("Z", INCL_B)                          # repere des bossages : X = direction radiale des faces d'appui
INCL_C = -30.0                                      # contact arriere : pose a cote du cylindre en D, vers l'interieur [E]
R_BORE = .70                                        # alesage du corps : la tige y rentre de 8,1 in
RAC1, RAC2 = (.861 * D * math.cos(math.radians(INCL_B)), .861 * D * math.sin(math.radians(INCL_B))), (2.02, .02)        # (X, Y) des deux tuyaux au droit de l'oeil arriere : ils coulissent dans les raccords des flexibles
Z_RAC = .34                                         # bouche de ces raccords, z dans MV


def langue():
    """Langue de l'oeil arriere (repere ME) : deux plats, bout rond bombe, coins qui fuient vers le fut ; contours (z, x) empiles suivant l'axe de l'oeil."""
    R = lambda z: float(np.interp(z, [.30, 1.09, 1.25, 1.6], [1.86, 1.455, 1.40, 1.40])); haut = [1.5, 1.25, 1.09, .90, .68, .46, .26]; N = []
    for y, r in ((-1.085, 1.534), (-.985, 1.60), (0, 1.60), (.985, 1.60), (1.085, 1.534)):
        prof = lambda z: float(np.interp(z, [.26, 1.09, 1.6], [math.sqrt(r * r - .0676), 1.462 - (1.6 - r), 1.40])); t = [(z, min(prof(z), math.sqrt(R(z) ** 2 - y * y))) for z in haut]
        a0 = math.atan2(t[-1][1], .26); arc = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(a0, 2 * math.pi - a0, 23)[1:-1]]; N.append((y, t + arc + [(z, -x) for z, x in t[::-1]]))
    return loft(N, CORPS, [cercle(0, 0, .985, 28)]).T(ME @ repere((0, 0, 0), (0, 1, 0), (0, 0, 1)))


def corps_fut():
    r1, rg = .5 * D, 1.49
    P = [(1.09, 0), (1.09, 1.42), (1.15, r1), (4.98, r1), (5.02, 1.44), (5.06, 1.50), (6.42, .516 * D), (6.46, 1.47), (6.46, 1.26), (6.56, 1.19), (6.74, RT), (10.26, RT), (10.30, RT - .03), (10.34, RT), (13.12, RT), (13.28, 1.24), (13.28, 1.48),
         (13.33, .517 * D), (13.66, .517 * D), (13.72, 1.45), (13.78, rg), (14.71, rg), (14.75, rg - .03), (14.79, rg), (18.18, rg), (18.29, 1.38), (18.29, 1.03), (18.62, 1.03), (18.67, .324 * D), (LEVRE - .05, .324 * D), (LEVRE, .90),
         (LEVRE, R_BORE), (9.0, R_BORE), (9.0, 0)]
    p = revolution(P, 36, CORPS, seuil=32, fins=[OCRE if 6.7 < a[0] < b[0] < 13.2 else CORPS for a, b in zip(P, P[1:])]).T(MV) + langue()        # tube intermediaire de la meme teinte que l'oeil [V]
    # socle rectangulaire et cylindre horizontal a section en D, relies par une ame a petits conges
    Mu = lambda z: repere(pt(MB, 0, 0, z), di(MB, 1, 0, 0), di(MB, 0, 0, 1)); z0, z1 = .875 * D, 1.346 * D
    p = p + bloc(adouci([(z0, -.281 * D), (z1, -.281 * D), (z1, .281 * D), (z0, .281 * D)], [.02, .15, .15, .02], 30), .95, .546 * D, .03, CORPS).T(Mu(0))

    def cd(plat):
        r, c = .26 * D, .861 * D; a = math.degrees(math.acos(plat / r)); h = [(c + r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for t in np.linspace(a, 146, 10)] + [(1.77, .395), (1.63, .41), (1.52, .47), (1.44, .57), (1.30, .62)]
        return h + [(x, -y) for x, y in h[::-1]]
    h, b = cd(.229 * D), cd(.209 * D); p = p + loft([(.949 * D, rentre(h, .03)), (.949 * D + .03, h), (1.90 * D, h), (1.95 * D, b), (2.149 * D - .03, b), (2.149 * D, rentre(b, .03))], CORPS).T(MB)
    # plateau avant et son petit raccord borgne conique
    z0, z1 = 16.18, 17.60; p = p + bloc(rect(z1 - z0, .48 * D, .15, (z0 + z1) / 2, 0, 30), 1.05, .568 * D, .03, CORPS).T(Mu(0)) + revolution([(-.2, 0), (-.2, .20), (.05, .20), (.44, .13), (.44, 0)], 10, CORPS).T(repere(pt(MB, 1.46, -.56, 17.60), di(MB, 0, 0, 1)))
    # platine carree sous le nez, quatre vis a six pans creux : vue d'en bas dans le puits d'un TBM 900
    p = p + bloc(rect(1.46, 1.40, .22, 17.10, 0, 45), 1.05, 1.66, .04, CORPS).T(MCAR)
    # joint racleur noir au nez, lisere bronze autour de la tige
    return lisse(p + revolution([(19.08, .682), (19.08, .86), (19.21, .86), (19.235, .73), (19.255, .682)], 22, "mastic_noir", ferme=True, seuil=40, fins=["mastic_noir"] * 3 + ["bronze"] * 2).T(MV), 37)


MCAR = MV @ rot("Z", 180 + 35) @ repere((0, 0, 0), (1, 0, 0), (0, 0, 1))         # platine carree : dessous, tournee de 35 deg vers l'interieur [V]


def palier_ar():
    """Palier de l'oeil arriere : bague noire affleurante a lisere gris, douille interieure qui depasse des deux cotes."""
    b = revolution([(-1.075, .55), (-1.075, .93), (-1.075, .99), (1.075, .99), (1.075, .93), (1.075, .55)], 22, NOIR, ferme=True, seuil=50, fins=[NOIR, ACIER, NOIR, ACIER, NOIR, NOIR])
    d = revolution([(-1.215, .52), (-1.215, .55), (-1.19, .575), (1.19, .575), (1.215, .55), (1.215, .52)], 18, NOIR, ferme=True, seuil=60, fins=[ACIER, ACIER, NOIR, ACIER, ACIER, NOIR])
    return (b + d).T(ME @ repere((0, 0, 0), (0, 1, 0), (0, 0, 1)))


def _contact(plan_, z_sol, x1, x2):
    """Contact de fin de course. Repere local : origine au pied du capuchon, sur le dessus de l'embase ; X vers le raccord, Z vers l'exterieur."""
    p = bloc(adouci(plan_, .07, 60), -z_sol, 0, .035, CORPS); M = repere((0, 0, .30), (1, 0, 0), (0, 0, 1)); xa = x1 + .58 * (x2 - x1)
    p = p + revolution([(-.06, 0), (-.06, .37), (.05, .36), (.07, .305), (.92, .215), (1.0, .15), (1.0, 0)], 12, CORPS, seuil=40).T(M) + revolution([(0, 0), (0, .25), (x1 - .15, .25), (x1 - .13, .355), (x1, .355), (x1, 0)], 12, CORPS).T(M)
    p = p + revolution([(x1 - .03, 0), (x1 - .03, .325), (xa, .325), (xa + .025, .30), (xa + .05, .325), (x2 - .05, .325), (x2, .27), (x2, 0)], 12, ALU).T(M)
    return p + revolution([(x2 - .03, 0), (x2 - .03, .20), (x2 + .12, .20), (x2 + .17, .15), (x2 + .17, 0)], 10, "gris_boitier").T(M)


PLAN_AR = [(-1.90, -.31), (-1.36, -.31), (-.96, -.55), (.84, -.55), (.84, .55), (-.96, .55), (-1.36, .31), (-1.90, .31)]            # embase arriere : talon etroit, flancs a pans [O]
PLAN_AV = [(-1.06, -.36), (-.66, -.60), (.62, -.60), (.80, -.42), (.80, .42), (.62, .60), (-.66, .60), (-1.06, .36)]
MC_AR = MV @ rot("Z", INCL_C) @ repere((1.72, 0, 1.43 * D), (1, 0, 0), (0, 0, 1)); MC_AV = MB @ repere((.568 * D + .24, 0, 16.98), (1, 0, 0), (0, 0, -1))


# Gaine claire du contact avant (repere H, train sorti) : du raccord, une boucle au-dessus du corps puis le long du tube intermediaire. La boucle suit le petit tuyau beige qui se voit au-dessus de l'oeil dore
# sur la photo de face du 960 (28kemb, de (298, 514) a (193, 502) px) [P] ; le raccord du contact tombe juste dessous ; profondeur et suite du trajet [E]
GAINE_AV = [(-5.02, -18.60, -65.00), (-4.62, -18.48, -65.35), (-4.43, -18.24, -65.50), (-4.72, -17.98, -65.50), (-5.09, -17.77, -65.50), (-5.47, -17.76, -65.50), (-5.78, -17.83, -65.60), (-6.05, -18.00, -65.85), (-6.02, -18.13, -66.35),
            (-5.60, -18.08, -66.85), (-5.05, -18.15, -67.45), (-4.75, -18.10, -68.20), (-4.62, -17.82, -69.20), (-4.60, -17.52, -70.10), (-4.62, -17.36, -70.75)]


def contacts():
    p = _contact(PLAN_AR, .42, 1.04, .92 * D).T(MC_AR) + _contact(PLAN_AV, .27, 1.0, 2.86).T(MC_AV); m = pt(MC_AV, 2.98, 0, .30); P = souple([m] + [v_(q) for q in GAINE_AV], .45)
    b = repere(P[-1], P[-1] - P[-3]); return p + balaye(P, .095, 8, "tresse_claire") + (rond(-.30, .03, .135, 10, "caoutchouc_noir") + rond(.02, .30, .06, 8, "caoutchouc_noir")).T(b)


def visserie():
    p = somme([chc_(.10, .12, "visserie", 9).T(MC_AR @ tra(x, y, 0)) for x, y in [(-1.68, .15), (-1.68, -.15), (.62, .39), (.62, -.39)]] + [chc_(.10, .12, "visserie", 9).T(MC_AV @ tra(x, y, 0)) for x, y in [(-.62, .43), (-.62, -.43), (.56, .43), (.56, -.43)]])
    return p + somme([chc_(.135, .15, "visserie", 9).T(MCAR @ tra(17.10 + x, y, 1.66)) for x in (-.50, .50) for y in (-.47, .47)])


def tuyaux():
    r = .11; q = lambda *a: pt(MV, *a); c, s_ = math.cos(math.radians(-10)), math.sin(math.radians(-10)); e = lambda R, z: (R * c, R * s_, z)
    # chambre avant : raccord coude pres du nez, tuyau rigide couche sur le tube intermediaire, en S jusqu'a l'oeil arriere
    p = balaye(coude([q(*e(2.02, 15.28)), q(*e(2.02, 14.6)), q(1.78, -.18, 13.7), q(1.31, .02, 12.5), q(1.31, .04, 8.3), q(1.66, .02, 7.0), q(RAC2[0], RAC2[1], 5.7), q(RAC2[0], RAC2[1], -.40)], .9, 30), r, 9, "inox")
    p = p + (rond(1.40, 1.60, .27, 12, ALU) + six_pans(.46, .24, fin=ALU, z0=1.585) + rond(1.80, 2.20, .165, 10, ALU)).T(repere(q(0, 0, 15.30), di(MV, c, s_, 0), AXV)) + (six_pans(.36, .24, fin=ALU) + rond(-.40, .02, .155, 10, ALU)).T(repere(q(*e(2.02, 14.98)), -AXV))
    # chambre arriere : raccord au bout arriere du cylindre en D
    p = p + (rond(-.04, .10, .30, 12, ALU) + six_pans(.46, .26, fin=ALU, z0=.085) + rond(.30, .52, .165, 10, ALU)).T(repere(pt(MB, .861 * D, 0, .949 * D), -AXV, di(MV, 1, 0, 0))) + balaye([q(*RAC1, 2.5), q(*RAC1, -.40)], r, 9, "inox")
    # brides du tuyau sur le tube intermediaire, sur le dessus
    for z in (9.2, 11.6): p = p + boite((RT - .03, 1.25), (-.10, .18), (z - .16, z + .16), fin=ALU, chanfrein=.03).T(MV) + rond(z - .13, z + .13, r + .035, 10, ALU).T(MV @ tra(1.31, .035, 0))
    return p


def tige_chrome(): return rond(18.22, (LS - 2.36) / ECH, RTIGE, 36, "chrome").T(MV)


def contre_ecrou(): return (tige(-2.38, -2.00, .62, 24, OCRE, .04) + propre(six_pans(1.46, .36, fin=OCRE, z0=-2.06, deux_faces=True))).T(MO)          # verin ferme, la levre du nez s'arrete a 2,4 in de l'oeil [O]


def oeil():
    """Oeil de la tige : flancs plats evases vers un collet rond ; disque noir presque affleurant, bille a bords clairs.
    La bille prend toute la place entre les rondelles de l'axe (K.OEIL_TIGE) ; la couronne doree est plus etroite, 0,29 D : image du fabricant et photo de l'avion [O] [P]."""
    O = K.OEIL_TIGE; r = O["r"]; e = (O["x"][1] - O["x"][0]) / 2; g = .145 * D; h = [(-1.65, .47), (-1.40, .50), (-1.20, .61), (-1.04, .76), (-.85, .965)]; c = [(r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for t in np.linspace(123, -123, 27)]
    p = bloc((h + c + [(x, -y) for x, y in h[::-1]])[::-1], -g, g, .04, OCRE, bas=.04, trous=[cercle(0, 0, 1.02, 26)])
    b = O["alesage"]; p = p + revolution([(.035 - g, .60), (.035 - g, .97), (.05 - g, 1.035), (g - .05, 1.035), (g - .035, .97), (g - .035, .60)], 24, NOIR, ferme=True, seuil=50, fins=[NOIR, ACIER, ACIER, ACIER, NOIR, NOIR])
    p = p + revolution([(-e + .01, b), (-e + .01, .60), (-.47, .655), (.47, .655), (e - .01, .60), (e - .01, b)], 24, ACIER, ferme=True, seuil=50)
    # graisseur au sommet de la couronne, cote paroi, et bout de fil a freiner brillant contre la face interieure, en haut : photo de face du 960 (28kemb, (121, 511) et (187, 578) px) [P] ; forme du graisseur normalisee [E]
    q = (six_pans(.20, .07, fin="visserie", z0=-.02) + revolution([(.04, 0), (.04, .075), (.10, .075), (.12, .045), (.145, .045), (.165, .062), (.195, .045), (.205, 0)], 8, "visserie", seuil=40)).T(MO @ repere((r - .01, .20, 0), (1, 0, 0), (0, 0, 1)))
    q = q + balaye([pt(MO, x, -g - d, z) for x, z, d in ((.60, .30, .012), (.74, .27, .030), (.86, .21, .034), (.97, .13, .030), (1.00, .03, .026), (.94, -.06, .030), (.84, -.10, .012))], .026, 5, "acier_nu")
    Mx = MO @ repere((0, 0, 0), (0, 1, 0), (0, 0, 1)); return p.T(Mx) + revolution([(-1.93, 0), (-1.93, .46), (-1.62, .46), (-1.48, g - .02), (-1.30, g - .03), (-1.30, 0)], 24, OCRE).T(MO) + q


# ------------------------------------------------------------------ support arriere et flexibles : fixes
PIED = dict(x=(-6.40, -5.90), base=(-76.95, -75.22, -16.05, -13.75), r=.80)      # patte de l'axe arriere (repere H) : ses deux faces, son embase sur la paroi droite (a, a, y, y), rayon autour de l'axe [E]


def support_ar():
    """Patte forgee qui porte en porte-a-faux l'axe de l'oeil arriere, du cote de la paroi droite. Cote roue on ne voit que l'oeil rond et sombre du verin, une rondelle et l'ecrou a creneaux au milieu : image 6:50
    de la video d'un TBM 900 [V]. Les deux grosses durites passent, sur cette image, la ou un pied rejoindrait la paroi droit derriere l'oeil : la patte part donc vers l'avant et le haut ; elle est cachee par l'oeil et estimee [E]."""
    o, x0, x1 = v_(K.VERIN_AR), *PIED["x"]; a0, a1, y0, y1 = PIED["base"]; Mx = repere((0, 0, 0), (0, 1, 0), (0, 0, 1)); xp = -K.DEMI_SOUTE + .012
    f = prisme(enveloppe([(o[1], o[2], PIED["r"]), (-14.95, -76.15, .72)], 40), PYZ, x0, x1, .05); f = union(f, pave(tra((xp + .20 + x1) / 2, -14.95, -76.02), x1 - xp - .20, 1.35, .74, .10), r=.22)
    f = union(f, pave(tra(xp + .125, (y0 + y1) / 2, (a0 + a1) / 2), .25, y1 - y0, a1 - a0, .05), r=.20)
    p = rond(1.10, (o[0] - x0 + .02) / ECH, .50, 18, ACIER).T(ME @ Mx) + revolution([(1.225, .49), (1.225, .74), (1.255, .76), ((o[0] - x1) / ECH - .005, .76), ((o[0] - x1) / ECH - .005, .49)], 22, ACIER, ferme=True, seuil=40).T(ME @ Mx)
    p = p + rond(-1.225, -1.10, .50, 18, ACIER).T(ME @ Mx) + (revolution([(1.205, 0), (1.205, .70), (1.225, .72), (1.262, .72), (1.275, .705), (1.275, 0)], 24, SOMBRE, seuil=40).T(repere((0, 0, 0), (0, -1, 0), (0, 0, 1))) + ecrou_goupille(.95, .20, .36, ACIER, .12, n=14).T(repere((0, -1.265, 0), (0, -1, 0), norme((1, 0, .4))))).T(ME)
    p = p + somme([vis6(.34, .15, "visserie", 0).T(repere((xp + .25, y, a), (1, 0, 0), (0, 0, 1)) @ rot("Z", 37 * a)) for y in (y0 + .30, y1 - .30) for a in (a0 + .27, a1 - .27)])
    return reunit("VERIN_SUPPORT_AR", usine(f, (xp - .02, min(y0, o[1] - PIED["r"]) - .05, o[2] - PIED["r"] - .05), (x1 + .02, y1 + .05, a1 + .05), "VERIN_SUPPORT_AR_f", 620, CORPS, None, .055, plan=40, soin=[((x0, o[1], o[2]), (x1, o[1], o[2]), PIED["r"])]), lisse(p, 40))


def _bout(p, d, r=.27, l=.80):
    """Embout serti argent et son ecrou, a partir de p dans le sens d (du flexible vers le raccord)."""
    return (revolution([(-.10, 0), (-.10, r - .03), (l * .42, r), (l * .46, r - .045), (l, r - .045), (l, 0)], 10, ALU, seuil=30) + six_pans(.60, .36, fin=ALU, z0=l - .02)).T(repere(p, d))


def _coude(p, vers, h=.46, l=.42):
    """Raccord coude visse sur la paroi droite en p (y, a) ; il repart suivant 'vers'. Rend la piece et le point ou se visse l'ecrou du flexible."""
    a = v_((-K.DEMI_SOUTE + .012, *p)); b = a + (h, 0, 0); c = b + norme(vers) * l
    return balaye(coude([a + (.02, 0, 0), b, c], .24, 45), .185, 9, ALU) + six_pans(.66, .24, fin=ALU).T(repere(a, (1, 0, 0))), c


def flexibles():
    q = lambda *a: pt(MV, *a); p = Piece(); av = v_((0, 0, 1.0))
    # deux flexibles hydrauliques : raccord tournant sur le tuyau du verin, embout, boucle qui remonte vers l'arriere le long du plafond [V], coude sur la paroi droite [E]
    for (X, Y), fin_ in ((RAC1, (-11.75, -87.30)), (RAC2, (-12.95, -86.50))):
        m = q(X, Y, Z_RAC); p = p + (six6(.62, .42, ALU, .175) + revolution([(1.20, 0), (1.20, .175), (.38, .175), (.38, .26), (1.02, .28), (1.06, .25), (1.95, .25), (1.95, 0)], 10, ALU, seuil=30)).T(repere(m, -AXV))
        c, b = _coude(fin_, av); e = b + av * 1.16; p = p + c + _bout(e, -av); d = q(X, Y, Z_RAC - 1.90 / ECH)
        k = .42 * np.linalg.norm(e - d); B = [d, d - AXV * k, e + av * k, e]; p = p + balaye([sum(c_ * q_ for c_, q_ in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), B)) for t in np.linspace(0, 1, 14)], .20, 10, "flexible_noir")
    # deux grosses durites anti-feu lisses [V] : l'image 6:50 d'un TBM 900 montre leur croisement, B devant A
    for k, P in enumerate((DURITE_A, DURITE_B)):
        c, b = _coude((P[0][1], -86.6), av); P = souple([v_(q_) for q_ in P], 1.0); l = longueur(P)[-1]; p = p + c + _embout_durite(b, av) + balaye(P, .37, 12, "flexible_rouge")
        if k == 0:                                                              # A : bandes de reperage bleue, jaune et blanche juste au-dessus du tube a ressort [V], puis coude de bout cache par ce tube [E]
            c, b = _coude((P[-1][1] - 2.02, P[-1][2]), (0, 1, 0)); p = p + c + _embout_durite(b, (0, 1, 0)); s0 = float(longueur(P)[int(np.abs(P[:, 1] + 19.05).argmin())])
            for s, fin in ((s0, "silicone_bleu"), (s0 + .32, "jaune_vif"), (s0 + .64, "cable_blanc")): a, t = au_long(P, s); p = p + rond(-.155, .155, .400, 14, fin).T(repere(a, t))
        else:                                                                   # B : virole serree a mi-chemin, ligature blanche au coude, puis raccord droit tourne vers l'avant [V], recoupe sur la photo de face du 960 (28kemb) [P], visse dans un petit bloc du rebord fixe [E]
            a, t = au_long(P, float(longueur(P)[int(np.abs(P[:, 2] + 80.4).argmin())])); p = p + revolution([(-.42, 0), (-.42, .385), (-.39, .405), (-.12, .405), (-.09, .425), (.09, .425), (.12, .405), (.39, .405), (.42, .385), (.42, 0)], 14, ALU, seuil=40).T(repere(a, t))
            i = int(np.hypot(P[:, 1] + 18.75, P[:, 2] + 67.75).argmin()); M = repere(P[i], norme(P[i + 1] - P[i - 1]), (1, 0, 0)); p = p + rond(-.07, .07, .392, 14, "cable_blanc").T(M) + boite((.34, .50), (-.10, .10), (-.11, .11), fin="cable_blanc", chanfrein=.02).T(M)
            d = norme(P[-1] - P[-2]); M = repere(P[-1], d); p = p + (rond(-.42, .30, .412, 14, ALU) + rond(.28, .62, .30, 12, ALU) + six_pans(.74, .30, fin=ALU, z0=.60) + rond(.88, 1.24, .22, 12, ALU) + six_pans(.56, .20, fin=ALU, z0=1.22)).T(M)
            e = P[-1] + d * 1.38; p = p + bloc([(-.30, -.62), (.34, -.62), (.34, .34), (-.30, .34)], 0, .34, .05, CORPS, bas=.05).T(repere(e, (0, 0, 1), (-1, 0, 0)) @ rot("Z", 180)) + vis6(.25, .11, "visserie", 0).T(repere(e + (0, -.44, .33), (0, 0, 1)))
    return p


# Trajets des deux durites, du premier raccord (paroi droite) au dernier, lus point par point sur l'image 6:50 d'un TBM 900 [V] (moyenne de deux calages de la camera) ; l'ecart en x, qu'une seule image ne donne pas,
# est choisi pour que B passe devant A et a cote du verin [E]. A longe la paroi derriere l'oeil du verin ; B la croise devant, longe le verin puis descend jusqu'a son raccord, recoupe en (-6,0 ; -23,2 ; -64,3) avec la photo de face du 960 [P].
DURITE_A = [(-6.928, -10.60, -85.18), (-6.93, -10.95, -84.1), (-6.93, -12.00, -82.9), (-6.93, -13.50, -80.9), (-6.93, -14.80, -79.1), (-6.93, -15.95, -77.95), (-6.92, -17.20, -76.90), (-6.86, -18.30, -76.35), (-6.80, -19.30, -76.08), (-6.86, -20.20, -76.02), (-6.928, -21.00, -76.02)]
DURITE_B = [(-6.928, -14.30, -85.18), (-6.86, -14.75, -84.0), (-6.62, -15.80, -82.6), (-6.52, -16.50, -81.3), (-6.42, -16.95, -80.2), (-6.32, -17.30, -79.0), (-6.22, -17.70, -77.2), (-6.20, -17.60, -74.5), (-6.18, -17.62, -72.0), (-6.12, -17.85, -69.9), (-6.05, -18.30, -68.2), (-6.00, -19.30, -67.65),
            (-5.95, -20.60, -67.60), (-5.90, -21.80, -67.10), (-5.93, -22.55, -65.95), (-5.98, -22.85, -65.25)]


def _embout_durite(b, d):
    """Embout lisse d'une grosse durite, son ecrou et sa bague sertie, visses sur le raccord qui finit en b ; d : du raccord vers la durite."""
    return (six_pans(.60, .36, fin=ALU) + rond(.34, 1.02, .235, 10, ALU) + rond(.90, 1.55, .412, 14, ALU)).T(repere(b, d))


def _coude_tole(p, n, vers, h=.46, l=.42):
    """Comme _coude, mais sur une tole quelconque : p, point de la tole ; n, sa normale."""
    a = v_(p); n = norme(n); b = a + n * h; c = b + norme(vers) * l; return balaye(coude([a - n * .02, b, c], .24, 45), .185, 9, ALU) + six_pans(.66, .24, fin=ALU).T(repere(a, n)), c


# ================================================================== ATTACHES (cote gauche ; le cote droit est le symetrique)
Y0, Z0, XD, ZD = K.PIVOT_T[1], K.PIVOT_T[2], K.DIR_ARBRE["x"], K.DIR_ARBRE["z"]; RA, RB, RC = K.PATTE_A["r"], K.PATTE_B["r"], K.PATTE_C["r"]
# Axes des pattes [C] : A sort du haut de la douille et passe sous la rotule de la platine, B passe pres du centre de l'anneau, C par son centre. Bouts : ceux de K, sauf la hauteur de la chape de A,
# deduite de la place de la rotule (H_ROT au-dessus de l'axe de la patte, mesure sur les photos) : 1,4 in plus bas que dans K.
H_ROT = 1.15; A0, B0, B1, C0, C1 = v_(K.t(XD, 29.05, ZD)), v_(K.t(XD + .10, Y0 + .15, Z0 - .70)), v_(K.PATTE_B["bout"]), v_(K.PATTE_C["depart"]), v_(K.PATTE_C["bout"]); _d = v_(K.ARBRE[1:]) - A0[1:]
A1 = v_((K.PATTE_A["chape"][0], A0[1] + (A0[2] - K.PATTE_A["chape"][2]) * math.tan(math.atan2(_d[0], -_d[1]) - math.asin(H_ROT / np.linalg.norm(_d))), K.PATTE_A["chape"][2]))
DA, DB, DC = norme(A1 - A0), norme(B1 - B0), norme(C1 - C0); LA, LB, LC = (float(np.linalg.norm(b - a)) for a, b in ((A0, A1), (B0, B1), (C0, C1)))
S_MOI = 1.50                                        # moignon ferme de la patte A : au-dela, rien de blanc sur les photos du 900 et du 960 [P] [V]
SA, SB, SC = 2.70, 1.95, 1.67                       # longueur du moignon forge de chaque patte
Z_COL = 1.96                                        # de l'axe de la chape a sa soudure sur le tube
MA = repere(A1, -DA, (1, 0, 0)); MFB, MFC = repere(B1, -DB, (1, 0, 0)), repere(C1, -DC, (1, 0, 0))      # chape et fourches : X = axe du boulon, Z = vers l'anneau
MP = repere((K.ARBRE_X[1], K.ARBRE[1], K.ARBRE[2]), (0, 0, 1), (1, 0, 0))                       # palier de l'arbre des trappes : origine au centre de la rotule, memes axes que l'avion
MR = repere(MP[:3, 3], (1, 0, 0), HAUT)              # rotule du palier : axe parallele a x
PYZ = repere((0, 0, 0), (1, 0, 0), (0, 1, 0))       # contour (Y, Z) extrude suivant X
TOLE = dict(p=(6.70, -19.40, -50.44), d=(0, .1339, .9910), e=.16, contour=[(.234, -.72), (.62, -.72), (1.62, -.10), (1.39, 6.70 - K.PATTE_RECENTRAGE["x"][0]), (.105, 3.16)], r=(0, .05, .30, .16, .18))      # tole de recentrage : dessus cale sur la came rentree ; contour (z, x) releve sur dix photos calees [C]


X_EXT = K.PALIER["x"][1] + .40                      # bord exterieur de l'anneau : il est plus profond que dans les cotes communes (1,2 in au lieu de 0,8) [C]
Y_COL = K.DIR_DOUILLE["y"][1] - .085                # haut du corps blanc de la douille : le collier brun prend le reste [C]


def _t(p): return v_(K.h(*p))


def noeud():
    """Piece forgee (repere T) : anneau de la rotule, douille des aiguilles, departs des trois pattes et talon de la tole de recentrage, relies par de larges conges [C]."""
    xa = K.PALIER["x"][0]; R = K.PALIER["r"]; yb = K.DIR_DOUILLE["y"][0]; a0, a1, b0, b1, c0, c1 = (_t(p) for p in (A0, A1, B0, B1, C0, C1)); da, db, dc = norme(a1 - a0), norme(b1 - b0), norme(c1 - c0)
    an = cylindre((xa + .012, Y0, Z0), (X_EXT - .015, Y0, Z0), R - .012, .05); do = cylindre((XD, yb, ZD), (XD, Y_COL, ZD), K.DIR_DOUILLE["r"], .03)
    f = union(union(do, cylindre(a0 + da * .1, a0 + da * S_MOI, RA, .12), r=.30), capsule((7.13, 28.40, -.50), (7.12, Y0 + .45, Z0 - .75), .72, .74), r=.45); f = union(f, an, r=R_COL)          # corps plein entre la douille et l'anneau
    f = union(f, cylindre(b0 + db * .5, b0 + db * SB, RB + .03, .02), r=.24)
    u = norme(dc[1:]); m = lambda q, v: (c0[1] + u[0] * q - u[1] * v, c0[2] + u[1] * q + u[0] * v); lug = prisme(adouci([m(.35, .60), m(1.76, .69), m(1.66, -.72), m(.35, -.72)], [0, .03, .10, 0]), PYZ, 6.66, 7.56, .06)
    f = union(f, lug, r=.26)          # depart de la patte C : talon forge a section rectangulaire, coupe d'equerre, dont le coin bas depasse du tube [C]
    r0 = (K.H2T @ np.r_[v_(TOLE["p"]), 1.0])[:3] + [0, 0, .21]; tal = prisme(adouci([(Y0 + .14, Z0 + 1.1), (r0[1] + .01, r0[2] + .03), (Y0 - .93, r0[2] + .02), (Y0 - 1.22, Z0 + .80), (Y0 - .6, Z0 + .3)], .05), PYZ, 6.56, 7.16, .03); f = union(f, tal, r=.12)          # talon ou la tole est soudee
    # usinages : faces de la douille, face interieure et face exterieure de l'anneau
    f = moins(f, cylindre((XD, Y_COL, ZD), (XD, Y_COL + 1.6, ZD), 1.12, 0), cylindre((XD, yb - 1.6, ZD), (XD, yb, ZD), 1.0, 0), cylindre((4.5, Y0, Z0), (xa + .012, Y0, Z0), R + .055, 0))
    return moins(f, cylindre((X_EXT - .015, Y0, Z0), (9.2, Y0, Z0), R - .045, 0))          # les alesages sont perces apres, le creux de l'anneau est fait a part : voir cuvette()


R_COL = .45                                         # conge entre la douille et l'anneau [C]


def trous_noeud():
    yb, yh = K.DIR_DOUILLE["y"]; return [((4.5, Y0, Z0), (9.2, Y0, Z0), 1.35, 12), ((XD, yb - .1, ZD), (XD, yh + .1, ZD), .60, 10)]


MT = repere(TOLE["p"], TOLE["d"], (-1, 0, 0))        # tole de recentrage : X vers l'interieur, Z vers l'avant, Y vers le bas ; origine sur l'arete arriere du dessus


def tole(c):
    """Tole de recentrage pliee en equerre (repere MT) : ame effilee soudee au talon de l'anneau, panneau en pointe cote anneau, bout libre un peu en biais a coins ronds [C], tendue sur des sections en L.
    Ce biais laisse passer la bride du corps de la jambe pendant le relevage. A droite, un trou a insert filete."""
    e = TOLE["e"]; P = np.array(adouci(TOLE["contour"], TOLE["r"], 12)); xm = P[:, 1].max(); A = lambda cz, cy, q, a0, a1, n: [(cz + q * math.cos(math.radians(t)), cy + q * math.sin(math.radians(t))) for t in np.linspace(a0, a1, n)]

    def section(x):
        Q = np.roll(P, -1, 0); k = (np.minimum(P[:, 1], Q[:, 1]) <= x) & (np.maximum(P[:, 1], Q[:, 1]) >= x) & (abs(P[:, 1] - Q[:, 1]) > 1e-9); z = P[k, 0] + (x - P[k, 1]) / (Q[k, 1] - P[k, 1]) * (Q[k, 0] - P[k, 0]); z0, z1 = z.min(), z.max()
        h = float(np.interp(x, [0, .6, 1.6, 2.6, 3.0], [.93, .76, .42, .24, e])); q = max(0.0, min(1.0, (h - e) / .12)); w = z1 - z0; ez, ri = min(e, .45 * w), min(.06, .2 * w); ro = min(.02 + .18 * q, .3 * w)
        if q > .99: aile = A(z0 + e + ri, e + ri, ri, 270, 180, 3) + [(z0 + e, h), (z0, h)]                                    # conge interieur, chant de l'ame
        else: aile = [(z0 + ez + ri, e), (z0 + ez + ri * .6, e + .002 + (h - e) * .3), (z0 + ez, e + .003 + (h - e) * .6), (z0 + ez * .9, h + .003), (z0, h - .02 * (1 - q))]
        return [(z1, 0), (z1, e)] + aile + A(z0 + ro, ro, ro, 180, 270, 4)
    X = [-.719, -.26, .04, .6, 1.6, 2.6, 3.02, 3.11, 3.20, 3.31, xm - .055, xm - .006]
    p = lisse(loft([(x, section(x)) for x in X], BLANC), 40).T(MT @ v_([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1]])) + soudure_talon(); o = objet(propre(p if c > 0 else p.T(S4)), "tole", angle=40)
    if c > 0: return o
    a, b = (pt(S4 @ MT, X_INS, y, Z_INS) for y in (-.1, .3)); return perce(o, [(a, b, .26, 14)])


def soudure_talon():
    """Cordon d'angle, grumeleux, entre le talon de l'anneau et l'ame de la tole, cote jambe [C]."""
    x = TOLE["p"][0] - 6.56; Y = np.linspace(.05, .77, 7); g = [-.03, .024, -.016, .026, -.018, .020, -.03]; V, F, UV = [], [], []; n = len(Y) - 1
    for y, d in zip(Y, g): z = .212; q = .115 + d; V += [(x - .03, y, z + .03), (x - .02, y, z - q), (x + q * .68, y, z - q * .68), (x + q, y, z + .02)]
    for i in range(n):
        for j in range(4): a, b = i * 4 + j, i * 4 + (j + 1) % 4; F.append((a, b, b + 4, a + 4)); UV.append([(j * .1, Y[i]), (j * .1 + .1, Y[i]), (j * .1 + .1, Y[i + 1]), (j * .1, Y[i + 1])])
    F += [(3, 2, 1, 0), tuple(n * 4 + j for j in range(4))]; UV += [[(0, 2), (.1, 2), (.1, 2.1), (0, 2.1)]] * 2; return lisse(Piece().ajoute(V, F, UV, BLANC), 80).T(MT)


X_INS, Z_INS = .75, .96                             # place de l'insert filete de la tole droite, relevee sur trois photos [C]


def cuvette():
    """Anneau de la rotule, tourne : face interieure dressee, cuvette conique profonde a bord arrondi du cote exterieur [C]."""
    xa = K.PALIER["x"][0]; R = K.PALIER["r"]; xb = X_EXT
    return revolution([(xa, .905), (xa, R - .04), (xa + .05, R), (xb - .09, R), (xb, R - .09), (xb, 1.27), (7.05, .905)], 32, BLANC, ferme=True, seuil=47).T(K.T2H @ repere((0, Y0, Z0), (1, 0, 0), (0, 1, 0)))


R_CH, X_CH, S_CH = 1.06, .90, .62                   # chape de A [C] : rayon de la barre, demi-largeur entre plats lateraux, demi-fente


def chape():
    """Bout arriere de la patte A (repere MA) : barre ronde a bout spherique, quatre plats fraises, fente en U ; cotes ajustees sur huit photos [C]."""
    R = R_CH; f = tourne([(.05 - R, 0)] + [(.05 - R * math.cos(t), R * math.sin(t)) for t in np.radians([12, 24, 36, 48, 60, 72, 90])] + [(1.10, R), (Z_COL, RA + .01), (Z_COL + .16, RA + .005), (Z_COL + .16, 0)], I4, 0)
    Mz = lambda z, x: repere((0, 0, 0), z, x); C = adouci([(-3, -1.0), (1.14, -1.0), (1.14, 1.0), (-3, 1.0)], [0, .62, .62, 0], 15)
    for d in (1, -1): f = moins(f, prisme(C, Mz((d, 0, 0), (0, 0, 1)), X_CH, 2, 0), prisme(C, Mz((0, d, 0), (0, 0, 1)), X_CH + .02, 2, 0), r=.02)
    return moins(f, prisme(adouci([(-2.5, -S_CH), (1.0, -S_CH), (1.0, S_CH), (-2.5, S_CH)], [0, .32, .32, 0], 15), Mz((0, 1, 0), (0, 0, 1)), -2, 2, 0), r=.03)


def fourche(r):
    """Bout des pattes B et C (repere MFB, MFC) : embout plein, deux meplats en cuillere, fente, bout rond."""
    e = .33; h = r - .06; f = inter(cylindre((0, 0, -1), (0, 0, 2.75), r + .015, 0), prisme(adouci([(-.50, -h), (4, -h), (4, h), (-.50, h)], [h * .94, 0, 0, h * .94], 15), repere((0, 0, 0), (1, 0, 0), (0, 0, 1)), -1, 1, .03), r=.05); Mz = repere((0, 0, 0), (0, 1, 0), (0, 0, 1))
    for s in (1, -1): f = moins(f, prisme(adouci([(-2, s * e), (1.02, s * e), (1.50, s * (e + .05)), (1.95, s * (r + .25)), (-2, s * (r + .25))], [0, .3, .25, 0, 0], 15), Mz, -2, 2, 0), r=.02)
    return moins(f, prisme(adouci([(-2, -.10), (1.26, -.10), (1.26, .10), (-2, .10)], [0, .095, .095, 0], 30), Mz, -2, 2, 0))


def bouchon(o, d, s, n, r):
    """Rivet creux qui ferme le trou d'event d'un tube, a la distance s de l'origine o ; n : cote ou il se trouve (repere T) [C]."""
    u = K.T2H[:3, :3] @ v_(n); u = norme(u - (u @ d) * d); return revolution([(-.05, 0), (-.05, .165), (.025, .165), (.05, .13), (.05, .075), (-.01, .06), (-.01, 0)], 8, ALU, fins=[ALU] * 4 + [NOIR] * 2).T(repere(o + d * s + u * r, u))


def _cordons():
    p = Piece()
    for o, d, z, r, g in ((B0, DB, LB - 2.70, RB, 3), (C0, DC, 2.24, RC, 4), (C0, DC, LC - 2.70, RC, 5)): p = p + cordon(o + d * z, d, r, g=g)
    a, s = _creux_b(RB + .015); v = [t for t in range(360) if s(math.radians(t), .74) <= SB]; k = max(range(len(v)), key=lambda i: (v[i] - v[i - 1]) % 360); v = v[k:] + [t + 360 for t in v[:k]]          # partie du tour qui sort de la douille
    return p + cordon(B0 + DB * SB, DB, RB + .015, n=max(5, round((v[-1] - v[0]) / 27)), g=2, arc=(v[0], v[-1]))


def _creux_b(r):
    """Le tube de la patte B croise la douille : direction (radians, autour de B) ou il s'en approche le plus, et fonction s(angle, rayon) = distance a partir de laquelle sa surface sort de ce rayon autour de l'arbre."""
    M = repere(B0, DB); a = v_(K.t(XD, 0, ZD)); u = K.T2H[:3, 1]; S = np.arange(.6, 5, .02); n = np.cross(DB, u); n = n if n @ (a - B0) > 0 else -n; x = np.linalg.inv(M)[:3, :3] @ n

    def s(t, q):
        P = B0 + DB * S[:, None] + r * (M[:3, 0] * math.cos(t) + M[:3, 1] * math.sin(t)); w = P - a; k = np.linalg.norm(w - (w @ u)[:, None] * u, axis=1) < q; return float(S[k].max() + .02) if k.any() else 0.0
    return math.atan2(x[1], x[0]), s


def _tube_b(z1, n=20):
    """Tube de la patte B : son depart, cache dans le noeud, est taille en biais pour laisser libre l'alesage de la douille."""
    a, s = _creux_b(RB); T = [a + 2 * math.pi * i / n for i in range(n)]; Z = [max(SB - .07, s(t, .68)) for t in T]; h = n // 2; per = 2 * math.pi * RB / n
    V = [(RB * math.cos(t), RB * math.sin(t), z) for t, z in zip(T, Z)] + [(RB * math.cos(t), RB * math.sin(t), z1) for t in T]; pl = lambda f, d: [(V[i][0] + d, V[i][1]) for i in f]
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; UV = [[(i * per, Z[i]), ((i + 1) * per, Z[(i + 1) % n]), ((i + 1) * per, z1), (i * per, z1)] for i in range(n)]
    C = [(0, n - 1, 1)] + [(n - i, n - i - 1, i + 1, i) for i in range(1, h - 1)] + [(h + 1, h, h - 1)]; F += C; UV += [pl(f, 5) for f in C]; f = tuple(range(n, 2 * n)); return Piece().ajoute(V, F + [f], UV + [pl(f, 8)], BLANC).T(repere(B0, DB))


def _tubes():
    """Tubes, bagues d'acier des chapes, rivets des trous d'event."""
    p = Piece()
    for o, d, z0, z1, r, n in ((C0, DC, SC - .20, LC - 2.68, RC, 22),): p = p + rond(z0, z1, r, n, BLANC).T(repere(o, d))
    p = p + _tube_b(LB - 2.68)
    X = repere((0, 0, 0), (1, 0, 0)); p = p + bague(-.34, .34, .155, .22, 8, ACIER).T(MFB @ X) + bague(-.34, .34, .155, .22, 8, ACIER).T(MFC @ X)
    an = v_((6.90, K.PIVOT[1], K.PIVOT[2])); return p + bouchon(B0, DB, 4.06 + (an - B0) @ DB, (.77, -.53, .36), RB) + bouchon(B0, DB, LB - 7.9, (.77, -.30, .50), RB) + bouchon(C0, DC, 4.67 + (an - C0) @ DC, (.32, .71, -.63), RC)


def sum_(g): return somme(list(g))


def attache(c):
    n = "ATTACHE_G" if c > 0 else "ATTACHE_D"; f = noeud(); yb, yh = K.DIR_DOUILLE["y"]; r = K.DIR_DOUILLE["r"]; ax = lambda r_, a, b: ((XD, a, ZD), (XD, b, ZD), r_)
    L = [usine(f, (5.65, 25.70, -3.75), (8.80, 31.0, 5.05), n + "_noeud", 850, BLANC, K.T2H, .05, cote=c, soin=[ax(r, Y_COL - .3, Y_COL), ax(r, yb, yb + .3)], trous=trous_noeud())]
    L.append(tole(c))
    for i, (q, M) in enumerate(((RB, MFB), (RC, MFC))): L.append(usine(fourche(q), (-.75, -.75, -.6), (.75, .75, 2.8), n + "_f%d" % i, 152, BLANC, M, .04, cote=c, plan=36, soin=[((-1, 0, 0), (1, 0, 0), .50)], trous=[((-2, 0, 0), (2, 0, 0), .20, 8)]))
    p = _tubes() + cuvette()
    if c < 0: p = p + revolution([(.03, .09), (.03, .268), (.15, .268), (.15, .09)], 14, SOMBRE, ferme=True).T(MT @ repere((X_INS, 0, Z_INS), (0, 1, 0)))          # insert de la tole droite
    q = _cordons(); return reunit(n, *L, *[lisse(x if c > 0 else x.T(S4), a) for x, a in ((p, 46), (q, 88))])


XB2, XB3 = -.21, .09                                # places en x des deux vis dorees basses, depuis le milieu du palier [F]


def platine(cote=1):
    """Palier gauche de l'arbre des trappes (repere MP, axes de l'avion) : corps rond qui tient la rotule, oreille, puis console en equerre qui descend devant la grosse gaine rouge. Vu de face, c'est la seule bande noire
presque verticale de la photo du 960 : x 3,58 a 4,22 a la hauteur de l'arbre, 3,82 a 4,46 plus bas, ressaut du cote exterieur [F]. Sa profondeur et son dos, caches, sont estimes [E].
    cote = -1 : palier droit, sans console : le verin passe juste dessous, et l'image 6:50 d'un TBM 900 ne montre rien qui pende a cet endroit [V]."""
    c = lambda L, R: adouci(L, R, 24)
    corps = prisme(enveloppe([(0, 0, .61), (-.62, .44, .16), (-.62, -.16, .16)], 26) if cote > 0 else enveloppe([(0, 0, .61), (.62, .20, .24)], 26), PYZ, -.32, .32, .045)
    if cote < 0: return corps
    oreille = prisme(enveloppe([(-1.10, .08, .30), (-.35, .15, .42)], 20), PYZ, -.08, .40, .035)
    ame = prisme(c([(-.02, -.34), (-.02, .20), (-.42, .50), (-2.92, .50), (-2.92, .02), (-1.30, -.40)], [.16, .16, .20, .06, .30, .30]), PYZ, .36, .56, .035)
    aile = prisme(c([(-.08, -.98), (.56, -.98), (.56, -2.92), (-.08, -2.92)], [.14, .02, .02, .22]), I4, .33, .50, .035); return union(union(corps, oreille, r=.10), union(ame, aile, cylindre((XB3, -2.40, .40), (XB3, -2.40, .56), .30, .02), r=.09), r=.10)


def trous_platine():
    """Logement borgne de la rotule, ouvert du cote de la jambe."""
    return [((-1, 0, 0), (.27, 0, 0), .455, 18)]


BRAS = [(3.82, -14.70, -69.80), (3.74, -14.30, -69.78), (3.40, -13.30, -69.80), (2.86, -12.20, -70.25), (2.66, -11.45, -71.30), (2.62, -11.30, -72.80), (2.62, -11.30, -74.90)]          # tube coude du palier au panneau avant [E]


def bras():
    """Tube noir qui porte le palier : il monte derriere l'ame blanche de la jambe, passe au-dessus de l'arbre et se boulonne sur le panneau de la cloison. Rien ne barre donc la gaine rouge, comme sur la photo du 960 ; trajet [E]."""
    p = balaye(souple([v_(q) for q in BRAS], .55), .185, 10, NOIR_P) + bloc(rect(1.30, 1.00, .16), 0, .13, .025, NOIR_P).T(tra(2.90, -11.30, K_PAN)) + revolution([(.12, 0), (.12, .30), (.22, .20), (.22, 0)], 12, NOIR_P).T(tra(2.90, -11.30, K_PAN))
    return p + somme([vis6(.34, .16, "visserie", 0).T(tra(2.90 + x, -11.30, K_PAN + .13) @ rot("Z", 25 * x)) for x in (-.44, .44)])


K_PAN = -75.00                                      # face avant du panneau qui ferme le haut de l'ouverture de la cloison (module soute)


def platines():
    soin = [((-.32, 0, 0), (.32, 0, 0), .61)]; f = "cadmium_jaune"
    L = [usine(platine(c), (-.40, -3.00 if c > 0 else -.70, -.70), (.62, .70 if c > 0 else .92, .72), "ATTACHE_PLATINES_%d" % c, 640 if c > 0 else 300, NOIR_P, MP, .045, cote=c, soin=soin, plan=38, trous=trous_platine()) for c in (1, -1)]
    # les trois points dores de la bande noire [F] : vis d'arret de la rotule au milieu du corps, vis couchee de l'oreille, vis du bas sur sa grande rondelle
    v = (vis6(.31, .16, f) + rond(-.03, .04, .20, 12, f)).T(tra(-.08, .08, .635)); p = v + (vis6(.34, .19, f) + rond(-.04, .09, .185, 12, f)).T(repere((-.115, -1.10, .08), (-1, 0, 0), (0, .5, 1)))
    p = p + (vis6(.42, .17, f) + rond(-.02, .06, .275, 14, f)).T(tra(XB3, -2.40, .60) @ rot("Z", 11)); b = bras(); return reunit("ATTACHE_PLATINES", *L, p.T(MP), v.T(MP).T(S4), lisse(b, 40), lisse(b.T(S4), 40))


def rotules():
    """Rotules des tourillons (bague noire du cote exterieur, claire du cote de la jambe [C]) et de l'arbre des trappes, celles-ci serties dans la platine."""
    Mx = K.T2H @ repere((6.78, Y0, Z0), (1, 0, 0), (0, 1, 0)); P = K.PALIER; r, rb, ra = P["r_bague"], P["r_bille"], P["alesage"]
    f = "acier_sombre"; p = revolution([(-.232, .700), (-.265, .718), (-.250, .856), (-.273, r), (.265, r), (.265, .725)], 24, NOIR, ferme=True, seuil=20, fins=[NOIR, f, ACIER, NOIR, NOIR, NOIR])          # face foncee et lisere clair serti [C]
    p = p + revolution([(-.37, ra), (-.37, .60), (-.355, .655), (0, .765), (.355, .655), (.37, .60), (.37, ra)], 24, ACIER, ferme=True, seuil=40, fins=[f, f, f, f, f, f, ACIER]); p = p.T(Mx)
    q = revolution([(-.255, .365), (-.255, .475), (.255, .475), (.255, .365)], 16, ACIER, ferme=True) + revolution([(-.31, .30), (-.31, .345), (0, .41), (.31, .345), (.31, .30)], 16, ACIER, ferme=True, seuil=40, fins=[ACIER, NOIR, NOIR, ACIER, ACIER])
    q = q.T(MR @ tra(0, 0, -.05)); return p + p.T(S4) + q + q.T(S4)


def paliers():
    """Aux deux bouts de chaque douille : collier d'acier bruni de la butee, presque aussi large qu'elle, et sa cage a aiguilles, bouts d'aiguilles clairs [C]."""
    d = K.DIR_DOUILLE["y"]; p = Piece(); n = 18; b = "acier_chaud"
    for y0, y1, s in ((Y_COL - .02, d[1] + .040, 1), (d[0] + .02, d[0] - .125, -1)):
        h = abs(y1 - y0); q = revolution([(0, .355), (0, .725), (h, .725), (h, .655), (h - .025, .475), (h - .040, .355)], n, NOIR, ferme=True, seuil=30, fins=[NOIR, b, b, NOIR, SOMBRE, SOMBRE]); q.m = [NOIR if m == SOMBRE and i % 2 else m for i, m in enumerate(q.m)]
        p = p + q.T(K.T2H @ repere((XD, y0, ZD), (0, s, 0), (1, 0, 0)))
    return p + p.T(S4)


CLOISON = -74.85                                    # face avant de la cloison pare-feu
BASE_A, BASE_B = dict(x=(A1[0] - 1.03, A1[0] + 1.30), y=(-16.50, -13.80)), dict(x=(B1[0] - .95, B1[0] + .95), y=(B1[1] - 1.65, B1[1] + .40))


def ferrures():
    """Ferrures ou se boulonnent les trois bouts de chaque attache : deux sur la cloison, une oreille sous le tube bas du bati moteur [E]."""
    L = []
    for c in (1, -1):
        Mb = repere(B1, MFB[:3, 0], (0, 0, 1)); z = CLOISON - B1[2]; bx, by = BASE_B["x"], BASE_B["y"]; f = prisme(enveloppe([(0, 0, .42), (z - .05, .75, .2), (z - .05, -.05, .2)], 24), Mb, -.078, .078, .015)
        f = union(f, pave(tra(sum(bx) / 2, sum(by) / 2, CLOISON + .012 + .09), bx[1] - bx[0], by[1] - by[0], .18, .04), r=.10)
        L.append(usine(f, (bx[0] - .05, by[0] - .1, CLOISON - .05), (bx[1] + .05, by[1] + .4, B1[2] + .5), "ferrure_B", 120, "cadmium_jaune", None, .045, cote=c, soin=[(B1 - MFB[:3, 0] * .1, B1 + MFB[:3, 0] * .1, .42)], plan=38, trous=[(B1 - MFB[:3, 0], B1 + MFB[:3, 0], .15, 10)]))
        Mc = repere(C1, MFC[:3, 0], (0, 0, 1)); q = bloc(adouci([tuple(v) for v in enveloppe([(0, 0, .42), (.85, -.95, .08), (-.85, -.95, .08), (.7, -1.02, .06), (-.7, -1.02, .06)], 12)], 0), -.078, .078, .02, BLANC, bas=.02, trous=[cercle(0, 0, .152, 10)]).T(Mc)
        for s in (1, -1): a, b = pt(Mc, .88, -.86, s * .11), pt(Mc, -.88, -.86, s * .11); q = q + balaye([a, (a + b) / 2, b], .07, 6, BLANC)
        L.append(q if c > 0 else q.T(S4))
    return reunit("ATTACHE_FERRURES", *L)


def boulons():
    p = Piece(); f = "cadmium_jaune"; tete = lambda d, h, z: six_pans(d, h, fin=f).T(repere((0, 0, z), (0, 0, -1)))
    for Mk in (MFB, MFC): M = Mk @ repere((0, 0, 0), (1, 0, 0), (0, 0, 1)); p = p + (rond(-.38, .38, .148, 9, f) + tete(.44, .17, -.34)).T(M) + ecrou_goupille(.44, .18, .145, f, .14, False, 9).T(M @ tra(0, 0, .345))
    for B, d, e, L in ((BASE_B, .38, .192, [(.28, .28), (.28, -.28), (-.28, .28), (-.28, -.28)]),):
        for dx, dy in L: x = B["x"][0] + dx if dx > 0 else B["x"][1] + dx; y = B["y"][0] + dy if dy > 0 else B["y"][1] + dy; p = p + vis6(d, .22, f, 0).T(tra(x, y, CLOISON + e) @ rot("Z", 31 * x + 47 * y))
    return p + p.T(S4)


def pieces():
    d = lambda p, nom, os_, libelle, ref, ecl, **k: dict(p=p if hasattr(p, "data") else fini(p, nom), nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=ecl, **k); C, T = "VERIN_CORPS", "VERIN_TIGE"
    return [
        d(corps_fut(), "VERIN_CORPS_FUT", C, "Corps du vérin hydraulique qui rentre et sort la jambe", "[O] [V]", (-9, 0, -2), densite=1.1, niv=5),
        d(palier_ar(), "VERIN_PALIER_AR", C, "Rotule arrière du vérin, dans la langue du corps", "[O]", (-13, 0, -2)),
        d(contacts(), "VERIN_CONTACTS", C, "Contacts électriques qui signalent le vérin sorti ou rentré et verrouillé", "[O] ; boucle de la gaine avant [P] ; place du contact arrière et suite de la gaine [E]", (-9, 5, -2), densite=1.2),
        d(tuyaux(), "VERIN_TUYAUX", C, "Tuyaux rigides et raccords qui alimentent les deux chambres du vérin", "[O] ; trajet [E]", (-9, 7, -2)),
        d(visserie(), "VERIN_VISSERIE", C, "Vis à six pans creux des contacts et de la platine sous le nez", "[O] [V]", (-9, 3, -2), niv=1),
        d(tige_chrome(), "VERIN_TIGE_CHROME", T, "Tige chromée du vérin, elle pousse et tire la jambe", "[O]", (-9, 0, 4), niv=5),
        d(oeil(), "VERIN_OEIL", T, "Œil de la tige, à rotule, monté sur l'axe chromé de la jambe", "[O] [P]", (-9, 0, 9), densite=1.3, niv=5),
        d(contre_ecrou(), "VERIN_CONTRE_ECROU", T, "Contre-écrou qui bloque l'œil au bout de la tige", "[O]", (-9, 0, 6.5)),
        d(support_ar(), "VERIN_SUPPORT_AR", "FIXE", "Patte, axe et écrou de l'œil arrière du vérin, sur la paroi droite", "place, écrou et œil nu [V] (TBM 900) ; patte [E]", (-14, 0, -6), atlas="S"),
        d(flexibles(), "VERIN_FLEXIBLES", "FIXE", "Flexibles hydrauliques du vérin et deux grosses durites anti-feu du côté droit", "[V] (TBM 900), raccord avant [P] ; écart en largeur et raccords de la paroi [E]", (-14, 6, -6), atlas="S"),
        d(attache(1), "ATTACHE_G", "FIXE", "Attache gauche de la jambe : tubes d'acier soudés", "[C]", (9, 3, 0), atlas="S", densite=1.2, niv=5),
        d(attache(-1), "ATTACHE_D", "FIXE", "Attache droite de la jambe : tubes d'acier soudés", "[C]", (-9, 3, 0), atlas="S", densite=1.2, niv=5),
        d(platines(), "ATTACHE_PLATINES", "FIXE", "Paliers noirs de l'arbre des trappes, leurs vis dorées et les tubes qui les portent", "[F] gauche ; palier droit, dos et tubes [E]", (0, 8, -3), atlas="S", densite=1.2),
        d(rotules(), "ATTACHE_ROTULES", "FIXE", "Rotules en acier : paliers des tourillons de la jambe et de l'arbre des trappes", "[C]", (0, 5, 4), atlas="S", densite=1.2),
        d(paliers(), "ATTACHE_PALIERS", "FIXE", "Cages à aiguilles des arbres de direction", "[C]", (0, 6, 2), atlas="S"),
        d(ferrures(), "ATTACHE_FERRURES", "FIXE", "Ferrures des attaches sur la cloison pare-feu et sur le bâti moteur", "[E]", (0, 4, -8), atlas="S"),
        d(boulons(), "ATTACHE_BOULONS", "FIXE", "Boulons des attaches, écrous à créneaux et goupilles", "[C] ; vis de cloison [E]", (0, 6, -10), atlas="S", niv=1)]
