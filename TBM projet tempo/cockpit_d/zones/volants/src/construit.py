# -*- coding: utf-8 -*-
"""Construit toute la zone volants : formes basses (BAS) et hautes (HAUT), miroirs, mouvements, reperes VR. mm dans le repere local du volant (cotes.py)."""
import sys, os, math, json; S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/"; sys.path[:0] = [S + "socle", S + "zones/volants/src"]
from atelier import *
import pieces as P, matieres as MA, repere as R, geo
from cotes import *
Vd = S + "zones/volants/"
MA.ajoute("cuir_poignee", (43, 43, 45), .37, vr=.07, usure=((76, 76, 78), .20), sale=.07, grain_=("grain", .30, .006), libelle="cuir noir des poignees, grain modele")
MA.ajoute("fil_poignee", (108, 105, 101), .50, vc=.05, vr=.04, usure=((128, 125, 120), .10), sale=.14, grain_=("torsade", .55, .060), libelle="fil des surpiqures, plus clair que le cuir (photos 08a et 09a)")
MA.ajoute("platine", (24, 24, 26), .24, vc=.03, vr=.015, usure=((70, 70, 72), .16), sale=.02, libelle="platines des boutons, noir brillant uni")
MA.ajoute("corps_volant", (45, 45, 48), .44, usure=((86, 86, 89), .18), sale=.08, grain_=("grain", .30, .004), libelle="corps du volant, noir satine")
MA.ajoute("palonnier", (62, 63, 62), .68, vc=.07, vr=.06, usure=((142, 141, 137), .85), sale=.36, grain_=("grain", .45, .012), libelle="pedales, noir passe, bord des stries use")
MA.ajoute("palonnier_strie", (74, 75, 74), .65, vc=.06, vr=.06, usure=((150, 149, 145), .85), sale=.34, grain_=("grain", .45, .012), libelle="cotes des pedales, un peu plus claires que la plaque")
MA.ajoute("palonnier_arete", (102, 102, 98), .58, vc=.08, vr=.06, usure=((158, 157, 152), .80), sale=.20, grain_=("grain", .45, .010), libelle="bords uses des cotes et de la levre")
MA.ajoute("palonnier_frotte", (53, 54, 53), .60, vc=.07, vr=.06, usure=((120, 119, 116), .40), sale=.30, grain_=("grain", .45, .010), libelle="traces de semelles")
MA.ajoute("palonnier_frotte2", (45, 46, 45), .54, vc=.07, vr=.06, usure=((120, 119, 116), .40), sale=.26, grain_=("grain", .45, .008), libelle="traces de semelles, au milieu")
MA.ajoute("capot_palonnier", (31, 31, 33), .62, usure=((104, 104, 102), .40), sale=.16, grain_=("grain", .60, .008), libelle="caisson central des palonniers, peinture noire")
MA.ajoute("noir_verin", (32, 32, 34), .64, usure=((112, 112, 110), .40), sale=.30, libelle="corps du verin de frein, noir mat")
MA.ajoute("metal_palonnier", (158, 154, 144), .54, met=1, vc=.07, vr=.08, usure=((204, 201, 193), .35), sale=.42, libelle="axes et ferrures des palonniers, metal terni")
MA.ajoute("laiton_mat", (172, 147, 98), .50, met=1, vc=.06, vr=.07, usure=((206, 184, 136), .35), sale=.35, libelle="vis du caisson, laiton terni")
MA.ajoute("alu_poignee", (184, 184, 182), .46, met=1, vc=.03, vr=.05, usure=((214, 214, 212), .30), sale=.20, libelle="poignee de reglage, aluminium mat")
MA.ajoute("sigle", (206, 208, 211), .34, met=1, usure=((222, 222, 224), .28), sale=.05, grain_=("brosse", .35, .004), libelle="sigle TBM, aluminium brosse")
MIR = np.diag([-1., 1, 1, 1]); Ml = {k: R.cadre((k * XV, YV, AV), (1, 0, 0), (0, 1, 0), (0, 0, 1)) for k in (1, -1)}
B3 = np.stack([R.h_vers_blender(np.eye(3)[i]) - R.h_vers_blender(np.zeros(3)) for i in range(3)], 1); MB4 = np.eye(4); MB4[:3, :3] = B3 @ np.diag([-1., 1, 1]) @ np.linalg.inv(B3)      # miroir de l'avion, dans Blender
def loc(o, z, x=(-1, 0, 0)): z = unit(z); x = np.asarray(x, float); x = unit(x - (x @ z) * z); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, o; return M
def tr(x=0., y=0., z=0.): M = np.eye(4); M[:3, 3] = x, y, z; return M
def rx(d): c, s = math.cos(math.radians(d)), math.sin(math.radians(d)); M = np.eye(4); M[1:3, 1:3] = [[c, -s], [s, c]]; return M
def oriente(p, ref=(0, 0, 0), axe=None, sens=1):
    """faces tournees vers l'exterieur (sens 1) ou vers la reference (-1) : point, ou axe passant par ref"""
    ref = np.asarray(ref, float); s = 0.
    for f in p.f:
        q = p.v[list(f)]; c = q.mean(0); n = sum((np.cross(q[i] - c, q[(i + 1) % len(q)] - c) for i in range(len(q))), np.zeros(3)); d = c - ref
        if axe is not None: d = d - (d @ axe) * axe
        s += n @ d / (np.linalg.norm(d) + 1e-9)
    if s * sens < 0: p.f = [tuple(reversed(f)) for f in p.f]; p.uv = [list(reversed(u)) for u in p.uv]
    return p
