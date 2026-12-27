# -*- coding: utf-8 -*-
"""MECANISME DES VOLETS du TBM 960 : trois rails, deux chariots et une chape a galets, deux verins a vis, transmission tournante, moteur, carenages des rails.
Les pieces sont dessinees en MILLIMETRES dans le plan de chaque rail (s vers l'arriere, h vers le haut, t vers le bout d'aile, origine sur l'axe virtuel du volet), puis posees par G.RAILS[k].mat() (dont l'axe Z est +t).
Contours : mouv_aile_mecavolet.py (lisible hors de Blender, pour les superposer aux gabarits)."""
import math
import numpy as np
import bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from mathutils.bvhtree import BVHTree
from geo import *
import formes as FO, fonte as FT, tolerie as T, atlas as AT
import cotes_aile as G, mouv_aile_mecavolet as V
from mouv_aile_mecavolet import coins, rond, sh, arc, h_peau, coque, stations, s_bf, FLANC_E, JOINT
K = 1 / 25.4; I4 = np.eye(4); P3 = lambda *p: np.array(p, float)
mil = lambda C: [(a * K, b * K) for a, b, *_ in C]                                   # contour en mm -> pouces
MR = {k: G.RAILS[k].mat() for k in "ICE"}
loc = lambda k, s, h, t=0.0, z=(0, 0, 1), x=None: MR[k] @ FO.repere((s * K, h * K, t * K), z, x)      # repere local pose dans le rail k : origine en mm, axes dans (s, h, t)
FINESSE = [1.0]                                                                       # 1 : piece vue de pres ; moins : au fond d'une fente ou derriere le longeron, vue a moins de 3 % dans tous les etats (refonte/ailes/mesures) : memes formes, moins de cotes, aretes sans chanfrein
def _nf(n): return n if FINESSE[0] >= 1 else max(6, round(n * FINESSE[0]))
def cachee(f, *a, fin=.62):
    FINESSE[0] = fin
    try: return f(*a)
    finally: FINESSE[0] = 1.0
rev = lambda P, n, fin, **o: revolution([(z * K, r * K) for z, r in P], _nf(n), fin, **o)      # revolution, profil (z, r) en mm
ext = lambda C, a, b, trous=(), fin="rail_creme", **o: extrusion(mil(C), a * K, b * K, [mil(t) for t in trous], fin, **o)
blo = lambda C, a, b, c=.8, fin="rail_creme", bas=0.0: FO.bloc(mil(C), a * K, b * K, c * K, fin, bas=bas * K) if FINESSE[0] >= 1 else FO.bloc(mil(C), a * K, b * K, 0, fin)
CREME = "rail_creme"


# ================================================================== visserie fermee, a empreinte ; base en z = 0, cotes en mm
def hexa(plat, h, tige_=0.0, fin="visserie", rondelle=0.0, d=None):
    """tete ou ecrou six pans ; rondelle : rayon ; tige_ : bout filete qui depasse ; dessous ouvert, contre la piece"""
    p = Piece(); e = 0.0
    if rondelle: p = p + rev([(-.3, rondelle), (1.0, rondelle), (1.0, 0)], 10, fin); e = .8
    p = p + (six_pans(plat * K, h * K, 0, fin, e * K) if FINESSE[0] >= 1 else ext([polaire(plat * .5774, 60 * i) for i in range(6)], e, e + h, fin=fin))
    if tige_: r = d or plat * .29; p = p + rev([(e + h - .5, r), (e + h + tige_, r * .82), (e + h + tige_, 0)], 7, fin)
    return p


def crenele(plat, h, r, fin="acier_usine", goup=True, rondelle=True):
    """ecrou a creneaux avec rondelle, bout filete et goupille fendue"""
    ro = plat * .47; ri = r + .1; hb = h * .62; e = 1.4 if rondelle else 0.0; fin_ = FINESSE[0] >= 1; p = ext([polaire(plat * .5774, 60 * i) for i in range(6)], e, e + (hb + .4 if fin_ else h), fin=fin)
    if rondelle: p = p + rev([(-.3, plat * .62), (e + .3, plat * .62), (e + .3, 0)], 12, "cadmium_jaune")
    for k in range(6 if fin_ else 0):      # creneau : dessus, dos, face et deux cotes ; pas de dessous
        a0, a1 = 60 * k + 9, 60 * k + 51; C = [polaire(ro, a0), polaire(ro, a1), polaire(ri - .6, a1), polaire(ri - .6, a0)]; V_ = [(x * K, y * K, z * K) for z in (e + hb, e + h) for x, y in C]; u = lambda i: (90 + V_[i][0] * 2 + k, V_[i][1] * 2 + V_[i][2]); Q = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; p = p + Piece().ajoute(V_, Q, [[u(i) for i in q] for q in Q], fin)
    p = p + rev([(e + hb - .5, r), (e + h + 1.2, r * .92), (e + h + 1.2, 0)], 8, fin)
    if goup and fin_: p = p + rev([(-ro * 1.12, 0), (-ro * 1.12, .85), (ro * 1.12, .85), (ro * 1.12, 0)], 4, "inox").T(FO.repere((0, 0, (e + (hb + h) / 2) * K), (1, 0, 0)))
    return p


def _taillee(r, h, bas, n, fin, lf, pf, fond="fond_vis"):
    """tete fendue d'un bloc, 3 n + 8 triangles : flanc, deux demi-lunes, parois et fond de la fente ; la fente suit X, dessous ouvert"""
    a = math.asin(min(.9, lf / 2 / r)); m = max(3, n // 2); A = [a + (math.pi - 2 * a) * k / m for k in range(m + 1)]; A = A + [t + math.pi for t in A]; N = len(A); V_ = [(r * math.cos(t) * K, r * math.sin(t) * K, z * K) for z in (h, bas, h - pf) for t in A]; T_, B, L = (lambda i: i % N), (lambda i: N + i % N), (lambda i: 2 * N + i % N)
    F = [(B(i), B(i + 1), T_(i + 1), T_(i)) for i in range(N) if i not in (m, N - 1)] + [(B(i), B(i + 1), L(i + 1), L(i)) for i in (m, N - 1)] + [tuple(range(m + 1)), tuple(range(m + 1, N))]; k = len(F); F += [(L(0), L(m), L(m + 1), L(N - 1)), (T_(0), T_(m), L(m), L(0)), (T_(m + 1), T_(N - 1), L(N - 1), L(m + 1))]
    return Piece().ajoute(V_, F, [[(V_[i][0] * (1.5 + V_[i][2] * 2) + (0 if q < k else .8), V_[i][1] * (1.5 + V_[i][2] * 2)) for i in f] if q >= N else [((A[i % N] + (6.2832 if i % N < f[0] % N else 0)) * r * K + 2, V_[i][2]) for i in f] for q, f in enumerate(F)], [fin] * k + [fond] * (len(F) - k))


def fendue(r, h=1.0, prof=3.0, fin="visserie", ang=0.0, lf=1.3, pf=.9, n=16):
    """vis fendue a tete cylindrique ou fraisee, a fleur de z = h"""
    return _taillee(r, h, -min(prof, .8), _nf(n), fin, lf, pf).T(rot("Z", ang))


def croix(r, h=0.0, prof=2.6, fin="vis_peinte", ang=0.0, n=10, pf=1.5, fond="fond_vis"):
    """vis cruciforme, tete a z = h ; l'empreinte est un vrai creux qui descend en pointe a h - pf, comme sur une vis Phillips ; h > .5 : tete a peine bombee posee sur la peinture, sinon fraisee ; dessous ouvert"""
    l, w = r * .58, r * .17; v = w * 1.12; X = [(l, -w), (l, w), (v, v), (w, l), (-w, l), (-v, v), (-l, w), (-l, -w), (-v, -v), (-w, -l), (w, -l), (v, -v)]; C = rond(0, 0, r, _nf(n)); q = 1.07 if h > .5 else .9; V_ = [(x * K, y * K, h * K) for x, y in X] + [(0, 0, (h - pf) * K)]; F = [((i + 1) % 12, i, 12)[::-1] for i in range(12)]
    return (_face([C, X[::-1]], h, 1, fin) + _lac([(a * q, b * q) for a, b in C], h - min(prof, 1.6), C, h, 1, fin) + Piece().ajoute(V_, F, [[(V_[i][0] + 7, V_[i][1]) for i in f] for f in F], fond)).T(rot("Z", ang))






# ================================================================== plaque usinee : contour, trous, poches a fond plat et conge, bandes nues autour des glissieres
def _dec(C, d): return FO.rentre(C, -d)                                              # contour direct decale vers l'exterieur


def _face(B, z, haut, fin, du=0.0):
    """polygone a trous dans le plan z (mm), tourne vers +z ou -z"""
    B = [[tuple(q) for q in b] for b in B]; plat = [q for b in B for q in b]; tri = tessellate_polygon([[Vector((x, y, 0)) for x, y in b] for b in B]); F, U = [], []
    for t in tri:
        a, b, c = t; s = (plat[b][0] - plat[a][0]) * (plat[c][1] - plat[a][1]) - (plat[b][1] - plat[a][1]) * (plat[c][0] - plat[a][0])
        if abs(s) < 1e-7: continue
        if (s < 0) == (haut > 0): b, c = c, b
        F.append((a, b, c)); U.append([((haut * plat[i][0]) * K + du + (0 if haut > 0 else 400), plat[i][1] * K) for i in (a, b, c)])
    return Piece().ajoute([(x * K, y * K, z * K) for x, y in plat], F, U, fin)


_nl = [0]
def _lac(C0, z0, C1, z1, sens, fin, suite=None):
    """ruban entre deux contours de meme longueur, z0 < z1 ; sens +1 : bord exterieur, -1 : bord d'un trou ou d'une poche ; fin : une finition, ou une par segment"""
    n = len(C0); assert n == len(C1), (n, len(C1)); V_ = [(x * K, y * K, z0 * K) for x, y in C0] + [(x * K, y * K, z1 * K) for x, y in C1]; F, U = [], []; _nl[0] += 1; dec = 1000.0 + 50 * _nl[0]; a = 0.0; w = max(math.hypot(z1 - z0, math.dist(C0[0], C1[0])), .3) * K
    for i in range(n):
        j = (i + 1) % n; l = math.dist(C1[i], C1[j]) * K
        if a > 8.0: a = 0.0; dec += 13.0
        q, u = (i, j, n + j, n + i), [(dec + a, 0), (dec + a + l, 0), (dec + a + l, w), (dec + a, w)]
        if sens < 0: q, u = q[::-1], u[::-1]
        F.append(q); U.append(u); a += l
    if isinstance(fin, str): return Piece().ajoute(V_, F, U, fin)
    p = Piece()
    for g in dict.fromkeys(fin): z = [i for i in range(n) if fin[i] == g]; p = p + Piece().ajoute(V_, [F[i] for i in z], [U[i] for i in z], g)
    return p


def plaque(C, z0, z1, trous=(), poches=(), bandes=(), fin=CREME, ch=.7, fin_bande="rail_nu", conge=2.4, fin_chant=None):
    """C : contour direct (mm). trous : (contour, finition, liste de finitions par segment ou None) ; les bords des trous et des poches sont vifs, arrondis par la carte de relief. poches : (contour, cote +1/-1, z du fond, [trous qu'elle contient]). bandes : (contour, numero du trou) : anneau nu autour d'une glissiere, sur les deux faces."""
    C = [tuple(q[:2]) for q in C]; vif = ch <= 0 or FINESSE[0] < 1; p = Piece(); haut, bas = ([C], [C]) if vif else ([_dec(C, -ch)], [_dec(C, -ch)]); dans = {i: q for q in poches for i in q[3]}; anneaux = {i: B for B, i in bandes}; bords = {}
    p = p + (_lac(C, z0, C, z1, 1, fin_chant or fin) if vif else _lac(C, z0 + ch, C, z1 - ch, 1, fin_chant or fin) + _lac(C, z1 - ch, haut[0], z1, 1, fin) + _lac(bas[0], z0, C, z0 + ch, 1, fin))
    for i, (H, f) in enumerate(trous):
        f = f or fin; q = dans.get(i); a = q[2] if q and q[1] < 0 else z0; b = q[2] if q and q[1] > 0 else z1; E = bords[i] = list(H)
        p = p + _lac(H, a, H, b, -1, f)
        for z, L, s in ((b, haut, 1), (a, bas, -1)):
            if q and q[1] == s: continue
            if i in anneaux: L.append(anneaux[i]); p = p + _face([anneaux[i], E], z, s, fin_bande, 60.0)
            else: L.append(E)
    for P, s, zf, idx in poches:
        D = _dec(P, -conge); L = haut if s > 0 else bas; L.append(P); ze = z1 if s > 0 else z0; N = [(zf, D), (zf + s * conge * .8, P), (ze, P)]
        for (za, A), (zb, B) in zip(N[:-1], N[1:]): p = p + (_lac(A, za, B, zb, -1, fin) if s > 0 else _lac(B, zb, A, za, -1, fin))
        p = p + _face([D] + [bords[i] for i in idx], zf, s, fin, 90.0)
    return p + _face(haut, z1, 1, fin) + _face(bas, z0, -1, fin)


def conforme(k, p, ecart=.3):
    """pose sur la peau d'intrados une piece dessinee a plat, x = s, y = t, z = vers le bas (mm) ; ecart : jeu sous la peau"""
    s, t, z = (p.v / K).T; p.v = np.c_[s, h_peau(k, s, t) - ecart - z, t] * K; return p.T(MR[k])


def semelle_e(P):
    """semelle mince du carenage externe fixe (piece 2148637 vue des deux faces) : rectangle devant le bossage, courte cote bout d'aile car l'aileron commence derriere, longue cote fuselage ; cinq vis fraisees"""
    s = P[:, 0, 0]; tl, tr = (lambda x: np.interp(x, s, P[:, 0, 2])), (lambda x: np.interp(x, s, P[:, -1, 2])); long = lambda a, b, n: [tuple(np.array(a) + (np.array(b) - a) * i / n + np.array([-(b[1] - a[1]), b[0] - a[0]]) / math.dist(a, b) * (.3 if a[0] < -300 and b[0] < -300 or a[1] < 0 else -.3) * math.sin(math.pi * i / n)) for i in range(1, n)]      # points un peu bombes : jamais alignes
    C = [(-345, -63, 8), *long((-345, -63), (-345, 53), 3), (-345, 53, 8), *long((-345, 53), (-226, 53), 3), (-226, 53, 6), (-209, float(tr(-209)) + 1)] + [(x, float(tr(x)) - 5) for x in (-209, -245, -280, -300)] + [(-306, 12), (-306, 0)] + [(x, float(tl(x)) + 5) for x in (-300, -280, -245, -210, -175, -140, -108)] + [(-108, float(tl(-108)) - 1), (-140, -73, 12), *long((-140, -73), (-305, -73), 4), (-305, -73, 20)]
    p = conforme("E", plaque(coins(C, 30), 0, 1.4, fin="fuselage_ext", ch=.3), 1.2); o = np.array([1, 0, 0]); q = Piece()
    for i, (a, t) in enumerate(((-334, 39), (-237, 39), (-334, -50), (-246, -61), (-151, -61))):
        h = h_peau("E", np.array([a, a + 5, a, a]), np.array([t, t, t, t + 5])); q = q + croix(4.4, .95, 1.3, "vis_peinte", 25 * i, 10, .8, "vis_peinte").T(loc("E", a, float(h[0]) - 1.7, t, norme_(((h[1] - h[0]) / 5, -1, (h[3] - h[0]) / 5)), (1, 0, 0)))
    return p + q


_DIR = [(math.sqrt(1 - ((i + .5) / 64) ** 2) * math.cos(2.39996 * i), math.sqrt(1 - ((i + .5) / 64) ** 2) * math.sin(2.39996 * i), (i + .5) / 64) for i in range(64)]
def _sans_faces_cachees(bm, portee=3.0):
    """retire les faces qu'aucun rayon ne relie au dehors de l'objet (base des vis, dessous des rondelles, bouts enfonces) : elles ne se voient jamais, l'objet est rigide. Les quadrilateres gauches sont d'abord coupes en triangles : leur centre serait sous la surface et ils passeraient a tort pour caches. Chaque triangle est eprouve en son centre, pres de ses coins et de ses milieux."""
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="BEAUTY", ngon_method="BEAUTY"); bm.normal_update(); t = BVHTree.FromBMesh(bm); D = [Vector(d) for d in _DIR]; mort = []; L = portee * IN
    for f in bm.faces:
        n = f.normal
        if n.length < .5: continue
        q = n.to_track_quat("Z", "Y"); R = [q @ d for d in D]; c = f.calc_center_median(); vu = False
        for p in [c] + [v.co * .86 + c * .14 for v in f.verts] + [(e.verts[0].co + e.verts[1].co) * .43 + c * .14 for e in f.edges]:
            for d in R:
                if t.ray_cast(p + n * 2e-6, d, L)[0] is None: vu = True; break
            if vu: break
        if not vu: mort.append(f)
    if mort: bmesh.ops.delete(bm, geom=mort, context="FACES")
    return len(mort)


