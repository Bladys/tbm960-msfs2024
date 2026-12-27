# -*- coding: utf-8 -*-
"""Lancer de rayons sur toute la sphere depuis plusieurs points : 1re face vue (dos compris) et 1re face de face (comme le simulateur). Sort un npz."""
import sys, os, math, time, json
import bpy, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
J = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8")); T0 = time.time()
RAC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; ICI = RAC + "/avion/revue3/travail_dedans"
bpy.ops.wm.open_mainfile(filepath=RAC + "/avion/revue3/projet/TBM960_ENSEMBLE.blend"); SC = bpy.context.scene; CMD = bpy.data.objects["COMMANDES"]; IN = .0254
for k, v in J.get("etat", {}).items(): CMD[k] = type(CMD[k])(v)
CMD.update_tag(); SC.frame_set(70); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
VB = np.array(((1, 0, 0), (0, 0, -1), (0, 1, 0)), float)
noms, mats, S, T, TO, TM, UV = [], [], [], [], [], [], []; base = 0; mi = {}
for o in SC.objects:
    if o.type != "MESH" or o.hide_render or not o.visible_get(): 
        if o.type == "MESH" and o.hide_render: continue
        if o.type != "MESH": continue
    e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); n = len(m.vertices)
    if not len(m.loop_triangles): e.to_mesh_clear(); continue
    c = np.empty(n * 3); m.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = c @ M[:3, :3].T + M[:3, 3]; c = (c @ VB) / IN
    k = len(m.loop_triangles); t = np.empty(k * 3, int); m.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); l = np.empty(k * 3, int); m.loop_triangles.foreach_get("loops", l); l = l.reshape(-1, 3); im = np.empty(k, int); m.loop_triangles.foreach_get("material_index", im)
    if np.linalg.det(M[:3, :3]) < 0: t = t[:, ::-1]; l = l[:, ::-1]
    u = np.zeros((k, 3, 2), np.float32)
    if m.uv_layers.active:
        q = np.empty(len(m.loops) * 2, np.float32); m.uv_layers.active.data.foreach_get("uv", q); u = q.reshape(-1, 2)[l]
    ms = []
    for s in (o.material_slots or []):
        nm = s.material.name if s.material else "-"; ms.append(mi.setdefault(nm, len(mi)))
    ms = np.array(ms or [mi.setdefault("-", len(mi))]); S.append(c); T.append(t + base); TO.append(np.full(k, len(noms))); TM.append(ms[np.clip(im, 0, len(ms) - 1)]); UV.append(u); noms.append(o.name); base += n; e.to_mesh_clear()
S = np.concatenate(S); T = np.concatenate(T); TO = np.concatenate(TO); TM = np.concatenate(TM); UV = np.concatenate(UV); print("triangles", len(T), "objets", len(noms), "%.0f s" % (time.time() - T0), flush=True)
np.savez(ICI + "/scene%s.npz" % J.get("suf", ""), S=S.astype(np.float32), T=T.astype(np.int32), TO=TO.astype(np.int16), TM=TM.astype(np.int16), UV=UV, noms=np.array(noms), mats=np.array([k for k, _ in sorted(mi.items(), key=lambda z: z[1])]))
A, B, C = (S[T[:, i]] for i in range(3)); N = np.cross(B - A, C - A); L = np.linalg.norm(N, axis=1); N /= np.maximum(L, 1e-12)[:, None]
bv = BVHTree.FromPolygons([tuple(p) for p in S.tolist()], T.tolist(), all_triangles=True); print("arbre %.0f s" % (time.time() - T0), flush=True)
Nl = N.tolist(); deux = {mi.get("TBM960_TAMIS", -1)}; TMl = TM.tolist()
for v in J["points"]:
    W = v.get("w", 1200); H = W // 2; o0 = v["oeil"]; d0 = np.array(v.get("vers", [0, 0, 1]), float); d0 /= np.linalg.norm(d0); up = np.array([0, 1., 0]); dr = np.cross(d0, up); dr /= np.linalg.norm(dr); up = np.cross(dr, d0)
    F1 = np.full(W * H, -1, np.int32); F2 = np.full(W * H, -1, np.int32); P2 = np.zeros((W * H, 3), np.float32); P1 = np.zeros((W * H, 3), np.float32); lon = ((np.arange(W) + .5) / W - .5) * 2 * math.pi; lat = (.5 - (np.arange(H) + .5) / H) * math.pi; i = 0
    for la in lat:
        if abs(la) > v.get("latmax", 1.0): i += W; continue
        cl, sl = math.cos(la), math.sin(la); D = (cl * np.cos(lon))[:, None] * d0 + (cl * np.sin(lon))[:, None] * dr + sl * up
        lo_ = lon.tolist(); lm = v.get("lonmax", 4.0)
        for kk, d in enumerate(D.tolist()):
            if abs(lo_[kk]) > lm: i += 1; continue
            o = o0; dv = Vector(d); a = 0.0
            for r_ in range(12):
                h = bv.ray_cast(o, dv)
                if h[0] is None: break
                f = h[2]; n = Nl[f]; dos = n[0] * d[0] + n[1] * d[1] + n[2] * d[2] > 0
                if r_ == 0: F1[i] = f; P1[i] = h[0]
                if not dos or TMl[f] in deux: F2[i] = f; P2[i] = h[0]; break
                o = h[0] + dv * 1e-3
            i += 1
    np.savez(ICI + "/ray_%s.npz" % v["nom"], F1=F1.reshape(H, W), F2=F2.reshape(H, W), P1=P1.reshape(H, W, 3), P2=P2.reshape(H, W, 3), oeil=o0, d0=d0, dr=dr, up=up); print("RAYONS", v["nom"], "%.0f s" % (time.time() - T0), flush=True)
