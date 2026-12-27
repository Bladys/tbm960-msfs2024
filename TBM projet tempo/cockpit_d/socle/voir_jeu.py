# -*- coding: utf-8 -*-
"""voir_jeu.py : relit les glTF exportes (le vrai fichier du jeu, pas la scene de travail) et rend des vues : preuve de bout en bout (textures droites, normales, places).

blender -b --factory-startup -t 4 --python voir_jeu.py -- [niveaux=0,1,2,3,4] [vues=oeil] [lumiere=jour] [ech=48]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import *
import rendu as RE, matieres as MA, assemble as AS
MODEL = os.path.join(ICI, "jeu", "model"); TEX = os.path.join(ICI, "jeu", "texture")


def charge(q, tex=TEX):
    f = os.path.join(MODEL, "TBM960_COCKPIT_LOD%d.gltf" % q); j = json.load(open(f, encoding="utf-8")); j.pop("animations", None); j["buffers"][0]["uri"] = os.path.basename(f)[:-5] + ".bin"; t = os.path.join(MODEL, "_voir.gltf"); json.dump(j, open(t, "w", encoding="utf-8"))
    try: bpy.ops.import_scene.gltf(filepath=t, merge_vertices=False)
    finally: os.remove(t)
    for m in bpy.data.materials:
        n = m.name.split(".")[0]; b = n.split("__")[0]; e = next((x.get("extensions", {}).get("ASOBO_material_detail_map") for x in j["materials"] if x["name"] == n), None)
        if n.startswith("CKP_") and n not in COMMUNES and os.path.exists(os.path.join(tex, b + "_NORM.png")): MA.texturee(m.name, tex, (n.split("__")[1], e["UVScale"]) if e else None) if m.name == n else None
        elif n.startswith("TBM960_ECRAN"): MA.ecran(m)
    for o in bpy.data.objects: o.hide_render = o.name.endswith("_COLLISION") or "OCCULTEUR" in o.name or "_LUM" in o.name
    print("niveau %d : %d objets, %d triangles" % (q, len(bpy.data.objects), sum(tris(o) for o in bpy.data.objects if o.type == "MESH")), flush=True)


if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; opt = dict(x.split("=", 1) for x in a if "=" in x)
    for q in opt.get("niveaux", "0").split(","):
        vide(); charge(int(q)); RE.prepare(opt.get("lumiere", "studio"), int(opt.get("ech", 48)))
        for v in opt.get("vues", "oeil").split(","): AS.VUES[v](os.path.join(ICI, "images", "jeu_lod%s_%s.png" % (q, v)))
