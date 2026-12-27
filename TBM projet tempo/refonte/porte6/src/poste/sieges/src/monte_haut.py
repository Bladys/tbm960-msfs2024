# -*- coding: utf-8 -*-
"""monte_haut.py (Blender) : sortie/sieges_haut.blend, collection HAUT : siege gauche en forme haute (cuir et sangles sculptes, pieces dures) ; le siege droit en est le miroir. Option : vue."""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
from monte import *
from haut_noms import PORTE

def fait():
    vide(); import finitions as FI; FI.finitions(); H = np.load(T + "haut.npz"); J = {j["nom"]: j for j in json.load(open(T + "noeuds.json"))}; m = bpy.data.materials.new("cuir:centre"); tot = 0
    for nom, porte in PORTE.items():
        v, f = H[nom + "|v"], H[nom + "|f"]; pv = np.array(J[porte]["pivot"]); W = R.h_vers_blender(vers_H(v)) - R.h_vers_blender(vers_H(pv)); me = bpy.data.meshes.new(porte + "__" + nom.upper()); me.vertices.add(len(W)); me.vertices.foreach_set("co", W.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4, dtype=np.int32)); me.polygons.foreach_set("loop_total", np.full(len(f), 4, np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.materials.append(bpy.data.materials.get("cuir:sangle") or bpy.data.materials.new("cuir:sangle") if nom in ("sangles", "harnais") else m); o = bpy.data.objects.new(me.name, me); coll("HAUT").objects.link(o); o.location = R.h_vers_blender(vers_H(pv)).tolist(); tot += len(f)
    A = np.load(T + "noeuds.npz")
    for n, j in J.items():
        c = 1 if 1 in j["cotes"] else -1; a = maille(A, j, c, "HAUT", nom=nom_cote(j, c) + "__PIECES"); k = [i for i, x in enumerate(j["mats"]) if x.startswith("cuir:")]
        if k:
            import bmesh
            b = bmesh.new(); b.from_mesh(a.data); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in k], context="FACES"); b.to_mesh(a.data); b.free()
        if not len(a.data.polygons): bpy.data.objects.remove(a)
    print("forme haute :", tot, "quadrangles sculptes"); MA.habille(); sauve(os.path.join(dossier("sieges", "sortie"), "sieges_haut.blend"))

if __name__ == "__main__":
    fait(); V = [a for a in arg if a in VUES]
    if V: RE.prepare("studio", int(os.environ.get("ECH", "40")), (int(os.environ.get("PX", "1000")),) * 2)
    for v in V: o, c, ch = VUES[v]; RE._camera(o, c, ch, d_lum=1.0); RE.fait(IM + "%s_%s.png" % (os.environ.get("PRE", "haut"), v))