def _nr(r): return 6 if r < 3 else 8 if r < 5 else 12 if r < 9 else 16 if r < 15 else 26      # cotes d'un trou, selon son rayon


def _sobre(C, tol=.10):
    """contour ferme sans les points qui s'ecartent de moins de tol (mm) de la ligne : les grands arcs des rails ont deux fois trop de points"""
    P = np.array([q[:2] for q in C], float); n = len(P); i = 0; j = int(np.linalg.norm(P - P[0], axis=1).argmax()); G_ = {i, j}; pile = [(i, j), (j, n)]
    while pile:
        a, b = pile.pop(); A, B = P[a], P[b % n]; u = B - A; l = max(np.linalg.norm(u), 1e-9)
        if b - a < 2: continue
        d = np.abs((P[a + 1:b, 0] - A[0]) * u[1] - (P[a + 1:b, 1] - A[1]) * u[0]) / l; k = int(d.argmax())
        if d[k] > tol: G_.add(a + 1 + k); pile += [(a, a + 1 + k), (a + 1 + k, b)]
    return [tuple(P[k]) for k in sorted(G_)]


def leger(p, nom, angle=35.0):
    """pond, sans les faces cachees : a reserver aux assemblages de vis, d'ecrous et de tubes (objet ouvert, dit dans la liste)"""
    return pond(p, nom, angle, True)


def pond(p, nom, angle=35.0, cache=False, filet_=None):
    """objet a normales ponderees : les conges restent doux, les grandes faces restent planes"""
    p.angle = angle; o = objet(p, nom, angle=angle); bm = bmesh.new(); bm.from_mesh(o.data); b = [e for e in bm.edges if len(e.link_faces) != 2]
    if b: print('   ', nom, 'bords ouverts avant allegement :', len(b), [np.round(np.array(v.co) / IN, 2).tolist() for v in b[0].verts])
    k = _sans_faces_cachees(bm) if cache else 0; s = [v for v in bm.verts if not v.link_faces]
    if s: bmesh.ops.delete(bm, geom=s, context="VERTS")
    if s or k: bm.to_mesh(o.data)
    bm.free()
    if filet_ is not None:      # filet_ : (matrice du repere de la vis, rayon exterieur en mm) ; aretes a rayon constant vives, les autres douces
        A, r = filet_; me = o.data; c = np.zeros(3 * len(me.vertices)); me.vertices.foreach_get("co", c); w = c.reshape(-1, 3) / IN; w = np.stack([w[:, 0], w[:, 2], -w[:, 1]], 1); q = (w @ np.linalg.inv(A)[:3, :3].T + np.linalg.inv(A)[:3, 3]) / K; R = np.hypot(q[:, 0], q[:, 1]); a = np.zeros(2 * len(me.edges), int); me.edges.foreach_get("vertices", a); a = a.reshape(-1, 2); s = np.zeros(len(me.edges), bool); me.edges.foreach_get("use_edge_sharp", s); z = (R[a] < r + .05).all(1) & (R[a] > 1).all(1); s[z] = np.abs(R[a[z, 0]] - R[a[z, 1]]) < .1; me.edges.foreach_set("use_edge_sharp", s)
    AT.normales_ponderees(o)
    if cache: o["ouvert"] = 1      # faces cachees retirees, voir _sans_faces_cachees
    return o




def _rail(R, k, z0, z1, cote, fond, contient):
    """plaque d'un rail : la glissiere est le trou 0, puis la liste R["trous"] ; contient : {nom de poche : genres ou indices des trous qu'elle entoure} ; parois de la glissiere noires, brunes de graisse aux deux bouts seulement"""
    g0, g1 = V.GLISSE[k]; gl = _sobre(R["glissiere"], .06); w = [math.degrees(math.atan2(p[0] + q[0], p[1] + q[1])) for p, q in zip(gl, gl[1:] + gl[:1])]
    trous = [(gl, ["graisse" if a < g0 - .3 or a > g1 + .3 else "rail_nu" for a in w])] + [(rond(s, h, r, _nr(r)), None) for g, s, h, r in R["trous"]]; poches = [(_dec(_sobre(c), 1.0) if k == "E" else _sobre(c), cote, fond, contient.get(n, [])) for n, c in R["poches"].items()]
    return plaque(_sobre(R["contour"]), z0, z1, trous, poches, [(_sobre(R["bande"], .06), 0)])


def bague(k, s, h, ri, re, z0, z1, fin="bronze", n=14, jz=.4): return rev([(z0 - jz, ri), (z0 - jz, re), (z1 + jz, re), (z1 + jz, ri)], n, fin, ferme=True).T(loc(k, s, h))


def rail_i():
    p = _rail(V.RI, "I", -V.EP, V.EP, 1, V.FOND_I, dict(ame=[3, 4, 5, 6, 7, 8])).T(MR["I"])      # trous 3 et 4 : grands allegements ; 5 a 8 : moyens
    for s, h in ((-309, 552), (-293.5, 401)): p = p + bague("I", s, h, 4.0, 6.2, -7, 7)
    for s, h, r in ((-212, 517.5, 7.5), (-94, 484, 7.5)): p = p + bague("I", s, h, 3.9, r, 6.8, 7.0, CREME, 14, .5)
    return p


def rail_e():
    p = _rail(V.RE, "E", -V.EP, V.EP, -1, V.FOND_E, dict(ame=[4, 5, 6, 7, 8, 9, 10])).T(MR["E"])
    for s, h in ((-209, 336), (-208, 216)): p = p + bague("E", s, h, 4.0, 9.4, -7, 7, "rail_nu", 18, .4)
    return p + bague("E", -95, 209, 3.0, 7.2, -7, 6.9, "acier_usine", 14, .5)


def rail_c():
    R = V.RC; g0, g1 = V.GLISSE["C"]; gl = _sobre(R["glissiere"], .06); w = [math.degrees(math.atan2(p[0] + q[0], p[1] + q[1])) for p, q in zip(gl, gl[1:] + gl[:1])]
    trous = [(gl, ["graisse" if a < g0 - .5 or a > g1 + .5 else "rail_nu" for a in w])] + [(rond(s, h, r, _nr(r)), None) for g, s, h, r in R["trous"]]; po = [(_sobre(c), 1, 1.5, []) for c in R["poches"].values()] + [(_sobre(c), -1, -1.5, []) for c in R["poches"].values()]
    return plaque(_sobre(R["contour"]), -6.0, 6.0, trous, po, [(_sobre(R["bande"], .06), 0)], conge=2.0).T(MR["C"])


# ================================================================== chariots
NOYES = dict(I=(1,), E=(1, 2))                                                      # boulons a tete noyee cote rail : la vis du verin passe devant
R_BUTEE = dict(I=8.7, E=7.8)                                                         # rayon de la butee de bout de vis : elle passe a 0,3 mm de l'ame des chariots
def _chariot(k, triangles):
    """plaque a nervures et bossages, coulee par champ de distances (pouces, repere du rail) : ame de 27 a 30 mm du plan du rail, nervures et bossages du cote du rail ; nervures relevees sur les photos des faces cote rail (2148563 et 2148581)"""
    D = V.CHARIOT_I if k == "I" else V.CHARIOT_E; sg = 1 if k == "I" else -1; g0, g1 = [np.array(q) for q in V.GAL[k]]; B = [np.array(q[:2]) for q in D["bloc"]]; bo = [np.array(q[:2]) for q in D["boulons"]]
    Z = lambda a, b: (min(sg * a, sg * b) * K, max(sg * a, sg * b) * K); cyl = lambda c, r, a, b, ch=.7: FT.cylindre((c[0] * K, c[1] * K, Z(a, b)[0]), (c[0] * K, c[1] * K, Z(a, b)[1]), r * K, ch * K)

    def nerv(P, e, a, b=28.0, r=1.0):
        """nervure le long d'une ligne brisee, epaisseur e, de |t| = a a b"""
        F = []
        for p, q in zip(P[:-1], P[1:]): p, q = np.array(p), np.array(q); u = (q - p) / np.linalg.norm(q - p); n = np.array([-u[1], u[0]]) * e / 2; F.append(FT.prisme(mil([p - n - u * e * .3, q - n + u * e * .3, q + n + u * e * .3, p + n - u * e * .3]), I4, *Z(a, b), r * K))
        return FT.union(*F) if len(F) > 1 else F[0]
    ame = FT.prisme(mil(D["contour"]), I4, *Z(V.T_AME, V.T_FACE), .5 * K); px = lambda *P: [q[:2] for q in V._ce(P)]
    if k == "I":
        N = [nerv([g1, (-1, 407), (-37, 388.5)], 7.5, 14.5), nerv([g0, g1], 7.5, 14.5), nerv([g0, B[2] + (-2, 4)], 7.0, 14.5), nerv([g1, (64, 412)], 6.0, 17), nerv([g1, (40, 457)], 6.5, 18), nerv([g0, (-77.5, 452.5)], 6.5, 18), nerv([(-76, 408), (-105, 419)], 4.0, 26.0, 28.4, .4), nerv([(59, 400), (24, 413)], 4.0, 26.4, 28.4, .3)]
        rb, rp = 12.0, (5.4, 5.4, 4.4, 4.4)
    else:
        N = [nerv(px((350, 700), (384, 545)), 5.4, 14.5), nerv(px((360, 735), (985, 735)), 5.8, 14.5), nerv(px((626, 530), (985, 668)), 7.0, 14.5), nerv(px((1010, 680), (1022, 618)), 5.5, 20), nerv(px((300, 700), (252, 652)), 6.0, 21), nerv(px((384, 512), (626, 518)), 9.0, 14.5), nerv(px((880, 560), (988, 491)), 3.6, 26.4, 28.4, .3)]
        rb, rp = 9.8, (5.4, 5.4, 5.4, 5.0)
    bos = [cyl(g0, rb, 11.9, 28.5), cyl(g1, rb, 11.9, 28.5)] + [cyl(b, r, 6.2, 28.5, .3) for b, r in zip(B, rp)]      # bossages des axes, piliers du bloc
    f = FT.union(FT.union(ame, *N, *bos[:2], r=3.0 * K), *bos[2:], r=1.4 * K); tr = V.ECR[k]; Dv = V.VERIN[k]; pt = lambda o, u, x: (*((o + u * x) * K), sg * ZV * K); W = V.vis_au_volet(k)
    f = FT.moins(f, *[FT.cylindre(pt(o, u, l + 14), pt(o, u, Dv["bout"][1] + 2), (Dv["r_vis"] + .6) * K, 0.0) for o, u, l in W], *[FT.cylindre(pt(o, u, Dv["bout"][0] - .8), pt(o, u, Dv["bout"][1] + 2), (R_BUTEE[k] + .9) * K, 0.0) for o, u, l in W])      # la vis et sa butee balaient ce passage quand le volet sort
    f = FT.moins(f, *[cyl(b, 2.9, 5, 32, .0) for b in bo], *[cyl(bo[i], 4.95, 12, 27.9, 0.0) for i in NOYES[k]], cyl(tr, 4.9, 24, 32, 0.0), *[cyl(b, 2.5, 25.0, 32, 0.0) for b in B])
    P = np.array(D["contour"]); lo, hi = np.r_[P.min(0) - 2, min(sg * 5, sg * 32)] * K, np.r_[P.max(0) + 2, max(sg * 5, sg * 32)] * K
    return FT.coule(f, lo, hi, "MVOLET_CHARIOT_" + k, triangles, CREME, M=MR[k], pas=.030)