# ------------------------------------------------------------------ mailles denses (forme haute) directement depuis numpy
def dense(nom, morceaux, M, ou="HAUT"):
    """morceaux : [(V mm, F quadrangles, finition)] ; finition : un nom, ou (noms, numero pour chaque face)"""
    V = np.vstack([v for v, _, _ in morceaux]) * .001; o = np.cumsum([0] + [len(v) for v, _, _ in morceaux]); F = np.vstack([f + d for (_, f, _), d in zip(morceaux, o)]).astype(np.int32); fins = list(dict.fromkeys(q for _, _, f in morceaux for q in ([f] if isinstance(f, str) else f[0]))); mi = np.concatenate([np.full(len(f), fins.index(q), np.int32) if isinstance(q, str) else np.array([fins.index(x) for x in q[0]], np.int32)[q[1]] for _, f, q in morceaux]); n = len(F); me = bpy.data.meshes.new(nom); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(4 * n); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(n, dtype=np.int32) * 4); [me.materials.append(geo.matiere(q)) for q in fins]; me.polygons.foreach_set("material_index", mi); me.uv_layers.new(name="UVMap"); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(n, bool)); me.validate(); ob = bpy.data.objects.new(nom, me); coll(ou).objects.link(ob); ob.matrix_world = Matrix(R.matrice_blender(M).tolist()); return ob
def grille(G, boucle, dehors=None):
    """faces d'une grille G[m][n] ; dehors : point ou None, pour orienter"""
    G = np.asarray(G, float); m, n = G.shape[:2]; c = n if boucle else n - 1; i, j = np.meshgrid(np.arange(m - 1), np.arange(c), indexing="ij"); j2 = (j + 1) % n; F = np.stack([i * n + j, i * n + j2, (i + 1) * n + j2, (i + 1) * n + j], -1).reshape(-1, 4); V = G.reshape(-1, 3)
    if dehors is not None:
        q = V[F]; nn = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); d = q.mean(1) - (dehors if np.ndim(dehors) == 1 else np.repeat(np.asarray(dehors)[:m - 1], c, 0))
        if (nn * d).sum() < 0: F = F[:, ::-1]
    return V, F
