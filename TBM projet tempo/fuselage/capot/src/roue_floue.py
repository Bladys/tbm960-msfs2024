# -*- coding: utf-8 -*-
"""Roue floue du train : le simulateur la montre a la place de la roue detaillee au-dessus de 400 tr/min.
Silhouette de revolution relevee sur la roue elle-meme ; sa couleur est la moyenne, sur un tour, de ce que l'on voit a chaque rayon. La moyenne est ecrite dans une
bande reservee en haut de la texture TBM960_ROUE : une ligne par point du profil, du moyeu gauche au moyeu droit en passant par la bande de roulement."""
import math, os
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from niveaux import lis, tris, uvs, IN

BANDE = 64                                                # hauteur reservee en pixels, en haut de la texture
TOURS = 72


def _image(chemin):
    im = bpy.data.images.load(chemin, check_existing=False); im.colorspace_settings.name = "Non-Color"; p = np.zeros(len(im.pixels), np.float32); im.pixels.foreach_get(p); return im, p.reshape(im.size[1], im.size[0], -1)


def roue_floue(pieces, centre, texdir, jeu="TBM960_ROUE", segments=40, dossiers=(), coll=None, mat=None):
    """pieces : objets de la roue dans l'etat de repos ; centre : (x, y, z) de l'essieu dans Blender (metres), axe suivant X."""
    lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); inv = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 0) ** (1 / 2.4) - .055)
    V, F, U, n = [], [], [], 0
    for o in pieces:
        me = o.data; co = lis(me.vertices, "co", 3).astype(float); t = tris(me); V.append(co); F.append(lis(me.loops, "vertex_index", 1, np.int32)[t] + n); U.append(uvs(me)[t]); n += len(co)
    V = (np.vstack(V) - np.array(centre)) / IN; F, U = np.vstack(F), np.vstack(U); arbre = BVHTree.FromPolygons(V.tolist(), F.tolist()); r = np.hypot(V[:, 1], V[:, 2]); R = float(r.max()); X = float(np.abs(V[:, 0]).max()) + 1
    noms = {s: _image(os.path.join(texdir, "%s_%s.png" % (jeu, s))) for s in ("ALBD", "COMP")}; H, L = noms["ALBD"][1].shape[:2]

    def lit(depart, sens):
        """Point touche, puis couleur, occlusion, rugosite et metal lus dans les textures."""
        p, nn, k, d = arbre.ray_cast(Vector(depart), Vector(sens), 4 * R)
        if k is None:
            return None
        a, b, c = V[F[k]]; v0, v1, v2 = b - a, c - a, np.array(p) - a; d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1; q = max(d00 * d11 - d01 * d01, 1e-12); w1, w2 = (d11 * d20 - d01 * d21) / q, (d00 * d21 - d01 * d20) / q; u = U[k][0] * (1 - w1 - w2) + U[k][1] * w1 + U[k][2] * w2
        i, j = int(np.clip(u[1] * H, 0, H - 1)), int(np.clip(u[0] * L, 0, L - 1)); return np.array(p), np.r_[lin(noms["ALBD"][1][i, j, :3]), noms["COMP"][1][i, j, :3]]
    pts, moy = [], []
    angles = np.linspace(0, 2 * math.pi, TOURS, endpoint=False)

    def tour(f):
        q = [f(math.cos(a), math.sin(a)) for a in angles]; q = [x for x in q if x]
        return (np.array([x[0] for x in q]), np.mean([x[1] for x in q], 0)) if len(q) > TOURS // 6 else (None, None)
    for cote in (1, -1):
        L_ = []
        for rr in list(np.linspace(.25, R * .92, 22)):
            p, m = tour(lambda c, s: lit((cote * X, rr * c, rr * s), (-cote, 0, 0)))
            if p is not None:
                x = np.sort(cote * p[:, 0]); L_.append((cote * float(x[int(.6 * (len(x) - 1))]), rr, m))
        x_ep = max(abs(q[0]) for q in L_[-3:]); pts.append((cote, L_))
    # bande de roulement : rayons vers l'axe
    xg, xd = pts[0][1][-1][0], pts[1][1][-1][0]; B = []
    for x in np.linspace(xg, xd, 9)[1:-1]:
        p, m = tour(lambda c, s: lit((x, 1.4 * R * c, 1.4 * R * s), (0, -c, -s)))
        if p is not None:
            B.append((float(x), float(np.hypot(p[:, 1], p[:, 2]).mean()), m))
    P = pts[0][1] + B + pts[1][1][::-1]; n = len(P); lg = np.r_[0, np.cumsum([math.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]) for i in range(n - 1)])]; lg /= lg[-1]
    # bande moyenne dans les images : largeur 1000 px, ligne haute
    ech = H / 2048; mg = max(2, round(8 * ech)); larg = round(1000 * ech); x_ = np.linspace(0, 1, larg); C = np.stack([np.interp(x_, lg, [p[2][k] for p in P]) for k in range(6)], 1); h0 = H - round(BANDE * ech) + round(4 * ech)      # tout est proportionnel a la taille de l'image
    for d in (texdir, *dossiers):
        for s, val in (("ALBD", inv(C[:, :3])), ("COMP", C[:, 3:]), ("NORM", np.tile([.5, .5, 1.0], (larg, 1)))):
            f = os.path.join(d, "%s_%s.png" % (jeu, s))
            if not os.path.exists(f):
                continue
            im, p = _image(f); p[h0:H, mg:3 * mg + larg, :3] = np.vstack([val[:1].repeat(mg, 0), val, val[-1:].repeat(mg, 0)])[None]; im.pixels.foreach_set(p.ravel()); im.filepath_raw = f; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
    for im, _ in noms.values():
        bpy.data.images.remove(im)
    # maillage de revolution
    vs, fs, us = [], [], []
    for k in range(segments + 1):
        a = 2 * math.pi * k / segments
        for x, rr, _ in P:
            vs.append(((x) * IN + centre[0], rr * math.cos(a) * IN + centre[1], rr * math.sin(a) * IN + centre[2]))
    v = ((h0 + H) / 2) / H
    for k in range(segments):
        for i in range(n - 1):
            a, b = k * n + i, (k + 1) * n + i; fs.append((a, a + 1, b + 1, b)); us += [((2 * mg + lg[j] * larg) / L, v) for j in (i, i + 1, i + 1, i)]
    me = bpy.data.meshes.new("ROUE_FLOUE"); me.from_pydata(vs, [], fs); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", np.array(us, np.float32).ravel()); me.polygons.foreach_set("use_smooth", [True] * len(fs)); me.update()
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.set_sharp_from_angle(angle=math.radians(50)); o = bpy.data.objects.new("t_ROUE_FLOUE", me)
    if mat: me.materials.append(mat)
    if coll: coll.objects.link(o)
    print("roue floue : %d points de profil, rayon %.2f in, couleur du flanc %s" % (n, R, np.round(P[len(pts[0][1]) - 4][2][:3], 3))); return o