def _axes(k):
    """axes de galets (tete bronze cote volet, ecrou crenele de l'autre cote), bloc d'ecrou et sa bague d'acier sombre, vis fendues, boulons vers la nervure du volet, temoins rouges"""
    D = V.CHARIOT_I if k == "I" else V.CHARIOT_E; sg = 1 if k == "I" else -1; p = Piece(); m = lambda s, h, t, z=1, x=None: loc(k, s, h, sg * t, (0, 0, sg * z), x)
    for i, (s, h) in enumerate(V.GAL[k]):
        p = p + rev([(-14.2, 0), (-14.2, 5.9), (26.0, 5.9), (26.0, 7.9), (30.9, 7.9), (30.9, 0)], 16, "bronze").T(m(s, h, 0)) + crenele(15.0, 6.6 if k == "I" else 5.8, 4.6).T(m(s, h, -12.4, -1, (math.cos(i + .3), math.sin(i + .3), 0)))
    B = np.array([q[:2] for q in D["bloc"]]); c = B.mean(0); u = B[1] - B[0]; u /= np.linalg.norm(u); v = np.array([-u[1], u[0]]); l = (B - c) @ np.stack([u, v], 1); x1, y0, y1 = abs(l[:, 0]).mean(), l[:2, 1].mean(), l[2:, 1].mean(); r = 6.2
    C = coins([(-x1 - r, y0 - r, r), (x1 + r, y0 - r, r), (x1 + r, y0 + r + 1, 5), (x1 + 2.6, y0 + r + 6, 5), (x1 + 2.6, y1 - r - 6, 5), (x1 + r, y1 - r - 1, 5), (x1 + r, y1 + r, r), (-x1 - r, y1 + r, r), (-x1 - r, y1 - r - 1, 5), (-x1 - 2.6, y1 - r - 6, 5), (-x1 - 2.6, y0 + r + 6, 5), (-x1 - r, y0 + r + 1, 5)], 30)
    tr = (np.array(V.ECR[k][:2]) - c) @ np.stack([u, v], 1); q = plaque(C, -6.4, .4, [(rond(*tr, 4.3, 14), None)], ch=.9) + rev([(-7.0, 3.6), (-7.0, 6.0), (-6.2, 6.0), (-6.2, 4.9), (.65, 4.9), (.65, 3.6)], 16, "rail_nu", ferme=True).T(tra(tr[0] * K, tr[1] * K, 0))      # bloc : z = -t local ; bague d'acier sombre des tourillons, a fleur cote rail
    for i, (x, y) in enumerate(l): q = q + fendue(5.0, .35, 1.5, "visserie", (35, -60, 10, 80)[i], n=14).T(tra(x * K, y * K, .4 * K)) + (ext([(x + 3, y + 5.2), (x + 5.8, y + 7.2), (x + 5.0, y + 8.4), (x + 2.2, y + 6)] if y > 0 else [(x - 1, y + 5.2), (x + 1, y + 5.2), (x + .8, y + 8.6), (x - .8, y + 8.6)], .1, .62, fin="pion_raye") if i % 2 == 0 else Piece())
    M = I4.copy(); M[:2, 0], M[:2, 1], M[2, 2] = u, v, 1; M[:3, 3] = (*(c * K), 0); q = q.T(M); S = np.diag([1, 1, -sg, 1.0]); S[2, 3] = 0; p = p + q.T(MR[k] @ S)      # le dessus du bloc regarde le rail
    for i, b in enumerate(D["boulons"]):
        p = p + rev([(26.9, 0), (26.9, 4.6), (27.6, 4.6), (27.6, 2.8), (30.2, 2.8), (30.2, 6.0), (34.6, 6.0), (34.6, 0)], 10, "visserie").T(m(b[0], b[1], 0)) if k == "I" and i == 3 else p + rev([(29.9, 0), (29.9, 6.0), (32.4 if k == "E" and i else 34.6, 6.0), (32.4 if k == "E" and i else 34.6, 0)], 10, "visserie").T(m(b[0], b[1], 0)) + (fendue(4.6, .35, .9, "visserie", 25 + 40 * i, n=12) if i in NOYES[k] else hexa(9.5, 4.2, 0, "cadmium_jaune", 6.2)).T(m(b[0], b[1], 27.0, -1))      # tetes noyees la ou passe la vis
    return p


def galet(k, n=18):
    """galet et ses deux joues, d'une piece : il roule sur la paroi haute de la glissiere"""
    c, r, a = ("C", 18.5, 9.6) if k == "C" else (k[0], 21.0, 11.5); i = 0 if k == "C" else int(k[1]) - 1; b = 6.4 if k == "C" else 7.4; s, h = V.GAL[c][i]
    p = rev([(-a, 6.1), (-a, r), (-b, r), (-b, V.RG), (b, V.RG), (b, r), (a, r), (a, 6.1)], n, "rail_nu", ferme=True, fins=["acier_usine"] * 3 + ["rail_nu"] + ["acier_usine"] * 4)
    for q in (0, 120, 240): p = p + rev([(a - .1, 1.9), (a + .3, 1.7), (a + .3, 0)], 6, "vis_noire").T(tra(13.4 * math.cos(q * RAD) * K, 13.4 * math.sin(q * RAD) * K, 0))      # trois ergots : la rotation se voit
    return p.T(loc(c, s, h))


def chariot(k, triangles): o = _chariot(k, triangles); return o


# ================================================================== verins a vis : dessines une fois (mm) dans leur repere, x le long de la vis depuis le pivot, y vers le haut, z = |t| ; miroir pour le verin externe
NOIR = "verin_volet_noir"; AX = np.array([29.7, 22.9]); ZV = 17.5                     # axe de l'arbre d'entree dans ce repere ; plan de la vis
def _mv(k):
    r = G.RAILS[k]; p, e = r.sht(G.pivot(r)), r.sht(G.ecrou(r, 0.0)); u = (e - p)[:2]; u = u / np.linalg.norm(u); M = I4.copy(); M[:2, 0] = u; M[:2, 1] = (-u[1], u[0]); M[2, 2] = 1 if k == "I" else -1; M[:3, 3] = (p[0] * K, p[1] * K, 0); return MR[k] @ M
MV = {k: _mv(k) for k in "IE"}; L0 = {k: float(np.linalg.norm(np.array(V.ECR[k][:2]) - G.RAILS[k].sht(G.pivot(G.RAILS[k]))[:2])) for k in "IE"}      # longueur pivot -> ecrou, volet rentre
FX = ((1, 0, 0), (0, 1, 0))                                                          # repere tourne : Z le long de la vis, X vers le haut


def fente(r, h, fin="visserie", ang=0.0, lf=1.2, n=5):
    """petite vis a tete fendue, posee sur z = 0"""
    return _taillee(r, h, -.4, _nf(2 * n), fin, lf, min(h + .2, .9)).T(rot("Z", ang))


def roue(r0, r1, n, z0, z1, fin, a=.30):
    """bague ou arbre cannele : n dents"""
    C = []
    for k in range(n): C += [polaire(r1, 360 * (k + q) / n) for q in (-a / 2 - .02, a / 2 + .02)] + [polaire(r0, 360 * (k + q) / n) for q in (.5 - a / 2, .5 + a / 2)]
    return ext(C, z0, z1, fin=fin)


def filet(r, prof, pas, x0, x1, n, fin, main=-1):
    """filet a helice reelle le long de Z (mm) : deux flancs par spire, bouts fermes ; main -1 : pas a gauche ; UV = cylindre deroule"""
    m = int((x1 - x0 - pas) / pas * n); V_, F, U = [], [], []; c = 2 * math.pi * r / n * K
    for i in range(m + n + 1): f = main * 2 * math.pi * i / n; V_.append(((r - prof) * math.cos(f) * K, (r - prof) * math.sin(f) * K, (x0 + pas * i / n) * K))
    for i in range(m + 1): f = main * 2 * math.pi * i / n; V_.append((r * math.cos(f) * K, r * math.sin(f) * K, (x0 + pas * (i / n + .5)) * K))
    R, C = (lambda i: i), (lambda i: m + n + 1 + i); q = lambda i, j: ((i % n) * c, j)
    for i in range(m):
        a = (i % n) * c; z = [V_[t][2] for t in (R(i), R(i + 1), C(i + 1), C(i), R(i + n), R(i + n + 1))]
        for T_, uv in (((R(i), R(i + 1), C(i + 1), C(i)), ((a, z[0]), (a + c, z[1]), (a + c, z[2]), (a, z[3]))), ((C(i), C(i + 1), R(i + n + 1), R(i + n)), ((a, z[3]), (a + c, z[2]), (a + c, z[5]), (a, z[4])))):
            F.append(T_[::main]); U.append(list(uv)[::main])
    g = len(V_); V_ += [(0, 0, (x0 + pas) * K), (0, 0, (x1 - pas) * K)]
    for bord, som, sens in (([R(i) for i in range(n + 1)] + [C(0)], g, -main), ([R(i) for i in range(m, m + n + 1)] + [C(m)], g + 1, main)):
        for i in range(len(bord)): a, b = bord[i], bord[(i + 1) % len(bord)]; T_ = (a, b, som)[::sens]; F.append(T_); U.append([(V_[j][0] + 30, V_[j][1] + 30 * sens) for j in T_])
    return Piece().ajoute(V_, F, U, fin)


def _corps(k, tri):
    """corps du reducteur : cylindre a meplats autour de l'arbre, carter de la vis, oreille du pivot ; fondus par conges"""
    M = MV[k]; o = [0, 0, 1.0]; c = lambda x, y, r, a, b, ch=.6: FT.cylindre((x * K, y * K, a * K), (x * K, y * K, b * K), r * K, ch * K); oc = [polaire(20.2 / math.cos(math.pi / 8), 22.5 + 45 * i) for i in range(8)]
    corps = FT.inter(c(*AX, 21.0, 9.2, 46.4), FT.prisme(mil([(x + AX[0], y + AX[1]) for x, y in oc]), I4, 8 * K, 48 * K, .8 * K)); carter = FT.prisme(mil(coins([(19, -13.5, 6), (47, -13.5, 6), (47, 22, 4), (19, 22, 4)])), I4, (8.6 if k == "I" else 9.4) * K, 33.5 * K, 3.0 * K)
    ore = FT.prisme(mil(FO.enveloppe([(0, 0, 10.4), (24, 7, 15.0)], 24)), I4, 11.8 * K, 23.2 * K, .8 * K); f = FT.moins(FT.union(corps, carter, ore, r=2.6 * K), c(0, 0, 5.6, 5, 30, 0)); lo, hi = np.array([-12, -16, 7.0]) * K, np.array([53, 46, 48.0]) * K
    if k == "E": S = np.array([1, 1, -1.0]); return FT.coule(lambda P: f(P * S), np.array([lo[0], lo[1], -hi[2]]), np.array([hi[0], hi[1], -lo[2]]), "MVOLET_CORPS_" + k, tri, NOIR, M=M @ np.diag([1, 1, -1, 1.0]), pas=.045)
    return FT.coule(f, lo, hi, "MVOLET_CORPS_" + k, tri, NOIR, M=M, pas=.045)


def _habille(k):
    """tube, collier, brides, vis et pastille du verin ; externe : boite du capteur de position a coins creuses, connecteur attache a son cable en boucle (photos de la vraie piece) ; interne : seconde bride et disque cote rail, sans boite (figure 7.2.5 C)"""
    I = k == "I"; D = V.VERIN[k]; rt, rs, (c0, c1, rc), b = D["r_tube"], D["r_nez"], D["collier"], D["bout_tube"]; p = Piece(); m = lambda x, y, z, Z=(0, 0, 1), X=None: MV[k] @ FO.repere((x * K, y * K, z * K), Z, X)
    p = p + rev([(51, 0), (51, 10.3), (56.5, 10.3), (60.0, rt + .25), (63, rt), (c0 - 2.2, rt), (c0, rc), (c1 - 4.5, rc), (c1, rs + .4), (c1 + .1, rs), (b - .8, rs), (b, rs - 1.0), (b, 0)], 20, NOIR).T(m(0, 0, ZV, *FX))      # tube a collier et nez
    p = p + blo(coins([(-19, 8.5, 0), (-24, 14, 0), (-24, 33.5, 0), (-18, 39.5, 0), (18, 39.5, 0), (24, 33.5, 0), (24, 14, 0), (19, 8.5, 0)]), 44.6, 53.0, 1.0, NOIR, bas=.6).T(m(0, 0, 0, *FX))      # bride cote tube, coins abattus
    for i, (y, z) in enumerate(((-18.5, 15), (-18.5, 32), (18.5, 15), (18.5, 32))): p = p + fente(3.1, 1.5, "visserie", 35 * i + 20).T(m(53.0, y, z, *FX))
    rq, yb = (1.6, -.6) if I else (5.5, 11.0); Q = coins([(6.2, yb, rq), (53.2, yb, rq), (53.2, 46.4, rq), (6.2, 46.4, rq)], 31); H4 = [(x, y) for x in (11, 48.4) for y in (yb + 4.8, 41.6)]; rd = 19.0 if I else 10.0      # externe : bas de la bride rogne de 11 mm, au ras de la peau (le carenage passe la)
    p = p + plaque(Q, 45.6, 50.8, [] if I else [(rond(x, y, 1.8, 8), "fond_vis") for x, y in H4], fin=NOIR, ch=.7).T(MV[k]) + rev([(50.3, 0), (50.3, rd), (52.8, rd), (53.6, rd - .8), (53.6, 0)], 24, NOIR).T(m(*AX, 0))      # bride carree cote arbre et son disque
    if I:      # quatre vis fendues ; seconde bride, coin bas degage pour la joue de la fourche ; disque dans l'ajour du rail
        for i, (x, y) in enumerate(H4): p = p + fendue(3.9, .55, 1.0, "visserie", (20, 75, 130, 50)[i], n=14).T(m(x, y, 50.8))
        p = p + blo(coins([(16, -.6, 1), (53.2, -.6, rq), (53.2, 46.4, rq), (6.2, 46.4, rq), (6.2, 12, 1)], 31), 8.6, 13.6, .7, NOIR, bas=.7).T(MV[k]) + rev([(-1.4, 0), (-1.4, 20.4), (-.4, 21.2), (8.8, 21.2), (8.8, 0)], 28, NOIR).T(m(*AX, 0))
    p = p + rev([(-.6, 0), (-.6, 5.4), (.5, 5.4), (.5, 0)], 14, NOIR).T(m(29.7, 43.1, 30, (0, 1, 0))) + fente(4.1, 2.6, "visserie", 40).T(m(29.7, 43.6, 30, (0, 1, 0))) + rev([(-.3, 0), (-.3, 5.9), (.35, 5.9), (.35, 0)], 14, "cadmium_jaune").T(m(33, -13.5, 26, (0, -1, 0)))      # vis de graissage dessus, pastille d'inspection dessous
    for z in (11.4, 23.6): s = 1 if z > 20 else -1; p = p + rev([(-1.4, 4.75), (-1.4, 7.0), (.3, 7.0), (.3, 4.75)], 16, "bronze", ferme=True).T(m(0, 0, z, (0, 0, s)))      # bague bronze du pivot
    return p if I else p + _capteur(m)