def miroir_np(V, F): return V * [-1, 1, 1], F[:, ::-1]
# ------------------------------------------------------------------ miroirs exacts de l'avion (volant droit)
def miroite(o, nom, attache=None, haut=False):
    W = np.array(o.matrix_world)
    if haut: n = bpy.data.objects.new(nom, o.data); o.users_collection[0].objects.link(n); n.matrix_world = Matrix((MB4 @ W).tolist()); return n
    me = o.data; k = len(me.loops); N = np.zeros(k * 3, np.float32); me.corner_normals.foreach_get("vector", N); m2 = me.copy(); m2.name = nom; m2.transform(Matrix.Diagonal((-1, 1, 1, 1))); vi, st, tt = (np.zeros(q, np.int32) for q in (k, len(me.polygons), len(me.polygons))); me.loops.foreach_get("vertex_index", vi); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tt); p = np.repeat(st, tt); rang = np.arange(k) - p; ordre = p + (np.repeat(tt, tt) - rang) % np.repeat(tt, tt)          # premier coin garde, les autres a l'envers
    uv = np.zeros(k * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); mi = np.zeros(len(st), np.int32); me.polygons.foreach_get("material_index", mi); co = np.zeros(len(m2.vertices) * 3, np.float32); m2.vertices.foreach_get("co", co); nv = bpy.data.meshes.new(nom); nv.vertices.add(len(co) // 3); nv.vertices.foreach_set("co", co); nv.loops.add(k); nv.loops.foreach_set("vertex_index", vi[ordre]); nv.polygons.add(len(st)); nv.polygons.foreach_set("loop_start", st); [nv.materials.append(m) for m in me.materials]; nv.polygons.foreach_set("material_index", mi); nv.uv_layers.new(name=me.uv_layers[0].name).data.foreach_set("uv", uv.reshape(-1, 2)[ordre].ravel()); nv.update(calc_edges=True); nv.polygons.foreach_set("use_smooth", np.ones(len(st), bool)); nv.normals_split_custom_set((N.reshape(-1, 3)[ordre] * [-1, 1, 1]).tolist()); bpy.data.meshes.remove(m2)
    n = bpy.data.objects.new(nom, nv); o.users_collection[0].objects.link(n); n.matrix_world = Matrix((MB4 @ W @ np.diag([-1., 1, 1, 1])).tolist()); n["miroir"] = o.name
    if attache: P.attache(n, attache)
    return n
# ================================================================== peau du volant
def peau():
    """grille de quadrangles de grilles.py, soudee sur les deux moities ; finitions par rang"""
    g = np.load(Vd + "travail/grille_bas.npz"); A, pil, nez = (g[k].astype(float) for k in ("A", "pil", "nez")); ic, ib = (int(g[k]) if k in g.files else v for k, v in (("ic", 11), ("ib", 23))); m, n = A.shape[0], A.shape[1] - 1; mp, h = pil.shape[0], pil.shape[1] - 1; V = [A[:, :n].reshape(-1, 3)]; k = m * n; ia = np.arange(k).reshape(m, n)
    ip = np.zeros((mp, h + 1), int); ip[0] = ia[-1, np.arange(h + 1) % n]; ip[1:] = k + np.arange((mp - 1) * (h + 1)).reshape(mp - 1, h + 1); V.append(pil[1:].reshape(-1, 3)); k += (mp - 1) * (h + 1)
    iz = np.zeros((mp, h + 1), int); iz[1:-1, 1:-1] = k + np.arange((mp - 2) * (h - 1)).reshape(mp - 2, h - 1); iz[0] = ia[-1, (n - np.arange(h + 1)) % n]; iz[:, 0], iz[:, -1], iz[-1] = ip[:, 0], ip[:, -1], ip[-1]; iz[0, 0], iz[0, -1] = ip[0, 0], ip[0, -1]; V.append(nez[1:-1, 1:-1].reshape(-1, 3)); V = np.vstack(V); F, M, I = [], [], []
    for i in range(m - 1):
        for q in range(n): F.append((ia[i, q], ia[i, (q + 1) % n], ia[i + 1, (q + 1) % n], ia[i + 1, q])); z = 0 if i < ic else 1 if i < ib else 2; M.append(("corps_volant", "cuir_poignee", "corps_volant")[z]); I.append(z if z < 2 else 1)
    for J, inv, z in ((ip, 0, 3), (iz, 1, 4)):
        for i in range(mp - 1):
            for q in range(h): f = (J[i, q], J[i, q + 1], J[i + 1, q + 1], J[i + 1, q]); F.append(f[::-1] if inv else f); M.append("corps_volant"); I.append(z)
    F = [tuple(int(x) for x in f) for f in F]; fente = {(int(ia[i, 30]), int(ia[i + 1, 30])) for i in range(m - 1)}; N = len(V); V2 = V * [-1, 1, 1]; ren = np.arange(N) + N; ren[:n] = np.arange(n); F = F + [tuple(int(ren[x]) for x in f[::-1]) for f in F]; M = M + M; I = I + [q + 10 for q in I]; fente |= {(int(ren[a]), int(ren[b])) for a, b in fente}; V = np.vstack([V, V2]); garde = np.r_[np.arange(N), np.arange(N + n, 2 * N)]; no = np.full(2 * N, -1); no[garde] = np.arange(len(garde)); V = V[garde]; F = [tuple(int(no[x]) for x in f) for f in F]; fente = {tuple(sorted((int(no[a]), int(no[b])))) for a, b in fente}
    return V, F, M, I, fente
def peau_objet(nom, M):
    """objet de la peau, deplie avec des coutures choisies : limites de pieces, plan du milieu, fente cote nez"""
    V, F, fins, ilot, fente = peau(); p = Piece(); p.ajoute(V, F, [[(V[i][0], V[i][1]) for i in f] for f in F], fins); q = np.vstack([V[list(f)] for f in F[:1]]); o = objet(p, nom, M, "BAS"); me = o.data; assert len(me.vertices) == len(V) and len(me.polygons) == len(F), "sommets fusionnes"
    par = {}
    for i, f in enumerate(F):
        for a, b in zip(f, f[1:] + f[:1]): par.setdefault((min(a, b), max(a, b)), []).append(ilot[i])
    sm = np.zeros(len(me.edges), bool); ev = np.zeros(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", ev); ev = np.sort(ev.reshape(-1, 2), 1)
    for i, (a, b) in enumerate(ev.tolist()): z = par[a, b]; sm[i] = len(z) != 2 or z[0] != z[1] or (a, b) in fente
    me.edges.foreach_set("use_seam", sm); bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=.002); bpy.ops.object.mode_set(mode="OBJECT"); echelle_vraie(o); return o
# ------------------------------------------------------------------ ecusson
RAINURE = [(0, 18.8), (5, 18.7), (10, 18.35), (15, 17.7), (20, 16.8), (25, 15.75), (30, 14.4), (35, 12.05), (38.5, 9.75), (40.9, 7.4), (42.1, 5.1), (42.2, 2.8), (41.5, .6), (40, -2.2), (37, -6.6), (33.5, -10.4), (30, -12.85), (25, -15.1), (19, -16.8), (10, -18.2), (0, -18.6)]      # moitie droite de la rainure, relevee sur l'ecusson redresse (deux photos), mm
def contour(nom, n):
    """bord exterieur de l'ecusson : la rainure lissee, elargie de 2,75 mm ; points serres dans les petits rayons"""
    q = np.array(RAINURE, float); q = np.vstack([q, q[-2:0:-1] * [-1, 1]]); q = q[::-1]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]; m = 1440; u = np.linspace(0, s[-1], m, endpoint=False); X = np.stack([np.interp(u, s, np.r_[q[:, i], q[0, i]]) for i in (0, 1)], 1); k = np.fft.fftfreq(m, 1 / m); g = np.exp(-.5 * (2 * np.pi * k / s[-1] * 2.6) ** 2); X = np.stack([np.real(np.fft.ifft(np.fft.fft(X[:, i]) * g)) for i in (0, 1)], 1); X = decale(X, -2.75 if nom == "rebord" else 0.)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([X, X[:1]]), axis=0), axis=1))]; d = np.roll(X, -1, 0) - np.roll(X, 1, 0); th = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); kk = np.abs(np.gradient(th)) / np.gradient(s[:-1]); w = np.r_[0, np.cumsum((.35 + 14 * kk) * np.diff(s))]; u = np.interp(np.linspace(0, w[-1], n, endpoint=False), w, np.arange(m + 1)); return np.stack([np.interp(u, np.arange(m + 1), np.r_[X[:, i], X[0, i]]) for i in (0, 1)], 1)
