# Trouve, sur la planche T, le carre de texture qui porte un point 3D d'un objet : tache.py <fichier.blend> <dossier cartes> <objet> x,y,a <sortie.png> [rayon px]
import sys; sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]
import bpy, numpy as np, mathutils
bpy.ops.wm.open_mainfile(filepath=A[0]); o = bpy.data.objects[A[2]]; M = o.matrix_world; m = o.data; uv = m.uv_layers.active.data; Z_ = [np.array(list(map(float, s.split(",")))) for s in A[3].split(";")]
if len(Z_) == 1:      # point donne en pouces
    x, y, a = Z_[0]; q = M.inverted() @ (mathutils.Vector((x, -a, y)) * .0254); ok, c, n, i = o.closest_point_on_mesh(q)
else:                  # centre;dir;large,largeur_px,hauteur_px,px,py : pixel d'une image de regarde.py
    C, D, (la, W, H, px, py) = Z_; D = D / np.linalg.norm(D); r = np.cross([0, 1.0, 0], D) if abs(D[1]) < .99 else np.array([0, 0, 1.0]); r = -r / np.linalg.norm(r); up = np.cross(D, r); up = up if up[1] > 0 else -up
    best = None
    for s in (1, -1):
        P = C + s * r * (px - W / 2) * la / W - up * (py - H / 2) * la / W + D * 30; h = lambda v: mathutils.Vector((v[0], -v[2], v[1])); I_ = M.inverted(); ok, c, n, i = o.ray_cast(I_ @ (h(P) * .0254), (I_.to_3x3() @ -h(D)).normalized()); print("sens", s, ok, i, [round(float(k), 2) for k in ((M @ c) / .0254)] if ok else None)
        if ok and s == int(A[6]) if len(A) > 6 else ok and best is None: best = (c, i)
    c, i = best; q = c
f = m.polygons[i]
tri = [m.vertices[m.loops[l].vertex_index].co for l in f.loop_indices]; U = [uv[l].uv for l in f.loop_indices]
b = mathutils.geometry.barycentric_transform(c, tri[0], tri[1], tri[2], U[0].to_3d(), U[1].to_3d(), U[2].to_3d()); print("face", i, "uv", tuple(round(v, 5) for v in b[:2]), "ecart mm", round((c - q).length * 1000, 2), [tuple(round(w, 4) for w in u) for u in U], "couches", [l.name for l in m.uv_layers])
R = int(A[5]) if len(A) > 5 else 40; im = []
for s in ("couleur", "ao", "normale", "orm", "finition"):
    I = bpy.data.images.load(A[1] + "/escalier_coffre_%s.png" % s); w, h = I.size; P = np.array(I.pixels[:], np.float32).reshape(h, w, 4); u, v = b[0] * w, b[1] * h; x0, y0 = int(u) - R, int(v) - R
    Q = np.zeros((2 * R, 2 * R, 3), np.float32)
    for r in range(2 * R):
        for k in range(2 * R):
            if 0 <= y0 + r < h and 0 <= x0 + k < w: Q[r, k] = P[y0 + r, x0 + k, :3]
    im.append(Q); print(s, w, h, "au point", np.round(P[int(v), int(u)], 3).tolist(), "min", np.round(Q.min((0, 1)), 3).tolist(), "max", np.round(Q.max((0, 1)), 3).tolist())
Z = np.concatenate(im, 1); Z = np.repeat(np.repeat(Z, 6, 0), 6, 1); H, W = Z.shape[:2]; J = bpy.data.images.new("j", W, H); J.pixels = np.dstack([Z, np.ones((H, W, 1), np.float32)]).ravel().tolist(); J.filepath_raw = A[4]; J.file_format = "PNG"; J.save(); print("ecrit", A[4])