def _capteur(m):
    """verin externe : boite du capteur et sa platine, connecteur a bague crenelee parallele a l'arbre, coude, cable en boucle bride par un collier noir, coude d'entree dans la boite, cable vers le longeron"""
    x0, x1, ya, yh, z0, z1, zp = 1.5, 47.0, 24.4, 60.5, -21.0, 8.9, 13.4; cre = lambda cx, cy, r, a0, a1, n=5: [(cx + r * math.cos((a0 + (a1 - a0) * i / n) * RAD), cy + r * math.sin((a0 + (a1 - a0) * i / n) * RAD)) for i in range(n + 1)]
    flute = lambda a, b, d: [(b - (b - a) * i / 5, yh - d * math.sin(math.pi * i / 5)) for i in range(6)]
    A = [(x0, ya), (x1 - 5.5, ya)] + cre(x1, ya, 5.5, 180, 90, 4)[1:] + [(x1, yh - 17)] + cre(x1 - 2, yh - 4, 13, 270, 180, 6) + flute(14, 24, 2.6) + [(x0 + 3, yh), (x0, yh - 3)]; B = [(x1 - 17, yh - 13.5), (x1, yh - 18), (x1, yh - 1.5), (x1 - 1.5, yh), (x1 - 9, yh)] + flute(26, x1 - 9.6, 3.0)[1:]
    p = blo(A, z0, z1 + .6, .8, NOIR, bas=.8).T(MV["E"]) + blo(B, z0 + 6.2, z1 + .5, .5, NOIR, bas=.7).T(MV["E"]) + blo(coins([(2, 14, 3), (57.5, 14, 3), (57.5, yh + 1.2, 4), (2, yh + 1.2, 3)], 31), z1, zp, .7, NOIR, bas=.7).T(MV["E"])
    p = p + fendue(3.9, .5, 1.0, "visserie", 60, n=14).T(m(x0 + 8, yh - 6.5, z0, (0, 0, -1)))
    for y in (20.0, yh - 5): p = p + fente(3.8, 2.4, "visserie", 25 + y).T(m(52.6, y, z1, (0, 0, -1)))
    cx, cy, hx, hy = -8.0, 41.2, 8.0, 69.4; q = lambda z: m(cx, cy, z)      # connecteur : bague a neuf dents, collerette nervuree, manchon, cone, tube mince
    p = p + roue(11.6, 13.5, 9, 69, 85, "anodise_noir", .5).T(q(0)) + rev([(84.6, 0), (84.6, 8.0), (86.4, 8.0), (87.6, 6.4), (87.6, 0)], 14, "gaine_noire").T(q(0)) + rev([(-8, 0), (-8, 7.0), (30, 7.0), (35, 12.6), (53, 12.6), (53.4, 10.6), (65.2, 10.6), (65.4, 12.0), (66.6, 12.0), (66.8, 9.0), (69.4, 9.0), (69.4, 0)], 14, "gaine_noire").T(q(0))
    for i in range(6): p = p + boite((10.2 * K, 12.0 * K), (-.9 * K, .9 * K), (52.6 * K, 66.0 * K), "gaine_noire").T(q(0) @ rot("Z", 60 * i + 12))
    S = lambda P, pas=8: FO.souple([tuple(np.array(v) * K) for v in P], pas * K); bal = lambda P, r, n=8, fin="gaine_noire", pas=11: FO.balaye(S(P, pas if FINESSE[0] >= 1 else pas * 1.5), r * K, _nf(n), fin, True).T(MV["E"])
    p = p + bal([(cx, cy, -5), (cx, cy + .6, -10), (cx, cy + 5, -13.2), (cx, cy + 11.5, -13.4)], 7.0, 8, pas=6) + bal([(cx, cy + 9, -13.4), (cx, cy + 16, -11), (cx, cy + 18.5, -3), (cx, cy + 18.5, 25), (cx + 4, cy + 21, 35.5), (hx - 4, hy - 3, 36), (hx, hy - .4, 26), (hx, hy, 0), (hx, hy - .1, -6)], 4.6)
    p = p + bal([(hx, hy, 2), (hx, hy, -7), (hx, hy - 2.9, -11.6), (hx, yh - .6, -12)], 6.6, 8, pas=5) + rev([(-.6, 0), (-.6, 8.4), (1.6, 8.4), (2.4, 7.0), (2.4, 0)], 14, "gaine_noire").T(m(hx, yh, -12, (0, 1, 0)))      # coude d'entree et sa collerette contre la boite
    C = FO.enveloppe([(cx, cy, 7.7), (cx, cy + 18.5, 5.0)], 18); p = p + blo(C, 10, 14.2, .3, "anodise_noir", bas=.3).T(MV["E"]) + boite((cx - 12.2) * K * np.array([1, 0]) + np.array([0, (cx - 6.6) * K]), ((cy + 5) * K, (cy + 12) * K), (8.6 * K, 15.6 * K), "anodise_noir", .02).T(MV["E"])
    e = _sortie_cable(); return p + bal([(cx, cy, 86), (cx - 1, cy + 2, 93), (cx - 8, cy + 7.5, 100), (cx - 23, cy + 12, 101.5), tuple(e)], 4.6, 8, pas=13)


def _sortie_cable(dehors=9.0):
    """point du verin externe ou son cable traverse le longeron, dans le repere du verin"""
    return (np.linalg.inv(MV["E"]) @ MR["E"] @ np.array([(S_LONG["E"] - dehors) * K, 289.0 * K, -101.5 * K, 1.0]))[:3] / K


def support(k):
    """attache du pivot : interne, equerre blanche a quatre boulons et fourche orientable d'acier (vraie piece et figure 7.2.5 C) ; externe, etrier boulonne sur les quatre trous du rail"""
    sg = 1 if k == "I" else -1; p = Piece(); S = V.SUPPORT_I if k == "I" else V.SUPPORT_E; cx, cy = S["centre"]; a = S.get("incl", 0.0); Mk = lambda s, h, t, z=(0, 0, 1), x=None: loc(k, s, h, sg * t, (z[0], z[1], sg * z[2]), x)
    W = np.diag([1, 1, sg, 1.0]); R = W @ tra(cx * K, cy * K, 0) @ rot("Z", a); l, h = S["l"] / 2, S["h"] / 2; zp = 10.4 if k == "I" else 8.7; xd = l if k == "I" else 4.0; p = p + plaque(coins([(-l, -h, 8), (xd, -h, 8 if k == "I" else 0), (xd, h, 8 if k == "I" else 0), (-l, h, 8)], 30), 7.06, zp, fin="train_blanc", ch=.7).T(MR[k] @ R)
    if k == "E": p = p + plaque(coins([(0, -h, 0), (l, -h, 8), (l, h, 8), (0, h, 0)], 30), 7.06, 8.0, fin="train_blanc", ch=.3).T(MR[k] @ R)
    for i, (s, y) in enumerate(S["trous"]): p = p + fendue(4.4, .2, .8, "visserie", 30 + 50 * i, n=12).T(Mk(s, y, 8.0)) if k == "E" and i % 2 else p + hexa(8.0, 3.8, 1.8, "visserie", 5.6).T(Mk(s, y, zp - .1)) + ext([(3.5, 4.4), (5.0, 3.8), (8.0, 7.6), (6.4, 8.2)], .5, 1.0, fin="pion_raye").T(Mk(s, y, zp - .1))
    if k == "I":
        p = p + blo([(-9.7, 10.2), (-9.7, 16.0), (-5.2, 25.4), (5.2, 25.4), (9.7, 16.0), (9.7, 10.2)], -8.6, 11.6, .8, "train_blanc", bas=.8).T(MR["I"] @ tra(cx * K, cy * K, 0) @ FO.repere((0, 0, 0), (0, 1, 0), (-1, 0, 0)))      # bossage demi-hexagonal, axe vertical
        dos = [(-9.2, 386.4), (9.2, 386.4)] + [(9.2 * math.cos(q * RAD), 409 + 9.2 * math.sin(q * RAD)) for q in range(0, 181, 15)]; dos = [(x + cx, y) for x, y in dos]
        for t0, t1 in ((7.3, 10.9), (24.3, 27.9)): p = p + blo(dos, t0, t1, .5, "acier_nu", bas=.5).T(MR["I"])
        p = p + blo([(x + cx, y) for x, y in ((-9.2, 386.4), (9.2, 386.4), (9.2, 392.5), (-9.2, 392.5))], 10.5, 24.7, .1, "acier_nu").T(MR["I"]) + rev([(-1.6, 0), (-1.6, 9.0), (1.2, 9.0), (1.2, 0)], 16, "acier_nu").T(loc("I", cx, 366.0, 17.5, (0, -1, 0))) + crenele(14.0, 6.6, 4.6, "acier_nu", True, False).T(loc("I", cx, 364.9, 17.5, (0, -1, 0), (1, 0, .3)))
    else:
        p = p + blo([(-19, 8.5), (-12.4, 8.5), (-12.4, 24.2), (11, 24.2), (11, 27.8), (-16, 27.8), (-19, 24.8)], -9.5, 9.5, .6, "train_blanc", bas=.6).T(MV[k] @ FO.repere((0, 0, 0), (0, -1, 0), (1, 0, 0)))      # etrier : ame devant le pivot, joue du dehors
        p = p + (rev([(-3.3, 8.2), (-3.3, 9.2), (.25, 9.2), (.25, 13.6), (1.5, 13.6), (3.0, 12.2), (3.8, 10.0), (3.4, 8.2)], 16, "caoutchouc_noir", ferme=True) + rev([(-14, 0), (-14, 9.1), (-3.2, 9.1), (-3.2, 8.0), (-13, 8.0), (-13, 0)], 14, "caoutchouc_noir")).T(FO.repere((*G.RAIL_E.pt(*TROU_CABLE)[:2], float(G.LONGERON_AR(G.RAIL_E.pt(*TROU_CABLE)[0]))), (.03995, 0, -1.0)))      # passe-fil dans le trou du longeron (AILE_LONGERON_AR est perce la, rayon 9,5) et manchon ferme derriere : le cable y monte de 4,5 mm quand le verin pivote
    q = G.RAILS[k].sht(G.pivot(G.RAILS[k])); p = p + rev([(4.6 if k == "I" else 8.4, 0), (4.6 if k == "I" else 8.4, 6.4), (7.4 if k == "I" else 11.0, 6.4), (7.4 if k == "I" else 11.0, 4.6), (28.0, 4.6), (28.0, 0)], 14, "acier_usine").T(Mk(q[0], q[1], 0)) + crenele(13.0, 6.2, 4.4, "acier_usine").T(Mk(q[0], q[1], 27.7, x=(.6, .8, 0)))
    return p


def _axe_vis(k): q = G.RAILS[k]; e = V.ECR[k]; s0, h0, t0 = q.sht(G.pivot(q)); return loc(k, s0, h0, t0, (e[0] - s0, e[1] - h0, 0), (0, 0, 1))


def vis(k):
    """vis a filet reel (pas a gauche dans l'espace : l'ecrou s'eloigne quand l'arbre tourne) et butee de bout, argentee, percee en croix"""
    D = V.VERIN[k]; r = D["r_vis"]; M = _axe_vis(k); a, b = D["bout"]; x0, x1 = D["fil"]
    p = filet(r, .95 if k == "I" else .72, G.PAS_VIS[k], x0, x1, 5, "vis_noire").T(M); R = R_BUTEE[k]; C = [polaire(R, w) for w in (-52, -26, 0, 26, 52)]; C = C + [(-x, y) for x, y in C][::-1]
    p = p + rev([(a, 0), (a, R + .1), (a + 1, R + .5), (a + 4.4, R + .5), (a + 5, R), (a + 6, R), (a + 6, 0)], 18, "acier_usine").T(M) + blo(coins([(*c, 0) for c in C]), a + 5.6, b, .9, "acier_usine").T(M)
    for s in (1, -1): p = p + rev([(R - .6, 0), (R - .6, 1.9), (R + .06, 1.9), (R + .06, 0)], 10, "fond_vis").T(M @ FO.repere((0, 0, (b - 3.6) * K), (s, 0, 0)))
    return p


def ecrou(k):
    """ecrou a tourillons : nez cylindrique, corps noir a coins abattus, deux plaquettes d'acier a quatre larges vis fendues, bague crenelee"""
    I = k == "I"; c = 13.0 if I else 11.0; n0, rn, x1, r1 = (-25.5, 8.7, 17.0, 9.0) if I else (-16.0, 8.2, 13.6, 8.6); m = lambda x, y, z, Z=(0, 0, 1), X=None: MV[k] @ FO.repere(((x + L0[k]) * K, y * K, z * K), Z, X)
    p = blo(coins([(-c, -c + 3.4), (-c + 3.4, -c), (c - 3.4, -c), (c, -c + 3.4), (c, c - 3.4), (c - 3.4, c), (-c + 3.4, c), (-c, c - 3.4)]), ZV - 8.9, ZV + 8.9, .9, NOIR, bas=.9).T(m(0, 0, 0))
    p = p + rev([(n0, 0), (n0, rn - .7), (n0 + .7, rn), (-c - 2.5, rn), (-c - 1.5, rn + .5), (-c + .5, rn + .5), (-c + .5, 0)], 20, NOIR).T(m(0, 0, ZV, *FX)) + roue(r1 - 1.0, r1, 10, c - .5, x1, "acier_usine", .55).T(m(0, 0, ZV, *FX))
    for z, Z in ((ZV + 8.7, 1), (ZV - 8.7, -1)): p = p + rev([(-.5, 0), (-.5, 6.4), (.5, 6.4), (.5, 4.3), (3.0 if Z > 0 else 8.6, 4.3), (3.4 if Z > 0 else 9.0, 3.9), (3.4 if Z > 0 else 9.0, 0)], 16, "acier_nu").T(m(0, 0, z, (0, 0, Z)))      # tourillons, rondelles
    b = 9.4 if I else 8.2; w = 8.2
    for s in (1, -1):
        F = ((0, s, 0), (1, 0, 0)); p = p + blo(coins([(-b, -w, 1.6), (b, -w, 1.6), (b, w, 1.6), (-b, w, 1.6)], 46), -.4, 1.3, .35, "acier_usine").T(m(0, s * c, ZV, *F))
        for i, (x, z) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))): p = p + fente(3.1, .75, "inox", (20, 95, 60, 140)[i], .9, 5).T(m(x * (b - 3.7), s * (c + 1.3), ZV + z * (w - 3.7), *F))
    return p


def arbre(k):
    """arbre d'entree cannele : traversant sur le verin interne, d'un seul cote sur l'externe"""
    m = lambda z, Z=1: MV[k] @ FO.repere((AX[0] * K, AX[1] * K, z * K), (0, 0, Z)); bout = lambda z, Z, l=15.0: rev([(-.6, 0), (-.6, 5.6), (5.2, 5.6), (5.2, 0)], 12, "acier_usine").T(m(z, Z)) + roue(5.9, 7.0, 10, 4.8, l, "acier_usine", .42).T(m(z, Z)); return bout(53.6, 1) + (bout(-1.4, -1, 19.0) if k == "I" else Piece())


# ================================================================== transmission
CR = "acier_usine"
def _joint(z, sens, boulon=True, n=11, r=21.5):
    """accouplement : manchon cannele perce en croix avec son boulon, soufflet de caoutchouc du cardan (cinq gradins, 2,1 fois le diametre du tube sur la figure 7.2.5 B), collet ; z = debut du manchon, sens = vers le tube ; r : rayon du plus gros anneau"""
    S = np.diag([1, 1, sens, 1.0]); S[2, 3] = z * K; b0 = min(12.2, r - 1.6); g = lambda x: b0 + (x - 12.2) * (r - b0) / 9.3; rm = 10.6 if r > 15 else 9.7; p = rev([(0, 0), (0, rm - .8), (.8, rm), (23, rm), (23, 0)], n, CR).T(S)      # bouts fermes : leger() retire ce qui est cache, il lui faut des volumes
    p = p + rev([(19, 0), (19, g(12.4)), (22.6, g(20)), (27.5, g(21.5)), (31.5, g(20)), (33, g(18.2)), (37.5, g(17.5)), (39, g(15.8)), (44, g(15)), (45.5, g(13.4)), (58, min(12, r - .7)), (58, 0)], n, "joint_caoutchouc").T(S)
    if r < 15: p = p + rev([(-10.0, 0), (-10.0, 2.3), (-9.6, 2.7), (9.6, 2.7), (10.0, 2.3), (10.0, 0)], 10, "cadmium_jaune").T(tra(0, 0, (z + sens * 10) * K) @ FO.repere((0, 0, 0), (0, 1, 0)))      # pres de la peau : goupille a fleur
    elif boulon: p = p + (hexa(8.0, 4.2, 0, "cadmium_jaune", 0).T(FO.repere((0, 10.0 * K, 0), (0, 1, 0))) + hexa(8.0, 3.4, 2.2, "cadmium_jaune", 0).T(FO.repere((0, -10.0 * K, 0), (0, -1, 0)))).T(tra(0, 0, (z + sens * 10) * K))
    return p


