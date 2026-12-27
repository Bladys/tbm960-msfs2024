"""pointe.py -- <fus1.blend> sf=<dossier fuselage> vue=x,y,z;dx,dy,dz;large px=418,398 [taille=1400x900] [focale=70] [etat=soute:1] [cartes=<dossier>] [sortie=<png>] [rayon=40]
Quel objet, quel point (avion ferme, pouces) et quel carre de la planche T se trouvent sous un pixel d'une image de regarde2.py, ouvrants dans l'etat donne."""
import sys, math, numpy as np, bpy
from mathutils import Vector, Matrix, geometry
A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A[1:]); bpy.ops.wm.open_mainfile(filepath=A[0]); sys.path.insert(0, Q["sf"]); import mouvement_fus as K; IN = .0254
M = K.etat(**{k: float(v) for k, v in (x.split(":") for x in Q.get("etat", "").split(",") if x)}); c, d, l = Q["vue"].split(";")[:3]; f3 = lambda s: np.array([float(x) for x in s.split(",")]); c, d, l = f3(c), f3(d), float(l); W, H = (int(x) for x in Q.get("taille", "1400x900").split("x")); fo = float(Q.get("focale", 70)); px, py = f3(Q["px"])
d /= np.linalg.norm(d); p = c + d * l * fo / 36; z = d; x = np.cross([0, 1.0, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x); r = x * (px - W / 2) / W * 36 / fo - y * (py - H / 2) / W * 36 / fo - z; r /= np.linalg.norm(r); S = lambda v: Vector((v[0], -v[2], v[1])); T = []
for o in bpy.data.objects:
    if o.type != "MESH": continue
    g = o.get("os", "FUSELAGE"); m = np.linalg.inv(M[g]) if g in M else np.eye(4); q = (m @ np.r_[p, 1])[:3]; e = m[:3, :3] @ r; I = o.matrix_world.inverted(); ok, co, n, i = o.ray_cast(I @ (S(q) * IN), (I.to_3x3() @ S(e)).normalized())
    if ok: w = o.matrix_world @ co / IN; h = np.array([w.x, w.z, -w.y]); T.append((float(np.linalg.norm(h - q)), o, i, co, h, float((o.matrix_world.to_3x3() @ n).normalized() @ S(e))))
T.sort(key=lambda t: t[0])
for t in T[:4]: print("a %.2f in : %s, face %d, point ferme %s, %s" % (t[0], t[1].name, t[2], np.round(t[4], 3).tolist(), "ENVERS" if t[5] > 0 else "endroit"))
if "cartes" in Q and T:
    _, o, i, co, h, _ = T[0]; me = o.data; f = me.polygons[i]; uv = me.uv_layers.active.data; L = list(f.loop_indices); best = None
    for k in range(1, len(L) - 1):
        t = [L[0], L[k], L[k + 1]]; P3 = [me.vertices[me.loops[a].vertex_index].co for a in t]
        if best is None or geometry.intersect_point_tri(co, *P3): best = (t, P3)
    b = geometry.barycentric_transform(co, *best[1], *[uv[a].uv.to_3d() for a in best[0]]); R = int(Q.get("rayon", 40)); im = []; print("uv", round(b[0], 5), round(b[1], 5))
    for s in ("couleur", "ao", "normale", "orm"):
        J = bpy.data.images.load("%s/%s_%s.png" % (Q["cartes"], Q.get("planche", "escalier_coffre"), s)); w, h_ = J.size; Z = np.array(J.pixels[:], np.float32).reshape(h_, w, 4); u, v = int(b[0] * w), int(b[1] * h_); C = np.zeros((2 * R, 2 * R, 3), np.float32); y0, x0 = v - R, u - R; ys, xs = max(0, y0), max(0, x0); B_ = Z[ys:y0 + 2 * R, xs:x0 + 2 * R, :3]; C[ys - y0:ys - y0 + B_.shape[0], xs - x0:xs - x0 + B_.shape[1]] = B_; im.append(C); print(s, (w, h_), "au point", np.round(Z[v, u, :3], 3).tolist())
    Z = np.concatenate(im, 1); Z = np.repeat(np.repeat(Z, 6, 0), 6, 1); h_, w = Z.shape[:2]; J = bpy.data.images.new("j", w, h_); J.pixels = np.dstack([Z, np.ones((h_, w, 1), np.float32)]).ravel().tolist(); J.filepath_raw = Q["sortie"]; J.file_format = "PNG"; J.save(); print("ecrit", Q["sortie"])
