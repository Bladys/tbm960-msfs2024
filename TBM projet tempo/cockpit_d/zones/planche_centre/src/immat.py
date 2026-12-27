# -*- coding: utf-8 -*-
"""immat.py : passe courte, sans cuisson. Dans les deux .blend livres : refait les gravures (plus de numero grave) et pose le film CEN_006_IMMAT ou le jeu ecrit l'immatriculation. Compare chaque objet avant et apres, tire les images d'essai, repasse le controle du socle.
Dans Blender : blender -b --factory-startup -t 4 --python immat.py"""
import hashlib, json, sys, time, traceback
sys.dont_write_bytecode = True
Z = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/"; S = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"; V = Z + "travail/livraison_2512_0906/"
for q in (S, Z + "src"):
    if q not in sys.path: sys.path.insert(0, q)
import bpy, numpy as np
import construit as CT, atelier as A, matieres as MA, rendu as RE, gravures as GR, textes as TX, bandeau as BA, controle as CO
T0 = time.time(); dit = lambda *a: print("%4.0f s" % (time.time() - T0), *a, flush=True)


def empreinte():
    R = {}
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        me = o.data; n, l = len(me.vertices), len(me.loops); c, u, k, w = np.zeros(n * 3, np.float32), np.zeros(l * 2, np.float32), np.zeros(l * 3, np.float32), np.zeros(l, np.int32); me.vertices.foreach_get("co", c); me.loops.foreach_get("vertex_index", w); me.corner_normals.foreach_get("vector", k)
        if me.uv_layers: me.uv_layers[0].data.foreach_get("uv", u)
        h = lambda x: hashlib.md5(x.tobytes()).hexdigest()[:10]; R[o.name] = (h(c) + h(w), h(np.round(k, 4)), h(u), str([m.name for m in me.materials]), h(np.round(np.array(o.matrix_world, float), 6)), str(sorted((a, str(o[a])[:60]) for a in o.keys() if not a.startswith("_"))))
    return R


def film():
    o = bpy.data.objects.get("CEN_006_IMMAT")
    if o: bpy.data.objects.remove(o)
    o = A.objet(BA.immat(), "CEN_006_IMMAT", CT.B.M(BA.IMMAT[0], BA.IMMAT[1], BA.HI + BA.IMMAT_N), "BAS"); m = o.data.materials[0]; m.use_nodes = True; m.diffuse_color = (1, 1, 1, 0); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (1, 1, 1, 1); b.inputs["Roughness"].default_value = .10; b.inputs["Alpha"].default_value = 0      # vide : c'est le jeu qui ecrit
    return o


def change(nom):
    bpy.ops.wm.open_mainfile(filepath=V + nom, load_ui=False); a = empreinte(); g = TX.lot(CT.E, CT.B, CT.HS); g.ecrit(); g.pose(); film(); A.finalise("planche_centre", [o for o in A.coll("BAS").objects if o.type == "MESH" and (o.name.endswith(("_GRAV", "_GRAVURES")) or o.name == "CEN_006_IMMAT")]); bpy.data.orphans_purge(do_recursive=True); b = empreinte()
    dit(nom, "nouveaux :", sorted(set(b) - set(a)), "disparus :", sorted(set(a) - set(b))); mots = ("forme", "normales", "coordonnees", "matieres", "place", "etiquettes")
    for k, m in enumerate(mots): D = sorted(n for n in a if n in b and a[n][k] != b[n][k]); print("   %s changees : %d %s" % (m, len(D), D[:6]))
    o = bpy.data.objects["CEN_006_IMMAT"]; P = np.array([[*(np.linalg.inv(CT.B.M(BA.IMMAT[0], BA.IMMAT[1], BA.HI)) @ np.r_[__import__("repere").blender_vers_h(np.array(o.matrix_world @ v.co)), 1])[:3]] for v in o.data.vertices]); print("   film :", len(o.data.polygons), "face,", "coins en mm sur la face de la plaque", P.round(3).tolist(), "uv", [tuple(round(x, 3) for x in l.uv) for l in o.data.uv_layers[0].data], [m.name for m in o.data.materials]); A.sauve(Z + "sortie/" + nom)


def image(f, numero=None):
    CT.montre(False); MA.habille(); MA.texturee("CKP_PLANCHE_A", Z + "sortie/texture"); m = bpy.data.materials.get("TBM960_IMMAT_POSTE")
    if m and numero:
        nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); t = next((n for n in nt.nodes if n.type == "TEX_IMAGE"), None) or nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(numero, check_existing=True); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    RE.prepare("studio", 48, (1280, 480)); RE.vise(CT.B.p(BA.IMMAT[0] - 14, BA.IMMAT[1] - 2), f, 210, 4, 10, 40, CT.B); dit("image", f)


try:
    change("planche_centre_haut.blend"); change("planche_centre_bas.blend"); dit("depose")
    try: X = CO.tout("planche_centre"); print("objets avec le mot :", [n for n in X["matieres"]])
    except Exception: traceback.print_exc()
    for n in ("FHAHF", "DEABC123"): image(Z + "travail/images/plaque_%s.png" % n, Z + "travail/immat/%s.png" % n)
    g = GR.Lot("planche_centre"); bpy.ops.wm.open_mainfile(filepath=V + "planche_centre_bas.blend", load_ui=False); j = json.load(open(V + "gravures.json", encoding="utf-8")); g.L, g.C = j["gravures"], j["cellules"]; g.pose(Z + "travail/atlas_avant"); image(Z + "travail/images/plaque_avant.png")
except Exception: traceback.print_exc()
dit("fini")