B_DEB = [0, 38.8, 24, 24, 24]; B_FIN = [150, 24, 24, 24, 38.8]                       # debut et fin des manchons depuis les points nominaux (mm)
def bielle(i):
    """tube d'aluminium, un joint a soufflet a chaque bout, bouts d'arbre des paliers ; soufflet reduit au bout du verin externe, ou l'axe passe a 15 mm de la peau"""
    a, b = map(np.array, G.BIELLES[i]); l = float(np.linalg.norm(b - a)) * 25.4; M = FO.repere(tuple(a), tuple(b - a), (0, 1, 0)); r = G.R_BIELLE * 25.4; z0, z1 = B_DEB[i], l - B_FIN[i]
    p = _joint(z0, 1, i > 0, n=6 if i == 0 else 13, r=19.8 if i == 1 else 21.5) + _joint(z1, -1, i > 0, n=6 if i == 0 else 13, r=10.6 if i == 4 else 21.5) + rev([(z0 + 54, 0), (z0 + 54, r), (z1 - 54, r), (z1 - 54, 0)], 8 if i == 0 else 16, "bielle_alu")
    for z, s, ok in ((z0, 1, i in (2, 3, 4)), (z1, -1, i in (1, 2, 3))):
        if ok: p = p + rev([(-8.5, 0), (-8.5, 5.6), (1.0, 5.6), (1.0, 0)], 12, CR).T(_z(z, s))
    return p.T(M)


def _z(z, s): S = np.diag([1, 1, s, 1.0]); S[2, 3] = z * K; return S


def _axe(j):
    """repere d'un palier : Z le long de la bielle, X vers l'arriere, Y vers le haut"""
    a, b = G.BIELLES[j + 1 if j < 3 else 4]; x = G.FERRURES_LOGEMENT[j]; P = G.ligne_bielles(x); return FO.repere(tuple(P), tuple(np.array(b) - a), (0, 0, -1.0))


def palier(j):
    """palier AVIAC : corps noir a deux bossages, bride en deux coquilles a filet clair, chapeaux, deux vis six pans"""
    M = _axe(j); C = FO.enveloppe([(0, 0, 20), (-13.5, 15.5, 7.6), (13.5, 15.5, 7.6)], 22); B = FO.enveloppe([(0, 0, 22.4), (-14.5, 17, 8.8), (14.5, 17, 8.8)], 22)
    p = blo([(-x, y) for x, y in C], 0, 21.4, 1.0, NOIR).T(tra(0, 0, 7.4 * K) @ np.diag([-1, 1, -1, 1.0])) + ext(B, 7.2, 11.5, fin=NOIR) + ext(FO.rentre(B, .45), 11.3, 12.1, fin=CREME) + blo(B, 11.9, 16.0, .7, NOIR) + rev([(-16.6, 0), (-16.6, 13.6), (-15.8, 14.8), (-13.6, 14.8)], 16, NOIR) + rev([(15.6, 14.6), (19.6, 14.6), (19.6, 0)], 16, NOIR)
    for s in (-1, 1): p = p + hexa(8.0, 4.0, 0, "cadmium_jaune", 5.4).T(FO.repere((s * 13.5 * K, 15.5 * K, -13.8 * K), (0, 0, -1)))
    return p.T(M)


def _plancher(M, X, z, jeu):
    """hauteur Y (mm, repere M) du point (X, z) situe `jeu` pouces au-dessus de la face exterieure de la peau d'intrados"""
    y = -40.0
    for _ in range(8): P = (M @ np.array([X * K, y * K, z * K, 1.0]))[:3]; y += (float(G.y_bas(float(P[0]), float(P[2]))) + jeu - float(P[1])) / float(M[1, 1]) * 25.4
    return y


def ferrure(j):
    """petite nervure blanche visible dans l'encoche du panneau : ame aux percages de la figure 7.2.5 D (un grand rond, deux moyens, un petit, deux triangles courbes contre le palier), corniere du bord arriere a deux vis six pans, pied sur le longeron"""
    x = G.FERRURES_LOGEMENT[j]; M = _axe(j); P = G.ligne_bielles(x); e = float(G.y_haut(x, P[2]) - G.y_bas(x, P[2])); f = e / 6.8; av = -(float(G.LONGERON_AR(x)) - P[2]) * 25.4 + 4.5; hb = lambda X: (float(G.y_haut(x, P[2] - X * K)) - .22 * e - P[1]) * 25.4 - 4; ar = 34 * f + 2
    bas = lambda X, y, z=17.4: max(y, _plancher(M, X, z, .25 if X < av + 22 else .40 if j == 2 and X > -26 else .19))      # au-dessus de la semelle du longeron, puis de la doublure : les ferrures 3 et 4 sortaient de l'aile de 6 et 11 mm
    C = [(av, bas(av, -46 * f), 2)] + ([(av + 21, bas(av + 21, -46 * f), 3)] if j else []) + [(av + 25, bas(av + 25, -46 * f), 3)] + ([(-27.5, bas(-27.5, -99), 1), (-25.5, bas(-25.5, -99), 2)] if j == 2 else []) + [(ar - 4, bas(ar - 4, -26 * f), 5), (ar, bas(ar, -20 * f), 5), (ar, hb(ar), 5), (av, hb(av), 5)]; arcb = lambda r, a, b, n: [(r * math.cos((a + (b - a) * i / n) * RAD), r * math.sin((a + (b - a) * i / n) * RAD)) for i in range(n + 1)]
    if j < 3:
        ht = hb(0); B_ = sorted((z[0], z[1]) for z in C if z[1] < -8 and av + 20 < z[0] < ar - .5); q = lambda X: float(np.interp(X, *zip(*B_))) + 5.0; g_ = [z for z in arcb(28, 186, 268, 10) if z[1] > q(z[0]) + 1.4]; T1 = coins([(-54 * f, q(-54 * f), 5), (-33, 1, 5)] + g_[1:] + [(g_[-1][0] + 1.5, q(g_[-1][0] + 1.5), 2)], 30)      # bas parallele au bord de l'ame, 5 mm de metal
        T2 = coins([(ar - 7, 7, 3), (ar - 7, min(43, hb(ar) - 12), 4), (13, min(43, hb(ar) - 12), 4), (22, 28)], 30)
        F = [(rond(3, ht - 23, 13.0, 16), None), (rond(-46 * f, 26, 11.0, 14), None), (rond(-26, 51, 7.0, 10), None), (rond(-74 * f, -14 * f, 10.0, 12), None), (_sobre(T1, .25), None), (_sobre(T2, .25), None), (rond(0, 0, 16.4, 12), None)] + ([(rond(-47.5, 6, 5.0, 8), None)] if j == 2 else [])      # le dernier : passage du cable de gauchissement
    else: F = [(coins([(av + 9, max(-28 * f, bas(av + 9, -99) + 6), 9), (ar - 15, max(-16 * f, bas(ar - 15, -99) + 6), 9), (ar - 15, hb(ar) - 13, 9), (av + 9, hb(av) - 13, 9)], 30), None)]
    p = plaque(coins(C, 46), 16.3, 18.4, F, fin="aile_int_blanc", ch=0)
    y0, y1 = -19 * f, hb(ar) - 1; p = p + blo(coins([(18.2, y0, 0), (35, y0, 5), (35, y1, 5), (18.2, y1, 0)], 30), ar - 2.0, ar, .4, "aile_int_blanc").T(_yz())
    for y in (y1 - 10, y1 - 10 - 34 * f): p = p + hexa(9.5, 4.6, 0, "visserie", 0).T(FO.repere((ar * K, y * K, 27.5 * K), (1, 0, 0)))
    z0, z1 = max(-44 * f, bas(av, -99, 35)), hb(av) - 2; p = p + blo([(18.2, z0), (36, z0), (36, z1), (18.2, z1)], av - .3, av + 2.0, .4, "aile_int_blanc").T(_yz())
    for y in (z0 + 14, z1 - 14): p = p + hexa(9.5, 4.6, 0, "visserie", 0).T(FO.repere(((av + 2) * K, y * K, 27.5 * K), (1, 0, 0)))
    return p.T(M)


def _yz(): return np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])      # contour (z, y) extrude le long de X (retourne les faces : determinant negatif)


def sortie():
    """coupelle ronde sur la paroi du fuselage, serree par un collier a vis, trois voiles autour du moyeu ; bouchon six pans dessous (figure 7.2.5 C)"""
    a, b = map(np.array, G.BIELLES[0]); M = FO.repere(tuple(G.SORTIE_FUSELAGE), tuple(b - a), (0, 1, 0)); up = lambda q, r, z, Z=None: FO.repere((r * math.cos(q * RAD) * K, r * math.sin(q * RAD) * K, z * K), Z or (math.cos(q * RAD), math.sin(q * RAD), 0), (0, 0, 1))
    p = rev([(-12, 0), (-12, 24), (-9, 27.5), (1, 28.5), (2, 31), (12, 31), (12.4, 28.4), (3.4, 25.5), (3.4, 14.8), (13, 13.2), (14.6, 11.8), (14.6, 0)], 12, NOIR) + rev([(2.6, 30.4), (2.6, 33.2), (10, 33.2), (10, 30.4)], 12, "inox", ferme=True)
    for q in (40, 160, 280): p = p + boite((12.6 * K, 27.4 * K), (-1.8 * K, 1.8 * K), (2.6 * K, 10.4 * K), NOIR, .03).T(rot("Z", q))
    p = p + blo(coins([(-8, 32, 0), (8, 32, 0), (8, 40, 3), (-8, 40, 3)]), 2.6, 10.0, .6, "inox", bas=.6).T(FO.repere((0, 0, 0), (0, 0, 1), (0, 1, 0)) @ rot("Z", -90)) + rev([(-13.5, 0), (-13.5, 3.6), (-8, 3.6), (-8, 2.4), (11, 2.4), (11, 0)], 10, "visserie").T(FO.repere((36.5 * K, 0, 6.3 * K), (0, 1, 0)))
    return (p + rev([(26.5, 0), (26.5, 11.5), (30, 11.5), (31, 10.0), (31, 0)], 16, NOIR).T(up(180, 0, -3)) + hexa(15.0, 6.5, 0, "visserie").T(up(180, 30.8, -3))).T(M)


def accouplement():
    """moyeu a cannelures interieures qui sort de la coupelle du fuselage et recoit l'arbre du verin interne"""
    a, b = map(np.array, G.BIELLES[0]); M = FO.repere(tuple(b), tuple(b - a), (0, 1, 0)); d = [(8.0 if i % 2 else 7.2) for i in range(20)]
    return (rev([(-68.5, 0), (-68.5, 9.6), (-59, 9.6), (-57, 10.4), (-36, 10.4), (-35.2, 9.8), (-35.2, 8.2), (-40, 8.0), (-40, 0)], 20, CR) + ext([polaire(q, 18 * i) for i, q in enumerate(d)], -41, -39.6, fin="fond_vis")).T(M)


def moteur():
    """moto-reducteur AVIAC 6157-1 sous le plancher, d'apres la figure 7.2.5 B : carter a couvercle, capot arriere, boite des contacts a l'avant, moteur cylindrique parallele aux bielles, equerre et platines a pans, sorties a deux cames, patte ; millimetres, X vers la gauche, Y vers le haut, Z vers l'avant, origine sur l'axe des sorties"""
    M = tra(*G.MOTEUR_VOLET); g = "gris_boitier"; p = Piece(); plat = lambda C, a, b, c=0, fin=g: blo([(x, -z) for x, z in C], a, b, c, fin).T(M @ FO.repere((0, 0, 0), (0, 1, 0), (1, 0, 0)))      # contour en plan (x, z), hauteurs a a b
    vert = lambda X, Y, Z, fin=g, c=.02: boite((X[0] * K, X[1] * K), (Y[0] * K, Y[1] * K), (Z[0] * K, Z[1] * K), fin, c).T(M)
    H = [(-49, -122), (40, -122), (40, 26), (32, 30), (26, 38), (18, 42), (18, 61), (-42, 61), (-49, 52)]; p = p + plat(H, -55, 52) + plat([(-47, -76), (47, -76), (47, 27), (36, 31), (28, 40), (20, 44), (20, 59), (-41, 59), (-47, 51)], 51.6, 56) + plat([(-50, -122.4), (51, -122.4), (51, -77), (-50, -77)], -56, 57.5) + vert((-53, 54), (-59, 60), (-127, -122), g, 0)
    p = p + plaque([(-76, -55), (27, -55), (27, 51.5), (-76, 51.5)], 39, 48, [(coins([(-60, -30, 9), (20, -30, 9), (20, 34, 9), (-60, 34, 9)], 90), None)], fin=g, ch=.3).T(M @ np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]]))      # flanc gauche ajoure autour de la sortie
    for s in (1, -1):      # sorties : disque a deux cames, arbre cannele
        F = M @ FO.repere(((41 if s > 0 else -50) * K, 0, 0), (s, 0, 0), (0, 1, 0)); p = p + rev([(-1, 0), (-1, 21.5), (3, 21.5), (3, 0)], 10, CR).T(F) + rev([(2.6, 0), (2.6, 9), (6, 9), (6, 0)], 7, CR).T(F) + rev([(5.4, 0), (5.4, 7.0), (52 if s > 0 else 44, 7.0), (52 if s > 0 else 44, 0)], 7, CR).T(F)
        for a in (0, 180): p = p + blo([polaire(21, a + u) for u in (-32, -11, 11, 32)] + [polaire(10.5, a + u) for u in (32, -32)], 2.6, 13, .5, CR).T(F)
    p = p + vert((-40, 12), (-52, 4), (65, 122), g, 0) + vert((-42, 16), (-54, 12), (60.6, 65.4), g, 0) + rev([(-1, 0), (-1, 20), (6, 20), (6, 0)], 10, g).T(M @ FO.repere((-39.6 * K, -26 * K, 94 * K), (-1, 0, 0)))
    for x in (-33, 7): p = p + rev([(-.5, 0), (-.5, 4.2), (3.4, 4.2), (3.8, 3.6), (3.8, 0)], 8, "visserie").T(M @ FO.repere((x * K, 8 * K, 65.2 * K), (0, 0, 1)))
    p = p + plat([(38, 4), (62, 4), (66, 12), (66, 26), (60, 34), (38, 34)], -60, -53) + hexa(13, 7, 0, "visserie", 9.5).T(M @ FO.repere((55 * K, -53.2 * K, 19 * K), (0, 1, 0)))
    O = lambda r: [polaire(r / math.cos(math.pi / 8), 22.5 + 45 * i) for i in range(8)]; F = M @ FO.repere((-54 * K, 10 * K, -62 * K), (-1, 0, 0), (0, 1, 0)); p = p + vert((-54.4, -48.6), (-46, 62), (-118, -8), g, 0) + blo(O(53), -.4, 4.4, 0, g).T(F) + blo(O(50), 4.2, 9, 0, g).T(F)      # equerre et platines octogonales
    return p + rev([(8.6, 0), (8.6, 46), (13, 46), (14, 39), (66, 39), (68, 36.5), (74, 36.5), (75, 33), (82, 32), (82, 0)], 8, NOIR).T(F) + rev([(-1, 0), (-1, 5.5), (.6, 5.5), (.6, 0)], 8, "vis_noire").T(M @ FO.repere((-34 * K, 56 * K, 46 * K), (0, 1, 0)))


