# -*- coding: utf-8 -*-
"""Lit les formes basses voisines : trous des platines, paroi de la coque derriere les poignees de reglage."""
import sys, os; S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/"; sys.path.insert(0, S + "socle")
from atelier import *
vide(); T = {}
for z in ("planche_cotes", "coque", "console", "sieges"):
    f = S + "zones/%s/sortie/%s_bas.blend" % (z, z)
    if not os.path.exists(f): print("absent", z); continue
    with bpy.data.libraries.load(f, link=False) as (src, dst): dst.objects = [n for n in src.objects if z != "planche_cotes" or n.startswith(("PLQ_VOL", "PLANCHE", "TOLE", "PIL_", "CKP", "FOND"))]
    for o in dst.objects:
        if o is None or o.type != "MESH": continue
        W = np.array(o.matrix_basis); p = o.parent
        while p is not None: W = np.array(p.matrix_basis) @ W; p = p.parent
        v = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); v = R.blender_vers_h(v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]); T[z, o.name] = v; me = o.data; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); T[z, o.name, "t"] = t.reshape(-1, 3)
    print(z, len(dst.objects), "objets", os.path.getmtime(f))
pl = R.PLANS["bas"]
for (z, n), v in [(k, v) for k, v in T.items() if len(k) == 2]:
    if z == "planche_cotes" and n.startswith("PLQ_VOL"):
        s = 1 if v[:, 0].mean() > 0 else -1; u0, v0, _ = pl.uv((s * 12.55, 7.55, -114.25)); q = np.array([pl.uv(p) for p in v]); d = np.hypot(q[:, 0] - u0, q[:, 1] - v0); k = d < 31; c = q[k]; print(n, "sommets au bord du trou", k.sum(), "rayons", d[k].min().round(2), d[k].max().round(2), "centre uv", c[:, :2].mean(0).round(2), "attendu", round(u0, 2), round(v0, 2), "n", c[:, 2].min().round(2), c[:, 2].max().round(2), "centre H", v[k].mean(0).round(3), "boite", v.min(0).round(2), v.max(0).round(2))
for (z, n), v in [(k, v) for k, v in T.items() if len(k) == 2]:                     # paroi au droit des poignees de reglage
    if z in ("coque", "console"):
        t = T[z, n, "t"]; A, B, C = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        for s in (1, -1):
            for y, a in ((1.3, -111.5), (3.0, -111.5), (-.4, -111.5), (1.3, -113.1), (1.3, -109.9)):
                o = np.array([s * 14.0, y, a]); d = np.array([s * 1.0, 0, 0]); e1, e2 = B - A, C - A; h = np.cross(d, e2); det = (e1 * h).sum(1); ok = np.abs(det) > 1e-9; f = np.where(ok, 1 / np.where(ok, det, 1), 0); q = o - A; uu = f * (q * h).sum(1); r = np.cross(q, e1); vv = f * (r @ d); tt = f * (e2 * r).sum(1); m = ok & (uu >= 0) & (vv >= 0) & (uu + vv <= 1) & (tt > 0) & (tt < 14)
                if m.any(): j = np.nonzero(m)[0][tt[m].argmin()]; nn = np.cross(e1[j], e2[j]); nn /= np.linalg.norm(nn); print("paroi", z, n, "cote", s, (y, a), "x = %.2f" % (s * (14 + tt[j])), "normale", nn.round(2))