def decale(c, d):
    """contour rentre de d mm (vers l'interieur)"""
    t = np.roll(c, -1, 0) - np.roll(c, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; return c + d * np.c_[-t[:, 1], t[:, 0]]
MB = loc(BADGE_C, BADGE_N)                                 # X droite du pilote, Y haut, Z vers le pilote
PIN = (0., -17.0, -6.0)                                    # axe de la pince, bas de l'ecusson
def anneaux(c, prof): return np.array([np.c_[decale(c, d), np.full(len(c), z)] for d, z in prof])
SL = .385                                                  # pente des lettres, relevee sur deux photos redressees
def lettres():
    y0, y1 = -1.3, 5.8
    def q(x, y): return (x, y)
    def coin(a, b, c, r, n=5):
        a, b, c = map(np.array, (a, b, c)); u, v = unit(a - b), unit(c - b); p, s = b + u * r, b + v * r; return [tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * s) for t in np.linspace(0, 1, n)]
    T = [(-27.3, y1), (-9.6, y1), (-10.45, 3.65), (-18.1, 3.65), (-20.0, y0), (-22.95, y0), (-21.05, 3.65), (-28.15, 3.65)]
    B = [(-8.7, y1)] + coin((-8.7, y1), (8.9, y1), (8.0, 3.2), 1.6) + coin((8.9, y1), (7.85, 2.55), (6.2, 2.5), .6) + [(6.2, 2.45)] + coin((6.2, 2.45), (7.6, 2.2), (6.6, .2), .7) + coin((7.6, 2.2), (6.0, y0), (3.5, y0), 2.0) + [(-11.4, y0)]
    fB = [[(-5.8, 3.95), (4.95, 3.95), (4.7, 3.35), (-6.05, 3.35)], [(-6.85, 1.38), (3.85, 1.38), (3.6, .78), (-7.1, .78)]]
    M_ = [(8.0, y0)] + coin((8.0, y0), (10.65, y1), (18.2, y1), 1.7) + [(18.6, y1), (19.1, 5.15), (19.75, y1)] + coin((19.75, y1), (28.55, y1), (25.8, y0), 1.7) + [(25.8, y0), (22.75, y0)] + coin((22.75, y0), (24.65, 3.65), (20.2, 3.65), .5, 3) + [(20.2, 3.65), (18.3, y0), (15.2, y0)] + coin((15.2, y0), (17.05, 3.65), (12.7, 3.65), .6, 3) + [(12.9, 3.65), (11.1, y0)]
    return [(T, []), (B, fB), (M_, [])]
def aire2(c): c = np.asarray(c, float); return (c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]).sum()
def ccw(c): return list(c) if aire2(c) > 0 else list(reversed(c))
def ecusson():
    L = MB @ tr(*PIN); D = tr(*(-v for v in PIN)); r, q = contour("rebord", 40), contour("rebord", 200); prof = [(2.2, -4.6), (.55, -4.6), (0, -4.0), (0, -.95), (.75, -.15), (2.1, -.05), (2.85, -.5)]
    b = P.nappe(anneaux(r, prof), "corps_volant", True, 0, (True, True)); b = oriente(b, (0, 0, -2.3)).T(D)
    ph = [(2.2, -4.6), (.8, -4.6), (.35, -4.45), (.08, -4.1), (0, -3.7), (0, -1.15), (.06, -.85), (.22, -.55), (.48, -.28), (.85, -.1), (1.3, -.02), (1.8, 0), (2.2, -.05), (2.48, -.2), (2.62, -.42), (2.66, -.95), (2.75, -1.1), (3.05, -1.1), (3.14, -.95), (3.16, -.62), (3.25, -.48), (3.45, -.42)]
    h = P.nappe(anneaux(q, ph), "corps_volant", True, 0, (True, True)); h = oriente(h, (0, 0, -2.3)).T(D); g = somme([geo.extrusion(ccw(c), -.6, -.27, trous=[ccw(t) for t in tr_], fin="sigle") for c, tr_ in lettres()]).T(D); return b, [("PLAQUE", h), ("SIGLE", g)], L