# ================================================================== attaches des rails et chape centrale
TROU_CABLE = (-236.9, 291.2, -101.5)                                                 # (s, h, t) du trou du longeron ou passe le cable du verin externe
S_LONG = dict(I=-333.1, C=-285.4, E=-232.8)                                          # face arriere du longeron dans le repere de chaque rail
def chapes():
    """ferrures en U boulonnees sur le longeron, axe, ecrou : deux par rail lateral"""
    # (rail, trou de l'oreille, contour des joues, decalage devant l'aile verticale de la semelle, bord de la platine cote fuselage) ; en haut du rail interne la paroi d'emplanture est a 16 mm du rail ; en bas du rail externe les joues contournent l'aile horizontale de la semelle
    p = Piece(); L = [("I", (-309, 552), FO.enveloppe([(-309, 552, 10.5), (-331, 557, 2), (-331, 541, 2)], 12), 2.7, -14.6), ("I", (-293.5, 401), FO.enveloppe([(-293.5, 401, 11.5), (-331, 414, 2), (-331, 384, 2)], 12), 0, -22),
                     ("E", (-209, 336), FO.enveloppe([(-209, 336, 10.5), (-231, 344.5, 2), (-231, 324, 2)], 12), 0, -22), ("E", (-208, 216), [(-232.8, 247.6), (-207.6, 243.4), (-207.6, 237.4), (-216.8, 227), (-218.2, 214.5), (-214, 207.6), (-206, 206.0), (-201.5, 211), (-202, 222), (-198, 238), (-201, 247), (-214, 252), (-232.8, 262)], 2.7, -22)]
    for k, (s, h), C, d, tb in L:
        x0 = S_LONG[k] + d; M = MR[k]
        for a in (-1, 1): p = p + blo([(max(q[0], x0 + .3), q[1]) for q in C], min(a * 7.8, a * 11.6), max(a * 7.8, a * 11.6), .5, "aile_int_blanc").T(M)
        y = [q[1] for q in C if q[0] < x0 + 6]; y0, y1 = min(y), max(y); p = p + blo(coins([(tb, y0, 4), (22, y0, 4), (22, y1, 4), (tb, y1, 4)], 46), x0 + .3, x0 + 4.6, .6, "aile_int_blanc").T(M @ FO.repere((0, 0, 0), (1, 0, 0), (0, 0, 1)) @ np.diag([1, -1, 1, 1.0]))
        for t, e in ((-17, 0), (17, 0)) if tb < -20 else ((17, 4.8), (17, -4.8)): p = p + hexa(8.0, 3.6, 0, "cadmium_jaune").T(M @ FO.repere(((x0 + 4.5) * K, ((y0 + y1) / 2 + e) * K, t * K), (1, 0, 0)))
        p = p + hexa(12.0, 5.0, 0, "cadmium_jaune").T(loc(k, s, h, 11.5)) + (hexa(11.0, 5.4, 2.4, "acier_usine", 7.0, 4.0) if tb < -20 else hexa(11.0, 2.8, 0, "acier_usine", 7.0)).T(loc(k, s, h, -11.5, (0, 0, -1)))
    return p


def chape_c():
    """chape du galet central : semelle boulonnee sous le volet, deux joues triangulaires dissymetriques, axe a ecrou crenele"""
    s0, s1 = G.RAIL_CENTRAL["chape"]["s"]; g = V.GAL["C"][0]; l = 44.0; h = h_peau("C", np.array([s0, s1, (s0 + s1) / 2, (s0 + s1) / 2]), np.array([0, 0, -l, l])); a, b = (h[1] - h[0]) / (s1 - s0), (h[3] - h[2]) / (2 * l); n = norme_((-a, 1, -b)); m = (s0 + s1) / 2; M = loc("C", m, h.mean() - .4, 0, n, (0, 0, 1))      # Z hors du volet vers le haut, X vers le bout d'aile, Y vers l'avant ou l'arriere
    if (np.linalg.inv(MR["C"]) @ M)[0, 1] < 0: M = M @ np.diag([-1, -1, 1, 1.0])
    w = (s1 - s0) / 2; o, l = 2.75, 40.2; C = coins([(o - l, -w, 11), (-15, -w + 6, 9), (18, -w + 6.1, 9), (o + l, -w, 11), (o + l, w, 11), (18, w - 6, 9), (-15, w - 6.1, 9), (o - l, w, 11)], 30); H4 = [(o + x, y) for x in (-28, 28) for y in (-w + 13, w - 13)]; p = plaque(C, -5.0, 0, [(rond(x, y, 3.2, 10, .1 if x > 0 else 0), "bronze") for x, y in H4], ch=.8).T(M)
    for x, y in H4: p = p + rev([(0, 7.4), (.9, 7.4), (.9, 3.1)], 12, "bronze").T(M @ FO.repere((x * K, y * K, -4.7 * K), (0, 0, -1))) + hexa(7.5, 3.4, 1.6, "cadmium_jaune").T(M @ FO.repere((x * K, y * K, -5.4 * K), (0, 0, -1)))
    hs = h_peau("C", np.array([-46.0, 30.0]), 0.0) - 4.2; J = FO.enveloppe([(-44, hs[0] - 1.2, 1.2), (30, hs[1] - 1.2, 1.2), (g[0], g[1], 12.0)], 30)
    for a in (-1, 1): p = p + blo(J, min(a * 10.5, a * 15.5), max(a * 10.5, a * 15.5), .8, bas=.8).T(MR["C"]) + ext([(-40, hs[0] + .5), (-40, hs[0] - 7), (26, hs[1] - 7), (26, hs[1] + .5)], min(a * 15.3, a * 16.4), max(a * 15.3, a * 16.4)).T(MR["C"])
    return p + rev([(-19, 0), (-19, 5.6), (-18.4, 6.2), (-15.6, 6.2), (-15.6, 5.0), (15.6, 5.0), (15.6, 0)], 16, "acier_usine").T(loc("C", *g)) + crenele(13.0, 6.0, 4.2, "acier_usine").T(loc("C", *g, 15.4, (0, 0, 1), (.6, .8, 0)))


def norme_(v): v = np.array(v, float); return tuple(v / np.linalg.norm(v))


def attaches_c():
    """boulon du bossage, pied avant, pastille de levage octogonale, cornieres du carenage, lanieres de masse"""
    p = Piece(); s, h = -118, 279
    for z in (1, -1): p = p + rev([(-.5, 0), (-.5, 12), (1.6, 12), (1.6, 0)], 18, "acier_nu").T(loc("C", s, h, z * 5.9, (0, 0, z))) + hexa(13.0, 5.4 if z > 0 else 6.5, 0 if z > 0 else 2.5, "cadmium_jaune").T(loc("C", s, h, z * 7.4, (0, 0, z)))
    for s0, s1 in ((-137, -106), (-247, -205)):
        hh = h_peau("C", np.array([s0, s1]), 0.0); p = p + blo(coins([(s0, -19, 5), (s1, -19, 5), (s1, 19, 5), (s0, 19, 5)], 46), 0, max(1.5, float(hh.min()) - 294.2 - .5), .4, "train_blanc").T(MR["C"] @ FO.repere((0, 294.0 * K, 0), (0, 1, 0), (1, 0, 0)))
        for t in (-13, 13): p = p + hexa(8.0, 3.8, 1.6, "cadmium_jaune").T(loc("C", (s0 + s1) / 2, 294.2, t, (0, -1, 0)))
    P = G.RAIL_CENTRAL["pastille"]; hp = lambda s: float(h_peau("C", s, 0.0)); sp = -300.0
    for _ in range(6): sp += (float(G.RAIL_C.pt(sp, hp(sp), 0)[2]) - P["a"]) * 25.4
    sp += 10      # dans la tolerance de la cote : elle doit tenir sous le nez du carenage releve sur F-HAHF
    a = (hp(sp + 20) - hp(sp - 20)) / 40; bt = float(h_peau("C", sp, 20.0) - h_peau("C", sp, -20.0)) / 40; M = loc("C", sp, hp(sp) - .4, 3.0, norme_((a, -1, bt)), (1, a, 0)); R = 20.8      # axe du carenage : t = 3 ; la pastille reste cachee par son nez
    p = p + blo([polaire(R / math.cos(math.pi / 8), 22.5 + 45 * i) for i in range(8)], 0, 3.6, .8, "primaire_jaune").T(M) + rev([(3.2, 0), (3.2, 9.0), (5.0, 8.5), (7.6, 7.0), (7.6, 0)], 16, "primaire_jaune").T(M)
    for i in range(6): p = p + rev([(-.4, 0), (-.4, 3.2), (.6, 3.2), (.6, 0)], 5, "cadmium_jaune").T(M @ FO.repere((15.2 * math.cos((60 * i + 30) * RAD) * K, 15.2 * math.sin((60 * i + 30) * RAD) * K, 3.6 * K), (0, 0, 1)))
    for t in (-24.6, 30.6):      # cornieres
        hh = h_peau("C", np.array([-238.0, -108.0]), t) - .5; C = [(-234, hh[0]), (-234, hh[0] - 8), (-222, hh[0] - 12.5), (-196, hh[0] - 20), (-120, hh[1] - 30), (-108, hh[1] - 22), (-108, hh[1])]; p = p + plaque(coins([(*q, 4) for q in C], 46), t - .8, t + .8, [(rond(q, float(h_peau("C", q, t)) - y, r, 12), None) for q, y, r in ((-226, 6.6, 3.0), (-121, 12, 4.6))], fin="composite_blanc", ch=.3).T(MR["C"])
    return p


def lanieres():
    """petite laniere metallique a vis cruciforme et rondelle de caoutchouc, sur une bande de primaire, sous la peau fixe pres des rails I et C"""
    p = Piece()
    for k, t, s0, s1 in (("I", -48.0, -214.0, -150.0), ("C", -64.0, -190.0, -128.0)):
        h = h_peau(k, np.array([s0, s1]), t); a = (h[1] - h[0]) / (s1 - s0); M = loc(k, (s0 + s1) / 2, h.mean() - .3, t, norme_((a, -1, 0)), (1, a, 0)); l = (s1 - s0) / 2
        p = p + blo(coins([(-l, -7.5, 2), (l, -7.5, 2), (l, 7.5, 2), (-l, 7.5, 2)], 46), 0, .7, .2, "primaire_jaune").T(M) + blo(coins([(-l + 14, -5.6, 1), (l - 2, -6.6, 6), (l - 2, 6.6, 6), (-l + 14, 5.6, 1)], 46), .9, 2.1, .3, "train_blanc").T(M) + rev([(1.8, 0), (1.8, 7.0), (2.6, 7.4), (4.0, 6.6), (4.0, 0)], 12, "caoutchouc_noir").T(M @ tra((l - 10) * K, 0, 0)) + croix(4.0, 5.0, 2.0, "visserie", 25, 10, 1.1).T(M @ tra((l - 10) * K, 0, 0)) + fente(3.6, 1.8, "visserie", 60).T(M @ tra((-l + 6) * K, 0, .7 * K))
    return p


def palier_e():
    """bague du roulement interieur de l'aileron dans le rail externe, et sa plaquette a trois vis six pans, face vers l'aileron"""
    s, h = G.RAIL_EXTERNE["palier_aileron"]; m = lambda t, z=1: loc("E", s, h, t, (0, 0, z))
    p = rev([(-7.4, 5.6), (-7.4, 7.2), (-6.4, 9.0), (-6.6, 11.8), (-7.2, 12.2), (-7.2, 14.1), (7.6, 14.1), (7.6, 5.6)], 16, "acier_usine", ferme=True).T(m(0)); C = FO.enveloppe([(15.5 * math.cos(q * RAD), 15.5 * math.sin(q * RAD), 7.0) for q in (90, 210, 330)], 15); p = p + plaque(C, 7.1, 9.6, [(rond(0, 0, 9.6, 14), None)], fin="acier_nu", ch=.5).T(m(0))
    for q in (90, 210, 330): p = p + hexa(7.0, 3.0, 0, "primaire_jaune", 4.6).T(loc("E", s + 15.5 * math.cos(q * RAD), h + 15.5 * math.sin(q * RAD), 9.5))
    return p


# ================================================================== carenages : coques de 2,4 mm a bout plein ; leur face exterieure est decrite dans mouv_aile_mecavolet.py (coque)
CUVETTE = ((.08, 8.5), (1.15, 7.0), (.95, 4.9))                                      # (z, r) mm : rondelle cuvette des vis de carenage, un peu bombee ; tete en retrait de .15 mm
def vis_carenage(ang): return croix(4.9, .8, 1.5, "acier_chaud", ang, 10, 1.1) + rev(CUVETTE, 14, "anodise_brun")      # [M] N101NX (vraie piece), N2PD, F-HAHF : cuvette de 17 mm gris-brun sombre, tete de 9 a 10 mm bronze fonce, a peine en retrait


def _repartie(P):
    """memes sections, colonnes reparties selon la courbure : la quille en V des moities mobiles tournait de 44 degres sur une seule arete, et les flancs plats portaient la moitie des colonnes. Bords hauts et ligne de quille gardes ; entre eux, spline sur la longueur de la section."""
    n, m = P.shape[:2]; jq = m // 2; d = np.diff(P, axis=1); l = np.linalg.norm(d, axis=2); w = l.sum(1); g = w > .45 * w.max(); a = np.unwrap(np.arctan2(d[..., 1], d[..., 2]), axis=1); c = np.abs(np.diff(a, axis=1))[g].mean(0); c = np.r_[0, c, 0]; x = np.r_[0, np.cumsum(l[g].mean(0))]; Q = np.empty_like(P); xn = []
    for i0, i1 in ((0, jq), (jq, m - 1)): e = (c[i0:i1] + c[i0 + 1:i1 + 1]) / 2 + .45 * np.diff(x[i0:i1 + 1]) / (x[i1] - x[i0]); f = np.r_[0, np.cumsum(e)]; z = np.interp(np.linspace(0, f[-1], i1 - i0 + 1), f, x[i0:i1 + 1]); xn += list(z if not xn else z[1:])
    for i in range(n):      # chaque section garde sa propre longueur : meme fraction de la course, spline de l'index
        s = np.r_[0, np.cumsum(l[i])]
        if s[-1] < 1e-6 or l[i].min() < 1e-6: Q[i] = np.stack([np.interp(xn, x, P[i, :, k]) for k in range(3)], 1); continue
        z = np.interp(xn, x, s); z[jq] = s[jq]; Q[i] = G.spline(s, P[i])(z)
    Q[:, [0, jq, -1]] = P[:, [0, jq, -1]]; return Q


