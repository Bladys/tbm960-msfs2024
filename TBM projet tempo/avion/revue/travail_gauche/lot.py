# -*- coding: utf-8 -*-
"""Plusieurs vues en un seul lancement. blender --background --python lot.py -- <projet> <dossier> - <largeur> <ech> lot=<fichier json> [livree=...]
json : liste de dict(nom, centre, dir, large, ratio, focale, soleil, sol, etat, quoi, force)"""
import sys, os, json
sys.dont_write_bytecode = True
SRC = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/rendre_avion.py"
t = open(SRC, encoding="utf-8").read(); t = t[:t.index("OUVERT = dict(")]
exec(compile(t, SRC, "exec"), globals())
CHOIX = None
import numpy as np
_IM = {}


def image_de(mt, suf):
    """image dont le nom finit par _ALBD / _COMP / _NORM dans le materiau."""
    if not mt or not mt.use_nodes: return None
    for n in mt.node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image and suf in os.path.basename(bpy.path.abspath(n.image.filepath).replace("\\", "/")): return n.image
    for n in mt.node_tree.nodes:
        if n.type == "GROUP" and n.node_tree:
            for k in n.node_tree.nodes:
                if k.type == "TEX_IMAGE" and k.image and suf in os.path.basename(k.image.filepath): return k.image
    return None


def lit(im, u, v):
    if im is None: return "-"
    if im.name not in _IM: _IM[im.name] = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], im.channels)
    A_ = _IM[im.name]; y = int(np.clip((v % 1) * A_.shape[0], 0, A_.shape[0] - 1)); x = int(np.clip((u % 1) * A_.shape[1], 0, A_.shape[1] - 1)); q = A_[y, x]; return "(%s)" % " ".join("%.0f" % (c * 255) for c in q[:3])


def sonde(v):
    pose(v.get("etat", {})); c = VB @ Vector(v["centre"]) * IN; z = (VB @ Vector(v["dir"])).normalized(); x = Vector((0, 0, 1)).cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x); fo = v.get("focale", 70)
    M = Matrix.Translation(c + z * v["large"] * IN * fo / 36) @ Matrix((x, y, z)).transposed().to_4x4(); dg = bpy.context.evaluated_depsgraph_get(); W_ = v.get("px", 1600); H_ = int(W_ * v.get("ratio", .7)); print("VUE", v["nom"], flush=True)
    from mathutils.interpolate import poly_3d_calc
    for px, py in (map(float, q.split(":")) for q in v["quoi"].split(",")):
        d = Vector(((px + .5) / W_ - .5, (.5 * H_ - py - .5) / W_, -fo / 36)); r = (M.to_3x3() @ d).normalized(); o0 = M.translation.copy(); S_ = []
        for _ in range(v.get("n", 2)):
            ok, q, no, i, ob, mw = SC.ray_cast(dg, o0, r)
            if not ok: break
            m_ = ob.evaluated_get(dg).data; p = m_.polygons[i]; mt = ob.material_slots[p.material_index].material if ob.material_slots else None; h = VB.transposed() @ q / IN; ql = mw.inverted() @ q; w = poly_3d_calc([m_.vertices[k].co for k in p.vertices], ql); uv = m_.uv_layers.active
            s = ""
            if uv: uu = sum((uv.data[l].uv * a for l, a in zip(p.loop_indices, w)), Vector((0, 0))); s = " uv %.4f %.4f albd %s comp %s norm %s" % (uu.x, uu.y, lit(image_de(mt, "_ALBD"), uu.x, uu.y), lit(image_de(mt, "_COMP"), uu.x, uu.y), lit(image_de(mt, "_NORM"), uu.x, uu.y))
            nv = VB.transposed() @ no; S_.append("%s [%s] x %.2f y %.2f a %.2f n(%.2f %.2f %.2f)%s%s" % (ob.name, mt.name if mt else "-", h.x, h.y, h.z, nv.x, nv.y, nv.z, " DOS" if no.dot(r) > 0 else "", s)); o0 = q + r * 1e-5
        print("QUOI %d,%d : %s" % (px, py, "\n      | ".join(S_) or "rien"), flush=True)


for v in json.load(open(Q["lot"], encoding="utf-8")):
    if v.get("quoi"):
        try: sonde(v)
        except Exception as e: print("QUOI erreur", repr(e), flush=True)
        continue
    if os.path.exists(os.path.join(SORTIE, v["nom"] + ".png")) and not v.get("refaire"): continue
    LARGEUR = v.get("px", int(A[3]) if len(A) > 3 else 1600)
    vue(v["nom"], v["centre"], v["dir"], v["large"], focale=v.get("focale", 70), ratio=v.get("ratio", .7), soleil=v.get("soleil", (.75, .60, .45)), force=v.get("force", 1.0), avec_sol=v.get("sol", 0) == 1, **v.get("etat", {}))