def siege():
    """embase sous l'ecusson, posee sur le moyeu, et son bloc de charniere"""
    f = lambda n, prof: oriente(P.nappe(anneaux(contour("rebord", n), prof), "corps_volant", True, 0, (False, True)), (0, 0, -14)); m = lambda n: oriente(P.nappe(np.array([np.c_[contour("rebord", n) * .5, np.full(n, z)] for z in (-7.5, -4.65)]), "noir_mat", True, 0, (False, True)), (0, 0, -6), np.array([0, 0, 1.]))
    b = f(40, [(-3.2, -14.5), (-3.0, -8.2), (-2.3, -7.4), (0, -7.4)]) + m(16); h = f(200, [(-3.6, -14.5), (-3.15, -9.4), (-3.0, -8.6), (-2.85, -8.05), (-2.55, -7.65), (-2.1, -7.45), (-1.5, -7.4), (0, -7.4)]) + m(64); return b.T(MB), h.T(MB)
# ------------------------------------------------------------------ platines, boutons
ARR = P.arrondi
def vis_platine(x, z, incl=0.):
    """petite vis a six pans creux au fond de son trou, forme haute"""
    hx = P.six(1.25); return P.tour([(1.05, z - 1.2), (1.05, z - .12)] + ARR(1.05, z - .12, .92, z, 3)[1:] + [(.78, z)], 40, "acier", dessus=False).T(tr(x)) + P.tour([(.78, z), (.62, z - .04), (.62, z - .7), (.1, z - .8)], 36, "noir_mat", a0=0, rayon=lambda t, i, r: min(r, hx(t)) if i in (1, 2) else r).T(tr(x))
def perce(o, M, xs, r, z0, z1):
    """trous de vis dans une platine fermee (forme haute)"""
    decoupe(o, [objet(P.tour([(r, z0), (r, z1)], 48, "noir_mat", dessus=True, dessous=True).T(tr(x)), "outil", M, "HAUT") for x in xs]); return o
def cone(r, h=2.75, ri=6.45):
    b = P.tour([(r, -2.8), (r, .45), (r - .6, 1.0), (7.35, h - .15), (7.0, h), (ri, h), (ri, .4), (3.4, .4)], 28, "platine", dessus=False)
    p = [(r, -2.8), (r, .3)] + ARR(r, .3, r - .55, 1.0, 5)[1:]; q = [(7.35, h - .18), (7.2, h - .07), (7.0, h), (ri + .2, h), (ri + .06, h - .06), (ri, h - .2), (ri, .4), (2.0, .4)]; a = P.tour(p + q, 128, "platine", dessus=True, dessous=True); return b, a
def plat(r, ri=4.05):
    b = P.tour([(r + .5, -2.4), (r + .5, .0), (r, .0), (r, .25), (r - .35, .62), (ri, .62), (ri, -1.0), (1.6, -1.0)], 28, "platine", fins=["fond_joint", "fond_joint"] + ["platine"] * 5, dessus=False)
    a = P.tour([(r + .5, -2.4), (r + .5, -.08), (r + .42, 0), (r + .06, 0), (r, -.1), (r, .2)] + ARR(r, .2, r - .35, .62, 4)[1:] + [(r - .8, .62), (r - .95, .5), (r - 1.1, .5), (r - 1.25, .62), (ri + .15, .62), (ri, .48), (ri, -1.0), (1.0, -1.0)], 128, "platine", fins=["fond_joint"] * 4 + ["platine"] * 16, dessus=True, dessous=True); return b, a
def bouton(r, z0, z1, fin, trou=1.05, ch=.75, n=24, bombe=0.):
    b = P.tour([(r, z0), (r, z1 - ch), (r - ch * .9, z1)], n, fin); a = [(r, z0), (r, z1 - ch)] + ARR(r, z1 - ch, r - ch, z1, 6)[1:] + ([(r * .6, z1 + bombe * .6)] if bombe else [])
    a += [(trou + .35, z1 - .05), (trou + .12, z1 - .12), (trou, z1 - .3), (trou, z1 - 1.1), (.3, z1 - 1.15)] if trou else [(r * .3, z1 + bombe)]; return b, P.tour(a, 96, fin)
def collerette():
    """bague moletee fine autour du poussoir, sur la platine"""
    b = P.tour([(6.35, 1.0), (6.35, 3.2), (6.05, 3.5), (5.55, 3.5), (5.55, 2.2)], 24, "alu_anodise_noir", dessus=False); a = P.tour([(6.35, 1.0), (6.35, 3.2)] + ARR(6.35, 3.2, 6.0, 3.5, 4)[1:] + [(5.65, 3.5), (5.55, 3.4), (5.55, 1.0)], 96, "alu_anodise_noir", dessus=False); return b, a