def _evase(P, k, mobile):
    """petite levre evasee a la base : 3 mm de plus sur les 12 derniers mm du flanc, effacee vers le bout ferme ; ni du cote de l'aileron (E), ni du cote du fuselage (I)"""
    P = P.copy(); jq = P.shape[1] // 2; g = np.clip((np.abs(P[:, 0, 0] - P[-1 if mobile else 0, 0, 0]) - 20) / 70, 0, 1)[:, None]
    for cote, J, sgn in ((0, slice(0, jq), -1), (1, slice(jq + 1, None), 1)):
        if k == "E" and cote or k == "I" and not cote: continue
        P[:, J, 2] += sgn * 3.0 * g * np.clip(1 - (P[:, 0 if cote == 0 else -1, 1][:, None] - P[:, J, 1]) / 12.0, 0, 1) ** 2
    return P
def _etages(P, ii, seuil=8.0):
    """rangs comptes depuis la bouche : en ajoute un au milieu des intervalles dont un bout tourne de plus de `seuil` degres le long de la coque ; courbe de Hermite par les rangs releves, qui restent en place. Rend aussi les numeros ii mis a jour. Le dernier intervalle, ferme sur une arete ou sur un point, ne change pas"""
    ii = list(ii)
    for _ in range(2):
        n, m = P.shape[:2]; d = np.diff(P, axis=0); h = np.maximum(np.linalg.norm(d[:, m // 2], axis=1), 1e-6); t = d / np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9); v = np.zeros(n); v[1:-1] = np.degrees(np.arccos(np.clip((t[1:] * t[:-1]).sum(2), -1, 1)))[:, 1:-1].max(1); v[-2] = min(v[-2], seuil)
        T = np.empty_like(P); T[0], T[-1] = d[0] / h[0], d[-1] / h[-1]; T[1:-1] = (d[:-1] * (h[1:] / h[:-1])[:, None, None] + d[1:] * (h[:-1] / h[1:])[:, None, None]) / (h[:-1] + h[1:])[:, None, None]; L, pos = [], []
        for i in range(n):
            pos.append(len(L)); L.append(P[i])
            if i < n - 2 and max(v[i], v[i + 1]) > seuil and h[i] > 14: L.append((P[i] + P[i + 1]) / 2 + (T[i] - T[i + 1]) * h[i] / 8)
        P = np.array(L); ii = [pos[i] for i in ii]
        if len(P) == n: break
    return P, ii


RANGS = dict(fixe=(0, 2, 4, 6, 8), I=(0, 2, 4, 6, 8, 9), C=(0, 2, 4, 6, 7), E=(0, 2, 4, 6, 7))      # stations gardees pour la face interieure, comptees depuis la bouche ; derriere la derniere, le bout est plein
def carenage(k, moitie, ep=2.4):
    """coque fermee : face exterieure peinte, face interieure stratifiee claire a bord blanc, tranche de 2,4 mm partout. La bouche (cote du joint) est ouverte ; le bout ferme, nez de la moitie fixe ou poupe de la moitie mobile, est plein, et son dessus est ferme derriere le bord de fuite du volet"""
    mob = moitie == "mobile"; base = _repartie(coque(k, moitie)); P, ii = _etages(_evase(base, k, mob)[::1 if mob else -1], RANGS[k if mob else "fixe"]); P = P if mob else P[::-1]; n, m = P.shape[:2]; jq = m // 2; N = _normales(P); N[0 if not mob else -1] = N[1 if not mob else -2]; E, NE = (P, N) if mob else (P[::-1], N[::-1]); EXT, INT = "fuselage_ext", "stratifie_vert"
    iw = ii[-1]; jc = list(range(0, m, 2)); J = E - NE * ep; J[:, 0, 1], J[:, -1, 1] = E[:, 0, 1], E[:, -1, 1]; J[..., 1] = np.minimum(J[..., 1], np.maximum(E[:, :1, 1], E[:, -1:, 1]) - .02); J[0, :, 0] = E[0, :, 0]
    V_ = [tuple(q * K) for q in E.reshape(-1, 3)]; e = lambda i, j: i * m + (j if i < n - 1 else (min(j, m - 1 - j) if mob else 0)); rang = []      # la poupe se soude sur son arete, le nez sur un point
    for r, i in enumerate(ii): c = range(m) if r == 0 else jc; rang.append({j: len(V_) + q for q, j in enumerate(c)}); V_ += [tuple(J[i, j] * K) for j in c]
    lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E[0], axis=0), axis=1))] * K; F, U, X = [], [], []; s_ = lambda i, j: E[i, j, 0] * K
    def face(f, u, fin, dedans=False):
        if dedans != (not mob): f, u = f[::-1], u[::-1]
        g = [q for q in range(len(f)) if f[q] != f[q - 1]]
        if len(g) > 2: F.append([f[q] for q in g]); U.append([u[q] for q in g]); X.append(fin)
    for i in range(n - 1):
        for j in range(m - 1): face([e(i, j), e(i, j + 1), e(i + 1, j + 1), e(i + 1, j)], [(s_(a, b), lv[b]) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))], EXT)
    for r, (a, b) in enumerate(zip(ii[:-1], ii[1:])):      # face interieure : fine au bord de la bouche, puis une maille sur deux
        A, B = rang[r], rang[r + 1]
        for j0, j2 in zip(jc[:-1], jc[1:]):
            fin = EXT if j0 == 0 or j2 == m - 1 or r == 0 and mob else INT; w = lambda i, j: (s_(i, j) + 60, lv[j])
            if r: face([A[j0], A[j2], B[j2], B[j0]], [w(a, j0), w(a, j2), w(b, j2), w(b, j0)], fin, True)
            else:
                j1 = j0 + 1
                for t, u in (((A[j0], A[j1], B[j0]), (w(a, j0), w(a, j1), w(b, j0))), ((A[j1], B[j2], B[j0]), (w(a, j1), w(b, j2), w(b, j0))), ((A[j1], A[j2], B[j2]), (w(a, j1), w(a, j2), w(b, j2)))): face(list(t), list(u), fin, True)
    W = rang[-1]; pl = lambda v, o: (o + V_[v][2], V_[v][1])
    for j0, j2 in zip(jc[:len(jc) // 2], jc[1:]): f = [W[j0], W[j2], W[m - 1 - j2], W[m - 1 - j0]]; face(f, [pl(v, 120) for v in f], INT, True)      # fond du creux
    L = 0.0
    for j in range(m - 1): l = lv[j + 1] - lv[j]; face([e(0, j), rang[0][j], rang[0][j + 1], e(0, j + 1)], [(290 + L, 0), (290 + L, ep * K), (290 + L + l, ep * K), (290 + L + l, 0)], EXT); L += l      # tranche de la bouche
    for j, o in ((0, 200), (m - 1, 230)):      # tranches de la base
        for r, (a, b) in enumerate(zip(ii[:-1], ii[1:])):
            f = [e(i, j) for i in range(a, b + 1)] + [rang[r + 1][j], rang[r][j]]; u = [(o + s_(i, j), 0) for i in range(a, b + 1)] + [(o + s_(b, j), ep * K), (o + s_(a, j), ep * K)]
            for q in range(1, len(f) - 1): z = [len(f) - 1, q - 1, q]; face([f[v] for v in z], [u[v] for v in z], EXT, j != 0)
    te = s_bf(k) if mob else 1e9; bas = [e(iw, 0), W[0], W[m - 1], e(iw, m - 1)]      # dessus du bout plein : sous la peau, puis a l'air libre derriere le bord de fuite, a bords adoucis
    for i in range(iw + 1, n):
        if i == n - 1: haut = [e(i, 0)] * 4
        else:
            l, d = E[i, 0], E[i, m - 1]; q = (d - l) * min(1.6 / max(np.linalg.norm(d - l), 1e-6), .3); z = min(1.1, .35 * max(0.0, min(l[0], d[0]) - te + 4)); haut = [e(i, 0), len(V_), len(V_) + 1, e(i, m - 1)]; V_ += [tuple((l + q + [0, z, 0]) * K), tuple((d - q + [0, z, 0]) * K)]
        for a in range(3): f = [bas[a], haut[a], haut[a + 1], bas[a + 1]]; face(f, [(V_[v][0], 330 + V_[v][2]) for v in f], EXT)
        bas = haut
    q = Piece(); T3 = []      # carres gauches coupes ici par leur petite diagonale : la pose des vis se fait sur la surface qui sera vraiment dessinee
    for f, u, x in zip(F, U, X):
        if len(f) == 3: T3.append((tuple(f), u, x)); continue
        a, b, c, d = (np.array(V_[i]) for i in f); T3 += [(tuple(f[i] for i in t), [u[i] for i in t], x) for t in (((0, 1, 2), (0, 2, 3)) if np.linalg.norm(a - c) <= np.linalg.norm(b - d) else ((0, 1, 3), (1, 2, 3)))]
    F, U, X = (list(z) for z in zip(*T3))
    for fin in (EXT, INT):
        z = [i for i, x in enumerate(X) if x == fin]; q = q + Piece().ajoute(V_, [F[i] for i in z], [U[i] for i in z], fin)
    p = q.T(MR[k])
    if not mob:      # [M] F-HAHF : trait noir plein de 8,3 a 9,4 mm entre les deux moities : levre de caoutchouc plate, a fleur (.35 mm en retrait), qui s'arrete a 1,3 mm de la moitie mobile
        p = p + _levre_joint(P[-1], N[-1], JOINT["mobile"] - 1.3).T(MR[k])
        if k == "E":      # fente sombre en haut du flanc cote aileron : renfoncement rectangulaire devant le roulement (piece 2148637), vu comme un trait noir sur F-HAHF et N883CA
            y = lambda s: float(np.interp(s, base[:, -1, 0], base[:, -1, 1])); p = p + semelle_e(base) + plaque([(-114, y(-114) - 4.8), (-56, y(-56) - 4.8), (-56, y(-56) - .5), (-114, y(-114) - .5)], 21.9, 22.3, fin="fond_vis", ch=0).T(MR["E"])
    if k == "C" or k == "I" and not mob: p = p + somme([_cordon(P[:list(stations(k)[0][::-1]).index(stations(k)[1]) + 2] if mob else P[1:], j, sgn) for j, sgn in ((0, -1), (m - 1, 1))]).T(MR[k])      # [M] F-HAHF : trait noir de 4 mm au pied des carenages central (les deux moities) et interieur (moitie fixe) ; moitie mobile : jusqu'au bord de fuite
    VIS = dict(fixe=dict(I=(-171.1, -174.55), C=(-167.1, -171.2), E=()), mobile=dict(I=(-183.0, -189.2), C=(-176.8, -180.4, -186.9), E=(-174.9, -177.6)))[moitie][k]
    for a in VIS:
        for cote in (0, 1) if k != "E" else (0,):      # flanc exterieur du carenage E : aucune vis, la plaque de bout du volet le recouvre
            sv = 0.0
            for _ in range(8): sv += (float(G.RAILS[k].pt(sv, 300 if k != "E" else 230, 0)[2]) - a) * 25.4
            X_, Y_ = _pose_vis(V_, F, *_surface(P, N, sv, 11.5, cote)); p = p + vis_carenage(30 * a % 90).T(MR[k] @ FO.repere(tuple(X_ * K), tuple(Y_)))
    if not mob: X_, Y_ = _surface(P, N, -51.0, None, 0); p = p + rev([(-.6, 0), (-.6, 2.5), (.06, 2.5), (.06, 0)], 10, "fond_vis").T(MR[k] @ FO.repere(tuple(X_ * K), tuple(Y_)))      # drain
    p.sens = True; return p      # cuvettes et cordons sont des nappes ouvertes : elles gardent leur sens (celles du flanc cote fuselage etaient retournees, donc retirees comme cachees)


def _levre_joint(C, N, fin):
    """bande de caoutchouc dans le prolongement de la tranche C (points de la section, mm) jusqu'a l'abscisse fin : solide ferme, bord arriere abattu ; les deux bouts s'arretent .3 mm sous le bord haut"""
    C = C.copy(); C[[0, -1], 1] -= .3; m = len(C); s1 = float(C[0, 0]); V_, F, U = [], [], []; a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))] * K; R = ((s1 - .02, .35), (fin - .9, .35), (fin, 1.1), (fin, 2.6), (s1 - .02, 2.6)); w = [0, .30, .35, .41, .72, 1.02]
    for c, n in zip(C, N):
        n = np.array([0, n[1], n[2]]); n /= max(np.linalg.norm(n), 1e-9); V_ += [tuple((np.array([s, c[1], c[2]]) - n * r) * K) for s, r in R]
    for i in range(m - 1):
        for j in range(5): k = (j + 1) % 5; F.append((i * 5 + j, i * 5 + k, i * 5 + 5 + k, i * 5 + 5 + j)); U.append([(400 + a[i], w[j]), (400 + a[i], w[j + 1]), (400 + a[i + 1], w[j + 1]), (400 + a[i + 1], w[j])])
    for i in (0, m - 1):
        for j in (1, 2, 3): F.append((i * 5, i * 5 + j, i * 5 + j + 1)); U.append([(396 - 2 * (i > 0) + V_[q][0], V_[q][2]) for q in F[-1]])
    return Piece().ajoute(V_, F, U, "joint_noir")


