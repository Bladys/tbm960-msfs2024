# -*- coding: utf-8 -*-
"""Inventaire des pieces du fichier maitre du fuselage (lecture seule) : module, groupe, noeud porteur, planche, triangles, faces vues, sommets et leurs causes.
blender --background --python inventaire.py -- <fichier .blend> <visibles.npz> <sortie.json>"""
import sys, os, json
sys.dont_write_bytecode = True
S = os.environ["SF"]; sys.path.insert(0, S)
import bpy
import numpy as np
import msfs, articulation_fus as AF
B, VISI, SORTIE = sys.argv[sys.argv.index("--") + 1:][:3]
msfs.active(); bpy.ops.wm.open_mainfile(filepath=B)
z = np.load(VISI); print("signature du cache :", z["signature"])


def lis(col, prop, k, t=np.float32):
    a = np.zeros(len(col) * k, t); col.foreach_get(prop, a); return a.reshape(-1, k) if k > 1 else a


O = [o for o in bpy.data.objects if o.type == "MESH" and len(o.data.polygons)]
N_ = [o for o in O if not o.name.startswith("KARMAN_CARENAGE_FERMETURE_")]
import exportation as X
co = {o.name: (lis(o.data.vertices, "co", 3) @ np.array(X.A_)[:3, :3]) / X.IN ** 2 for o in O}
sign = "f2_%d_%.3f" % (sum(len(o.data.polygons) for o in N_), sum(float(co[o.name].astype(float).sum()) for o in N_)); print("signature du fichier :", sign, "identique" if sign == str(z["signature"]) else "DIFFERENTE")
R = {}
for o in O:
    me = o.data; me.calc_loop_triangles(); t = lis(me.loop_triangles, "loops", 3, np.int32); pol = lis(me.loop_triangles, "polygon_index", 1, np.int32); v = z[o.name] if o.name in z.files else None; P = co[o.name]
    vi = lis(me.loops, "vertex_index", 1, np.int32); n = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", n); n = np.round(n.reshape(-1, 3), 4); u = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", u); u = np.round(u.reshape(-1, 2) * 1e6).astype(np.int64)
    pos = np.round(lis(me.vertices, "co", 3)[vi] * 1e6).astype(np.int64); n = np.round(n * 1e4).astype(np.int64); U = lambda *L: len(np.unique(np.concatenate(L, 1), axis=0))
    d = {k: (o[k] if isinstance(o[k], (str, int, float)) else list(o[k])) for k in o.keys() if not k.startswith(("msfs", "_"))}
    R[o.name] = dict(props=d, noeud=AF.PORTEUR.get(o["os"]), etire=o["os"] in AF.ETIRES, tri=len(t), faces=len(me.polygons), vus=None if v is None else int(v[pol].sum()) if len(v) == len(me.polygons) else -1, lo=P.min(0).round(3).tolist(), hi=P.max(0).round(3).tolist(), mat=[m.name for m in me.materials], pos=U(pos), posn=U(pos, n), posu=U(pos, u), som=U(pos, n, u), champ="custom_normal" in me.attributes, couleurs=[a.name for a in me.color_attributes], sorte=int((lis(me.attributes["sorte"].data, "value", 1, np.int32) == 1).sum()) if "sorte" in me.attributes else 0)
json.dump(dict(pieces=R, noeuds={n: dict(cle=d["cle"], parent=d["parent"], groupe=d["groupe"], origine=np.asarray(d["origine"]).tolist()) for n, d in AF.NOEUDS.items()}, etires={g: dict(parent=d["parent"], cle=d["cle"]) for g, d in AF.ETIRES.items()}, porteur={str(k): v for k, v in AF.PORTEUR.items()}, scene={k: SC for k, SC in bpy.context.scene.items() if isinstance(SC, (int, float, str))}), open(SORTIE, "w", encoding="utf-8"), indent=0)
print("pieces :", len(R), "triangles", sum(r["tri"] for r in R.values()), "vus", sum(r["vus"] or 0 for r in R.values()), "sommets", sum(r["som"] for r in R.values()))