def manip():
    """compensateur : embase, corps cylindrique, cinq gradins, poussoir central a gradins"""
    r = 11.8; z = 23.4; pb, ph = [(r, 1.05), (r, z)], [(r, 1.05), (r, z - .15), (r - .12, z)]; q = r
    for i in range(5): q -= .72; pb += [(q, z + .02), (q - .02, z + .82)]; ph += [(q + .06, z), (q, z + .08), (q - .01, z + .72), (q - .13, z + .82)]; z += .82
    pb += [(6.7, z), (6.5, z - 1.6)]; ph += [(6.85, z), (6.65, z - .1), (6.5, z - .4), (6.45, z - 1.8), (3., z - 1.9)]; b = P.tour(pb, 24, "noir_satin", dessus=False); a = P.tour(ph, 144, "noir_satin"); c = z
    b = b + P.tour([(6.5, c - 1.6), (5.75, c - 1.3), (5.75, c + 1.15), (4.95, c + 1.2), (4.95, c + 2.4), (4.1, c + 2.45), (4.05, c + 3.6), (3.2, c + 3.75), (2.6, c + 3.25)], 16, "noir_satin")
    a = a + P.tour([(5.75, c - 1.8), (5.75, c + .98), (5.6, c + 1.15), (5.05, c + 1.17), (4.97, c + 1.3), (4.95, c + 2.25), (4.8, c + 2.4), (4.2, c + 2.42), (4.1, c + 2.6), (4.05, c + 3.45), (3.85, c + 3.7), (3.2, c + 3.78), (2.95, c + 3.7), (2.8, c + 3.45), (2.5, c + 3.3), (1.2, c + 3.25), (1.0, c + 3.1)], 96, "noir_satin"); return b, a
def embase_trim():
    b = P.tour([(15., -3.0), (15., .45), (14.55, .9), (12.45, .9), (12.45, -2.2), (3., -2.2)], 34, "platine", dessus=False); a = P.tour([(15., -3.0), (15., .35)] + ARR(15., .35, 14.45, .9, 5)[1:] + [(12.6, .9), (12.45, .75), (12.45, -2.2), (2., -2.2)], 160, "platine", dessus=True, dessous=True); return b, a
# ------------------------------------------------------------------ gachettes (PTT, COM 2)
def gachette():
    pr = [(0, -4.0), (0, 1.7), (.55, 2.6), (1.6, 3.1)]; b = P.coussin(13.5, 18.5, 4.2, pr, 4, "noir_brillant"); f = lambda x, y: .45 * (1 - (x / 6.75) ** 2) + np.clip(-(y + 2) / 9, 0, 1) ** 2 * .9; h = P.coussin(13.5, 18.5, 4.2, [(0, -4.0), (0, 1.5), (.08, 1.95), (.3, 2.35), (.65, 2.65), (1.1, 2.83), (1.7, 2.92)], 12, "noir_brillant", bombe=f); return b, h
GA_C, GA_N = np.array([116.5, 84.0, 49.2]), unit((.34, -.38, .86))
# ================================================================== assemblage d'un volant
G = {}                                                     # nom gauche -> nom droit
def pose(g, d, bas, hauts, L, porte=None, dens=1.0, miroir=True, copie=False):
    """forme basse, formes hautes, puis le jumeau du volant droit"""
    M = Ml[1] @ L; o = objet(bas, g, M, "BAS"); ponderees(o); o["densite"] = dens; hs = [h if hasattr(h, "data") else objet(h, "%s__%s" % (g, n), M, "HAUT") for n, h in hauts]
    if porte: P.attache(o, porte)
    G[g] = (d, o, hs, porte, copie); return o