def _cordon(P, j, sgn, larg=1.5, haut=3.4):
    """mastic noir entre le bord haut d'un flanc et la peau : la bande part de la peau (a larg mm du bord), puis epouse le flanc a .3 mm sur haut mm, quel que soit le nombre de facettes ; bouts fermes"""
    n = len(P); o = list(range(P.shape[1])) if j == 0 else list(range(P.shape[1] - 1, -1, -1)); a = P[:, j]; R = [a + [0, .2, sgn * larg], [], [], [], a + [0, .24, -sgn * .4]]
    for i in range(n):
        q = P[i, o]; d = np.diff(q, axis=0); l = np.hypot(d[:, 1], d[:, 2]); z = l > 1e-3; q = np.concatenate([q[:1], q[1:][z]]); d, l = d[z], l[z]; c = np.r_[0, np.cumsum(l)]; v = sgn * np.stack([0 * l, d[:, 2], -d[:, 1]], 1) / l[:, None]
        for r, w in ((1, 0.0), (2, .5), (3, 1.0)): x = w * min(haut, .45 * c[-1]); f = min(int(np.searchsorted(c, x, side="right")) - 1, len(l) - 1); R[r].append(q[f] + (q[f + 1] - q[f]) * (x - c[f]) / l[f] + .3 * v[f])
    R = [np.array(r) for r in R]; x = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))] * K; F, U = [], []
    for r, r1 in ((0, 1), (1, 2), (2, 3), (4, 0)):
        for i in range(n - 1): F.append((r * n + i, r * n + i + 1, r1 * n + i + 1, r1 * n + i)[::-sgn]); U.append([(320 + 20 * sgn + x[q % n], .05 * (q // n)) for q in F[-1]])
    W = np.concatenate(R + [a[:1], a[-1:]])
    for e, i, g in ((0, 5 * n, -1), (n - 1, 5 * n + 1, 1)): f = (e, n + e, i); s = float(np.cross(W[f[1]] - W[f[0]], W[f[2]] - W[f[0]])[0]); F.append(f if s * g > 0 else f[::-1]); U.append([(360 + 20 * sgn + g + W[q][2] * K, W[q][1] * K) for q in F[-1]])
    return Piece().ajoute([tuple(v * K) for v in W], F, U, "joint_noir")


def _pose_vis(V_, F, X, Y, r=8.0):
    """plan moyen de la coque sous une coupelle de rayon r (mm) : la coque est a facettes, une coupelle posee sur la normale calculee s'enfoncait d'un cote"""
    T_ = BVHTree.FromPolygons(V_, F); X, Y = np.array(X, float), np.array(Y, float)
    for _ in range(3):
        a = np.cross(Y, (0.0, 1.0, 0.0) if abs(Y[1]) < .8 else (1.0, 0, 0)); a /= np.linalg.norm(a); b = np.cross(Y, a); L = []
        for i in range(16):
            u, v = r * math.cos(i * math.pi / 8), r * math.sin(i * math.pi / 8); h = T_.ray_cast(Vector((X + a * u + b * v + 8 * Y) * K), Vector(-Y), 16 * K)
            if h[0] is not None: L.append((u, v, 1.0, 8 - h[3] / K))
        if len(L) < 8: return X, Y
        L = np.array(L); c = np.linalg.lstsq(L[:, :3], L[:, 3], rcond=None)[0]; X = X + Y * c[2]; Y = Y - a * c[0] - b * c[1]; Y /= np.linalg.norm(Y)
    a = np.cross(Y, (0.0, 1.0, 0.0) if abs(Y[1]) < .8 else (1.0, 0, 0)); a /= np.linalg.norm(a); b = np.cross(Y, a); lev = 0.0      # la coque est bombee : la cuvette monte juste assez pour ne pas y rentrer
    for q in (5.0, 6.1, 7.2, 8.4):
        for i in range(16):
            u, v = q * math.cos(i * math.pi / 8), q * math.sin(i * math.pi / 8); h = T_.ray_cast(Vector((X + a * u + b * v + 8 * Y) * K), Vector(-Y), 16 * K)
            if h[0] is not None: lev = max(lev, 8 - h[3] / K - float(np.interp(-q, [-r for _, r in CUVETTE], [z for z, _ in CUVETTE])) + .06)
    return X + Y * min(lev, 1.2), Y


def _surface(P, N, s, prof, cote):
    """point et normale de la coque a l'abscisse s, a la profondeur prof (mm) sous la base du cote donne (None : quille)"""
    def pt(L, M):      # point d'une station ; le bout biseaute des carenages mobiles recule du bas vers le haut : l'abscisse se cherche a la profondeur voulue, pas a la quille
        if prof is None: j = int(np.argmin(L[:, 1])); return np.r_[L[j], M[j], L[j] * 0]
        o = list(range(len(L)) if cote == 0 else range(len(L) - 1, -1, -1)); h0 = L[o[0], 1]
        for a, b in zip(o[:-1], o[1:]):
            if h0 - L[b, 1] >= prof: w = (prof - (h0 - L[a, 1])) / (L[a, 1] - L[b, 1]); return np.r_[L[a] * (1 - w) + L[b] * w, M[a] * (1 - w) + M[b] * w, L[b] - L[a]]
        return np.r_[L[o[2]], M[o[2]], L[o[2]] - L[o[1]]]
    Q = np.array([pt(L, M) for L, M in zip(P, N)]); i = int(np.clip(np.searchsorted(Q[:, 0], s) - 1, 0, len(Q) - 2)); u = float(np.clip((s - Q[i, 0]) / (Q[i + 1, 0] - Q[i, 0]), 0, 1)); q = Q[i] * (1 - u) + Q[i + 1] * u
    g = np.cross(Q[i + 1, :3] - Q[i, :3], q[6:9]); g = q[3:6] if prof is None or np.linalg.norm(g) < 1e-6 else g * np.sign(g @ q[3:6]); return q[:3], g / np.linalg.norm(g)      # normale de la facette (celle des sommets est penchee de quelques degres)


def _normales(P):
    """normales de la coque, vers l'exterieur (vers le bas a la quille)"""
    n, m = P.shape[:2]; N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); return N * (1 if N[n // 2, m // 2, 1] < 0 else -1)


def _decors():
    """JACKING POINT sur la face vers le bout d'aile du carenage central fixe ; plaquettes des paliers, des verins, references des bielles"""
    L = []; w = lambda M, *p: tuple(float(v) for v in (M @ np.array([*(np.array(p) * K), 1.0]))[:3]); d = lambda M, *v: np.array(norme_(M[:3, :3] @ np.array(v, float)))

    def pose(nom, sur, M, o, n, u, l, h, libelle, ref, **k):
        """o, n, u : point (mm), normale et haut du texte dans le repere M"""
        nn, uu = d(M, *n), d(M, *u); uu = uu - (uu @ nn) * nn; L.append(dict(nom=nom, sur="MVOLET_" + sur, o=w(M, *o), n=tuple(map(float, nn)), x=tuple(map(float, norme_(np.cross(uu, nn)))), l=l * K, h=h * K, libelle=libelle, ref=ref, **k))
    P = coque("C", "fixe"); X_, Y_ = _surface(P, _normales(P), -172.0, 40.0, 1); pose("mv_jacking_point", "CARENAGE_FIXE_C", MR["C"], X_, Y_, (0, 1, 0), 63, 66, "Autocollant JACKING POINT sur le carénage central, film transparent", "[C] N101NX, redessiné ; place [M] F-HAHF", rug=.35, pas=(.13, .13), leve=.016)
    q = -38 * RAD; e = np.array([math.cos(q), math.sin(q), 0])
    for j in range(3): pose("mv_palier_%d" % (j + 1), "PALIER_%d" % (j + 1), _axe(j), 20 * e + [0, 0, -3.2], e, (0, 0, 1), 32, 19, "Plaquette PALIER AVIAC, cases vides", "[C] pièce Z00.N7680235591, redessinée", image="mv_palier_aviac", rug=.34, met=.4, pas=(.10, .4))
    for k, nom, l, x in (("E", "externe", 52.0, 90.5), ("I", "interne", 37.0, 83.0)): r = V.VERIN[k]["r_tube"]; a = math.sqrt(.5); pose("mv_verin_" + nom, "VERIN_" + k, MV[k], (x, -a * r, ZV + a * r), (0, -a, a), (0, a, a), l, 7.5, "Réglette Date / Amendt / Cle du vérin, cases vides", "[C] pièce 2-5297, redessinée", rug=.4, pas=(.9, .05))
    for i in range(1, 5):
        a, b = map(np.array, G.BIELLES[i]); M = FO.repere(tuple(a), tuple(b - a), (0, 1, 0)); n = np.array([-.62, -.785, 0]); pose("mv_bielle_%d" % i, "BIELLE_%d" % i, M, G.R_BIELLE * 25.4 * n + [0, 0, B_DEB[i] + 130.0], n, (1, 0, 0), 44, 9, "Référence de la bielle " + ("5687-969", "5687-958", "5687-857", "5687-1209")[i - 1], "[O] références officielles", rug=.4, pas=(.9, .06))
    return L


# ================================================================== liste
def pieces():
    L = []; add = lambda p, nom, os_, libelle, ref, ecl=(0, 0, 0), **o: L.append(dict(p=p, nom="MVOLET_" + nom, **({"ouvert": 1} if "ouvert" in p else {}), os_=os_, libelle=libelle, ref=ref, eclate=ecl, atlas=o.pop("atlas", "X"), **o))
    add(pond(rail_i(), "MVOLET_RAIL_I"), "RAIL_I", "AILE", "Rail intérieur du volet, plaque usinée à glissière en arc de cercle", "[D] fig. 7.2.5 C, [C] N101NX", (0, -10, 0))
    add(pond(rail_e(), "MVOLET_RAIL_E"), "RAIL_E", "AILE", "Rail extérieur du volet, plaque usinée à glissière en arc de cercle", "[C] pièce T700A5755054001", (0, -10, 0))
    add(pond(rail_c(), "MVOLET_RAIL_C"), "RAIL_C", "AILE", "Rail central du volet, pendu sous l'aile", "[C] N101NX, [E] rayon 272", (0, -10, 0))
    add(chariot("I", 1750), "CHARIOT_I", "VOLET", "Chariot intérieur du volet, plaque à nervures", "[C] pièce T700A5755097001", (0, -10, -8)); add(leger(_axes("I"), "MVOLET_AXES_I"), "AXES_I", "VOLET", "Axes de galets, bloc d'écrou et boulons du chariot intérieur", "[C]", (0, -10, -8))
    add(chariot("E", 1500), "CHARIOT_E", "VOLET", "Chariot extérieur du volet, plaque à nervures", "[C] pièce T700A5755098001", (0, -10, -8)); add(leger(_axes("E"), "MVOLET_AXES_E"), "AXES_E", "VOLET", "Axes de galets, bloc d'écrou et boulons du chariot extérieur", "[C]", (0, -10, -8))
    for k in ("I1", "I2", "E1", "E2", "C"): add(pond(galet(k), "MVOLET_GALET_" + k), "GALET_" + k, "GALET_" + k, "Galet du chariot, roule dans la glissière du rail", "[C] Ø 25, [E] joues de 42", (0, -10, -4))
    add(leger(palier_e(), "MVOLET_PALIER_AILERON"), "PALIER_AILERON", "AILE", "Roulement intérieur de l'aileron dans le rail extérieur, plaquette à trois vis", "[M] bague 30/19/9,5 mm, vis sur un rayon de 31 mm [E]", (6, -10, 0))
    add(leger(cachee(chapes), "MVOLET_CHAPES"), "CHAPES", "AILE", "Ferrures en U des rails sur le longeron arrière", "[O] fig. 7.2.5, [E] formes", (0, -4, 4)); add(leger(chape_c(), "MVOLET_CHAPE_C"), "CHAPE_C", "VOLET", "Chape centrale du volet et axe de son galet", "[C] pièce 2148592 : semelle 95 x 88, joues de 5 mm", (0, -6, -4))
    add(leger(cachee(attaches_c), "MVOLET_ATTACHES_C"), "ATTACHES_C", "AILE", "Attaches du rail central, pastille de levage et cornières du carénage", "[C] photos 2066681 et 2066684, [E] pied", (0, -5, 2)); add(leger(lanieres(), "MVOLET_LANIERES"), "LANIERES", "AILE", "Lanières métalliques et rondelles de caoutchouc sous la peau fixe", "[C] photo 2066684", (0, -3, 0), niv=1)
    # ---- verins et transmission
    for k, n in (("I", "intérieur"), ("E", "extérieur")):
        e = (0, -14, 6) if k == "I" else (0, -14, 6); g = "VERIN_VOLET_" + k; add(_corps(k, 700), "CORPS_" + k, g, "Vérin %s du volet : réducteur à vis" % n, "[C] pièce 2-5297, [O] fig. 7.2.5", e); add(leger(cachee(_habille, k), "MVOLET_VERIN_" + k, 46), "VERIN_" + k, g, "Vérin %s du volet : tube, brides, boîte du capteur, connecteur" % n, "[C] pièce 2-5297", e)
        add(leger(cachee(support, k), "MVOLET_SUPPORT_" + k), "SUPPORT_" + k, "AILE", "Attache du vérin %s sur le rail" % n, "[C] pièce 2148617" if k == "I" else "[E] étrier, quatre trous [C]", (0, -10, 4)); add(pond(vis(k), "MVOLET_VIS_" + k, 35, False, (_axe_vis(k), V.VERIN[k]["r_vis"])), "VIS_" + k, "VIS_" + k, "Vis du vérin %s, filet réel" % n, "[M] diamètre et longueur, [E] pas", (0, -14, 2), densite=.6)
        add(leger(ecrou(k), "MVOLET_ECROU_" + k), "ECROU_" + k, "ECROU_" + k, "Écrou à tourillons du vérin %s" % n, "[C] pièce 2-5297", (0, -14, -2)); add(leger(cachee(arbre, k), "MVOLET_ARBRE_" + k), "ARBRE_" + k, "ARBRE_" + k, "Arbre d'entrée cannelé du vérin %s" % n, "[C]", (0, -14, 6))
    for i in range(1, 5): add(leger(bielle(i), "MVOLET_BIELLE_%d" % i), "BIELLE_%d" % i, "BIELLE_%d" % i, "Tube de transmission tournant, avec ses joints à soufflet", "[D] fig. 7.2.4, longueurs officielles", (0, -6, 2), densite=.35)
    for j in range(3): add(leger(palier(j), "MVOLET_PALIER_%d" % (j + 1)), "PALIER_%d" % (j + 1), "AILE", "Palier AVIAC de la transmission des volets", "[C] pièce Z00.N7680235591", (0, -8, 2))
    add(leger(somme([ferrure(j) for j in range(4)]), "MVOLET_FERRURES"), "FERRURES", "AILE", "Nervures blanches des paliers, dans les encoches du logement", "[D] fig. 7.2.5 D, [C] N101NX, [E] ame", (0, -4, 2))
    add(leger(cachee(sortie), "MVOLET_SORTIE"), "SORTIE", "AILE", "Sortie de la commande des volets sur la paroi du fuselage", "[O] fig. 7.2.5 C", (0, -8, 2)); add(leger(cachee(accouplement), "MVOLET_ACCOUPLEMENT"), "ACCOUPLEMENT", "BIELLE_0", "Accouplement entre le fuselage et le vérin intérieur", "[O]", (0, -8, 2))
    add(leger(bielle(0), "MVOLET_FUSELAGE_BIELLE"), "FUSELAGE_BIELLE", "BIELLE_0", "Première bielle, dans le fuselage", "[D]", (0, -8, 2), densite=.25); add(leger(moteur(), "MVOLET_MOTEUR"), "MOTEUR", "AILE", "Moteur électrique des volets, sous le plancher de cabine", "[D] fig. 7.2.4, [E] cotes", (0, -8, 0), densite=.25, cote="g")
    # ---- carenages
    for k, n in (("I", "intérieur"), ("C", "central"), ("E", "extérieur")):
        add(leger(carenage(k, "fixe"), "MVOLET_CARENAGE_FIXE_" + k, 50), "CARENAGE_FIXE_" + k, "AILE", "Carénage %s de rail de volet, moitié avant fixée sous l'aile" % n, "[M] profils de F-HAHF, N700EL, N883CA, [C] pièces de N101NX", (0, -22, 0), atlas="Y"); add(leger(carenage(k, "mobile"), "MVOLET_CARENAGE_MOBILE_" + k, 50), "CARENAGE_MOBILE_" + k, "VOLET", "Carénage %s de rail de volet, moitié arrière portée par le volet" % n, "[M] profils de F-HAHF, N700EL, N883CA", (0, -22, -10), atlas="Y")
    return L


DECORS = _decors()
