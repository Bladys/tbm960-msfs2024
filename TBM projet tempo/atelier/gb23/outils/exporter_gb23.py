# -*- coding: utf-8 -*-
"""L'exporteur commun, avec un allègement qui ne sort pas de la forme d'origine : mêmes arguments que commun/exporter.py, qui est exécuté tel quel.

Pourquoi : l'outil de Blender place le sommet qui résulte d'une fusion là où l'erreur est la plus faible ; sur une tôle à bord libre ce point part parfois loin de la pièce (mesuré sur l'essai :
pointes de 53 mm au capot au niveau 2, de 151 mm au châssis au niveau 3). Ici, après l'allègement, tout sommet à plus de TOLERANCE de la surface d'origine y est ramené."""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); CO = os.path.normpath(os.path.join(ICI, "..", "..", "commun")); sys.path.insert(0, CO); sys.dont_write_bytecode = True
import chemin, file_attente, bpy
import numpy as np
import niveaux as NV, exportation as X
from mathutils.bvhtree import BVHTree

IN = .0254; TOLERANCE = .06 * IN; BILAN = dict(ramenes=0, pire=0.0, pieces={})


def simplifie(o, part, angle=None, coutures=False):
    """allègement habituel, puis retour des sommets sortis de la forme ; les bords libres d'origine attirent les sommets de bord"""
    if part >= 1 or not len(o.data.polygons): return
    angle = angle or NV.ANGLE
    if coutures: NV.separe_coutures(o.data)
    me = o.data; co = NV.lis(me.vertices, "co", 3).astype(float); T = NV.lis(me.loops, "vertex_index", 1, np.int32)[NV.tris(me)]; arbre = BVHTree.FromPolygons(co.tolist(), T.tolist())
    d = o.modifiers.new("d", "DECIMATE"); d.decimate_type = "COLLAPSE"; d.ratio = part; d.use_collapse_triangulate = True; NV.applique(o); me = o.data
    c = NV.lis(me.vertices, "co", 3).astype(float); n = 0; pire = 0.0
    for i, p in enumerate(c):
        q, _, _, e = arbre.find_nearest(p.tolist())
        if q is not None and e > TOLERANCE: c[i] = q; n += 1; pire = max(pire, e)
    if n:
        me.vertices.foreach_set("co", c.astype(np.float32).ravel()); me.update(); BILAN["ramenes"] += n; BILAN["pire"] = max(BILAN["pire"], pire); k = o.name.replace("t_", "", 1); BILAN["pieces"][k] = max(BILAN["pieces"].get(k, 0.0), pire)
        me.validate(clean_customdata=False)
    NV.adoucit(me, angle); w = o.modifiers.new("w", "WEIGHTED_NORMAL"); w.keep_sharp = True; NV.applique(o)


X.simplifie = simplifie; NV.simplifie = simplifie
f = os.path.join(CO, "exporter.py"); g = {"__name__": "__main__", "__file__": f, "__builtins__": __builtins__}
exec(compile(open(f, encoding="utf-8").read(), f, "exec"), g)
print("sommets ramenés sur la forme : %d, écart le plus grand %.1f mm ; %s" % (BILAN["ramenes"], BILAN["pire"] * 1000, ", ".join("%s %.0f" % (k, v * 1000) for k, v in sorted(BILAN["pieces"].items(), key=lambda kv: -kv[1])[:12])), flush=True)
