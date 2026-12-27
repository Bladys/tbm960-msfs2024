"""ombre.py -- <blend> sf=<dossier> p=x,y,a (avion ferme) groupe=PORTE_SOUTE etat=soute:1 vers=dx,dy,da [r=.12] : pieces dont un sommet ou une face passe a moins de r du rayon qui part du point vers la lumiere."""
import sys, numpy as np, bpy
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A[1:]); bpy.ops.wm.open_mainfile(filepath=A[0]); sys.path.insert(0, Q["sf"]); import mouvement_fus as K; IN = .0254; f3 = lambda s: np.array([float(x) for x in s.split(",")])
M = K.etat(**{k: float(v) for k, v in (x.split(":") for x in Q["etat"].split(",") if x)}); W = M[Q["groupe"]] if Q.get("groupe") in M else np.eye(4); p = (W @ np.r_[f3(Q["p"]), 1])[:3]; d = f3(Q["vers"]); d /= np.linalg.norm(d); r = float(Q.get("r", .12)); S = lambda v: Vector((v[0], -v[2], v[1])); print("point ouvert", np.round(p, 2)); u = np.cross(d, [0, 1.0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u); T = {}
for o in bpy.data.objects:
    if o.type != "MESH": continue
    g = o.get("os", "FUSELAGE"); m = np.linalg.inv(M[g]) if g in M else np.eye(4); I = o.matrix_world.inverted(); e = m[:3, :3] @ d
    for i in range(33):
        a = 2 * np.pi * i / 8; q = p + d * .06 + (u * np.cos(a) + w * np.sin(a)) * r * (0 if i == 32 else (1 + i // 8) / 4); q = (m @ np.r_[q, 1])[:3]; ok, co, n, f = o.ray_cast(I @ (S(q) * IN), (I.to_3x3() @ S(e)).normalized())
        if ok: h = o.matrix_world @ co / IN; L = float(np.linalg.norm(np.array([h.x, h.z, -h.y]) - q)); T.setdefault(o.name, []).append((round(L, 2), i))
for k, v in sorted(T.items(), key=lambda t: min(t[1])): print(k, "a", min(v)[0], "pouces ;", len(v), "rayons sur 33", "(rayon central)" if any(i == 32 for _, i in v) else "")