def volants():
    z = np.load(Vd + "travail/haute.npz"); I4 = np.eye(4); AX = loc((0, 0, 0), AXE, (1, 0, 0)); o = peau_objet("VOL_001", Ml[1]); bas, hauts = [], []; m = [1, 1, 1], [-1, 1, 1]
    for c, sfx in ((0, "E"), (1, "I")):                    # peau haute, moitie exterieure puis interieure
        for nom, cle, bcl, fin in (("CUIR", "cuir%d" % c, True, "cuir_poignee"), ("BAGUE", "bague", True, "corps_volant"), ("PIL", "pil", False, "corps_volant"), ("NEZ", "nez", False, "corps_volant")):
            A = z[cle].astype(float); ref = A.mean(1) if bcl else np.array([104., 98, 28]); V, F = grille(A, bcl, ref); hauts.append(dense("VOL_001__%s_%s" % (nom, sfx), [(V, F, fin) if c == 0 else (*miroir_np(V, F), fin)], Ml[1]))
        T = z["fils%d" % c].astype(float); X, N = T[..., :3], T[..., 3:]; t = np.gradient(X, axis=1); t /= np.linalg.norm(t, axis=-1, keepdims=True); b = np.cross(t, N); an = np.linspace(0, 2 * np.pi, 7)[:-1]; e = np.array([.12, .22, .27, .28, .27, .22, .12])[None, :, None, None]; Q = X[:, :, None] + e * (np.cos(an)[None, None, :, None] * N[:, :, None] + np.sin(an)[None, None, :, None] * b[:, :, None]); L = [grille(q, True, q.mean(1)) for q in Q]; hauts.append(dense("VOL_001__FILS_%s" % sfx, [(V, F, "fil_poignee") if c == 0 else (*miroir_np(V, F), "fil_poignee") for V, F in L], Ml[1]))
    A = z["corps"].astype(float); V, F = grille(A, True, A.mean(1)); hauts.append(dense("VOL_001__CORPS", [(V, F, "corps_volant"), (*miroir_np(V, F), "corps_volant")], Ml[1]))
    sb, sh = siege(); bas.append(sb); hh = [("SIEGE", sh)]
    db = P.tour([(29.5, 30), (29.3, 52), (28.0, 60.5), (25.4, 66.9), (24.6, 67.6), (22.5, 67.6), (22.5, 74.0), (21.8, 74.7), (19.25, 74.7)], 34, "corps_volant", fins=["corps_volant"] * 5 + ["noir_mat"] * 3, dessus=False); dh = P.tour([(29.5, 30), (29.45, 45), (29.3, 52), (29.0, 55.5), (28.6, 58.5), (28.0, 61), (27.2, 63.3), (26.3, 65.3), (25.7, 66.5), (25.3, 67.15), (24.8, 67.5), (24.3, 67.6), (22.75, 67.6), (22.5, 67.75), (22.5, 73.8)] + ARR(22.5, 73.8, 21.6, 74.7, 5)[1:] + [(19.25, 74.7)], 144, "corps_volant", fins=["corps_volant"] * 12 + ["noir_mat"] * 8, dessus=False); bas.append(db.T(AX)); hh.append(("DOS", dh.T(AX)))
    PL = []                                                # platines : (code texte, centre, normale, basse, haute, entraxe des vis, z du trou)
    for nom, (c, n, d), mi, (pb, ph), ex_, zt in (("DISC", DISC, 0, cone(11.2), 9.0, 1.0), ("CWS", CWS, 0, plat(9.8), 8.3, .1), ("CHECK", CHECK, 1, cone(11.2), 9.3, .85), ("IDENT", DISC, 1, cone(11.0), 9.1, .95), ("TIMER", CWS, 1, plat(9.65), 7.95, .1), ("TRIM", TRIM, 0, embase_trim(), 13.6, .4)):
        L = loc(c * m[mi], n * np.array(m[mi])); bas.append(pb.T(L)); xs = (-ex_, ex_); h = objet(ph, "VOL_001__PL_" + nom, Ml[1] @ L, "HAUT"); R_ = 1.3 if nom != "TRIM" else 1.2
        if nom == "TRIM": an = math.radians(152); pts = [(13.55 * math.cos(an), 13.55 * math.sin(an)), (-13.55 * math.cos(an), -13.55 * math.sin(an))]
        else: pts = [(x, 0.) for x in xs]
        decoupe(h, [objet(P.tour([(R_, zt - 1.6), (R_, 6.)], 48, "noir_mat", dessus=True, dessous=True).T(tr(x, y)), "outil%d" % i, Ml[1] @ L, "HAUT") for i, (x, y) in enumerate(pts)]); h.data.set_sharp_from_angle(angle=math.radians(28)); hauts.append(h)
        for i, (x, y) in enumerate(pts): hh.append(("VIS_%s%d" % (nom, i), vis_platine(0, zt - .1).T(tr(x, y)).T(L)))
        if nom in ("DISC", "CHECK", "IDENT"): cb, ch = collerette(); bas.append(cb.T(L)); hh.append(("COL_" + nom, ch.T(L)))
    x = objet(somme(bas), "ajout", Ml[1], "BAS"); o.select_set(False); bpy.ops.object.select_all(action="DESELECT"); x.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); ponderees(o); o["densite"] = 1.0; P.attache(o, "VOL_001_COLONNE"); hauts += [objet(h, "VOL_001__" + n, Ml[1], "HAUT") for n, h in hh]; G["VOL_001"] = ("VOL_012", o, hauts, "VOL_001_COLONNE", False)
    # colonne
    tb = P.tour([(19, 62), (19, 179), (19, 296), (18, 297)], 32, "noir_brillant"); th = P.tour([(19, 62), (19, 296)] + ARR(19, 296, 18, 297, 4)[1:], 144, "noir_brillant"); pose("VOL_001_COLONNE", "VOL_012_COLONNE", tb, [("TUBE", th)], AX, dens=.4)
    # boutons
    v = "VOL_001"; f = lambda pl, mi: loc(pl[0] * m[mi], pl[1] * np.array(m[mi]))
    b, h = manip(); pose("VOL_002", "VOL_013", b, [("CORPS", h)], f(TRIM, 0), v)
    b, h = bouton(5.4, 1.95, 7.5, "rouge_vif", 1.15, .8, 24); pose("VOL_003", "VOL_014", b, [("CORPS", h)], f(DISC, 0), v)
    b, h = bouton(3.7, .08, 3.0, "noir_satin", 0, .6, 20, .18); pose("VOL_004", "VOL_015", b, [("CORPS", h)], f(CWS, 0), v)
    b, h = bouton(5.0, 1.95, 6.3, "noir_brillant", 1.0, .7, 24); pose("VOL_007", "VOL_018", b, [("CORPS", h)], f(CHECK, 1), v)
    b, h = bouton(5.0, 1.95, 5.7, "noir_brillant", 1.0, .7, 24); pose("VOL_009", "VOL_020", b, [("CORPS", h)], f(DISC, 1), v)
    b, h = bouton(3.7, .08, 3.6, "noir_satin", 0, .6, 20, .18); pose("VOL_010", "VOL_021", b, [("CORPS", h)], f(CWS, 1), v)
    b, h = gachette()
    for g_, d_, mi in (("VOL_005", "VOL_016", 0), ("VOL_006", "VOL_017", 1)): L = loc(GA_C * m[mi], GA_N * np.array(m[mi]), (1, 0, 0)) @ tr(0, 8.2, 0); pose(g_, d_, b.T(tr(0, -8.2, 0)), [("CORPS", h.T(tr(0, -8.2, 0)))], L, v)
    b, h, L = ecusson(); pose("VOL_011", "VOL_022", b, h, L, v, copie=True)
    # bague de guidage dans le plan de la tole, derriere elle ; fourreau ferme le long du tube
    pl = R.PLANS["bas"]; u0, v0, _ = pl.uv((TROU[0], 7.55, TROU[2])); Mt = pl.M(u0, v0, 0); ix = np.linalg.inv(Mt); ax = ix[:3, :3] @ AXE; ax = unit(ax); c0_ = (ix @ np.r_[XV, YV, AV, 1])[:3]; c0_ = c0_ - ax * (c0_[2] / ax[2])
    def bague(n, prof, fin):
        g = P.tour(prof, n, fin, dessus=False); t = 2 * np.pi * (np.arange(n) + .5) / n; d = np.c_[np.cos(t), np.sin(t), np.zeros(n)]; r = 23.35; rg = []; e1 = unit(np.cross([0, 1., 0], ax)) * (1 if ax[2] < 0 else -1); e2 = np.cross(ax, e1)
        for k, (z_, w) in enumerate(((-6.0, 0.), (-16.0, .5), (-28.0, 1.), (-214.0, 1.))):
            c = c0_ + ax * (z_ / ax[2]); c1 = np.array([0, 0, z_]) * (1 - w) + c * w; e = d[:, :1] * unit(np.array([1., 0, 0]) - ax[0] * ax) + d[:, 1:2] * unit(np.array([0, 1., 0]) - ax[1] * ax); rg.append(c1 + r * ((1 - w) * d + w * e))
        s = P.nappe(np.array(rg), "fond_joint", True, 0, (False, True)); return g + oriente(s, c0_ + ax * 60, ax, -1)
    bb = bague(36, [(34, -4.6), (34, -3.0), (33.6, -2.6), (24.0, -2.6), (23.35, -3.2), (23.35, -6.0)], "noir_mat"); bh = bague(144, [(34, -4.6), (34, -3.0), (33.6, -2.6), (24.3, -2.6), (23.9, -2.68), (23.6, -2.85), (23.42, -3.1), (23.35, -3.4), (23.35, -6.0)], "noir_mat"); o = objet(bb, "VOL_001_FIXE", Mt, "BAS"); ponderees(o); o["densite"] = .3; G["VOL_001_FIXE"] = ("VOL_012_FIXE", o, [objet(bh, "VOL_001_FIXE__CORPS", Mt, "HAUT")], None, False)
def droite():
    """volant droit : vraies mailles en miroir (memes pixels) ; la pince et son sigle sont copies, pas retournes"""
    for g, (d, o, hs, porte, copie) in list(G.items()):
        pd = G[porte][0] if porte else None
        if copie:
            W = np.array(o.matrix_world); W2 = MB4 @ W @ np.diag([-1., 1, 1, 1]); n = bpy.data.objects.new(d, o.data); coll("BAS").objects.link(n); n.matrix_world = Matrix(W2.tolist()); n["densite"] = o["densite"]; P.attache(n, pd)
            for h in hs: q = bpy.data.objects.new(h.name.replace(g, d, 1), h.data); coll("HAUT").objects.link(q); q.matrix_world = Matrix(W2.tolist())
        else:
            miroite(o, d, pd)
            for h in hs: miroite(h, h.name.replace(g, d, 1), haut=True)
if __name__ == "__main__":
    raise SystemExit("lancer tout.py -- construit ...")
