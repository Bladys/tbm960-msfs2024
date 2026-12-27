# -*- coding: utf-8 -*-
"""Construit le fichier maitre d'une famille de pieces (variable FAMILLE), toutes les pieces dans l'etat de repos.
blender --background --python construire.py -- <dossier de travail> [brut] [modules=peau,coffre,...] [nom=ens0.blend]
brut : pas de rangement des UV ; matieres d'apercu, pour les controles de forme.
module=<nom> dans=<dossier> : construit un seul module et le range dans <dossier> (mod_<nom>.blend et .json) ; plusieurs peuvent tourner ensemble.
pieces=<dossier> : reprend les modules ainsi ranges au lieu de les reconstruire."""
import sys, os, math, json, time, importlib
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemin, famille as FA
import file_attente                                                             # quelques programmes a la fois, selon la memoire libre
import bpy
import numpy as np
from geo import *
import mouvement as K
import atlas as AT
from finitions import F
F.update(getattr(FA, "FINITIONS", {}))

ARGS = sys.argv[sys.argv.index("--") + 1:]; SORTIE = ARGS[0]; BRUT = "brut" in ARGS[1:]; OPT = dict(a.split("=", 1) for a in ARGS[1:] if "=" in a); T0 = time.time()
ATLAS = FA.ATLAS; COLL = FA.COLLECTION; TOUS = K.MODULES; MODULES = OPT["modules"].split(",") if "modules" in OPT else TOUS; SEUL = OPT.get("module"); RANGES = OPT.get("pieces"); MODULES = [SEUL] if SEUL else MODULES
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
SC = bpy.context.scene; PIECES = []; DECORS = []; LIGNES = []; FEUX = []


def collection(nom):
    c = bpy.data.collections.get(nom)
    if c is None:
        c = bpy.data.collections.new(nom); SC.collection.children.link(c)
    return c


def enregistre(d, module):
    """d : dict(p=Piece ou objet, nom, os_, libelle, ref, eclate=(0,0,0), atlas="T", densite=1.0, coupe=0)"""
    p = d["p"]; o = p if hasattr(p, "data") else objet(p, d["nom"], angle=getattr(p, "angle", 35.0)); assert d["os_"] in K.GROUPES or d["os_"] in K.CHAINES, (d["nom"], d["os_"]); assert d["nom"] not in {x.name for x in PIECES}, "nom en double " + d["nom"]
    o.name = d["nom"]; o.data.name = d["nom"]
    for c in list(o.users_collection):
        c.objects.unlink(o)
    collection(COLL).objects.link(o); inconnues = [m.name for m in o.data.materials if m.name not in F]; assert not inconnues, (d["nom"], "finitions inconnues", inconnues)
    o["groupe"] = COLL; o["os"] = d["os_"]; o["libelle"] = d["libelle"]; o["ref"] = str(d.get("ref", "")); o["repere"] = "helice"; o["eclate"] = [float(x) for x in d.get("eclate", (0, 0, 0))]; o["atlas"] = d.get("atlas", FA.ATLAS[0][0]); o["densite"] = float(d.get("densite", 1.0)); o["coupe"] = int(d.get("coupe", 0)); o["module"] = module
    o["niv"] = int(d.get("niv", 0))                                            # dernier niveau de detail ou la piece existe encore : 0 = automatique, 1 = le plus fin seulement, 5 = tous
    o["cote"] = d.get("cote", ""); assert o["cote"] in ("", "g", "d"), (d["nom"], "cote")      # "" : les deux ailes ; "g" ou "d" : une seule (toujours decrite a la place de l'aile gauche)
    for k in ("ouvert", "creux"):
        if d.get(k): o[k] = 1
    PIECES.append(o); return o


def simple(x):
    """valeurs numpy -> json"""
    return x.tolist() if hasattr(x, "tolist") else list(x)


def reprend(m):
    """remet dans la scene les pieces d'un module deja construit ; rend le nombre de triangles et ses listes."""
    with bpy.data.libraries.load(os.path.join(RANGES, "mod_%s.blend" % m), link=False) as (src, dst): dst.objects = [n for n in src.objects]
    d = json.load(open(os.path.join(RANGES, "mod_%s.json" % m), encoding="utf-8")); par = {o.name: o for o in dst.objects if o}; n = 0
    for nom in d["ordre"]:
        o = par[nom]; assert o.name == nom, (m, nom, o.name); collection(COLL).objects.link(o); PIECES.append(o); o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
        for s in o.material_slots:
            b = s.material.name
            if b[-4:-3] == "." and b[:-4] in bpy.data.materials: s.material = bpy.data.materials[b[:-4]]
    return n, d


for m in MODULES:
    if RANGES:
        t = time.time(); n, d = reprend(m); LIGNES += d["lignes"]; FEUX += d["feux"]; DECORS += d["decors"]; print("module %-10s %3d objets %7d triangles  repris en %.1f s" % (m, len(d["ordre"]), n, time.time() - t), flush=True); continue
    if not os.path.exists(os.path.join(chemin.DOSSIER, "pieces_%s_%s.py" % (FA.NOM, m))):
        print("module absent :", m); continue
    prete = []
    if SEUL and OPT.get("avec"):                                               # avec=NOM@fichier.blend : piece voisine presente pendant la construction (la peau sous les vis du coffre), puis retiree
        nom_, f_ = OPT["avec"].split("@")
        with bpy.data.libraries.load(f_, link=False) as (src, dst): dst.objects = [nom_]
        prete = [o for o in dst.objects if o]; assert prete, OPT["avec"]
        for o in prete: SC.collection.objects.link(o)
        bpy.context.view_layer.update()
    t = time.time(); mod = importlib.import_module("pieces_%s_%s" % (FA.NOM, m)); L = mod.pieces(); n = 0
    for o in prete: bpy.data.objects.remove(o)
    for d in L:
        o = enregistre(d, m); o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
    for cle, L_ in (("LIGNES", LIGNES), ("FEUX", FEUX)):                          # ce qui sera peint, et les sources de lumiere
        v = getattr(mod, cle, []); v = ([] if BRUT and "lignes" not in ARGS and not SEUL else v()) if callable(v) else v; n_ = len(v)
        for d in v:
            q = dict(d, module=m)
            if cle == "LIGNES": q["P"] = [[round(float(c), 3) for c in p] for p in d["P"]]; assert d["genre"] in ("joint", "rivets") and len(q["P"]) >= 2 and all(len(p) == 3 for p in q["P"]), (m, cle, str(d)[:120])
            else: q["p"] = [float(c) for c in d["p"]]; q["dir"] = [float(c) for c in d["dir"]]; assert d["nom"] and d["genre"], (m, cle)
            L_.append(q)
        if n_: print("  %d %s" % (n_, "lignes a peindre" if cle == "LIGNES" else "feux"))
    DECORS += [dict(d, module=m) for d in getattr(mod, "DECORS", [])]; print("module %-10s %3d objets %7d triangles  %.1f s" % (m, len(L), n, time.time() - t), flush=True)

if SEUL:                                                                       # module isole : on range et on s'arrete
    os.makedirs(OPT["dans"], exist_ok=True); f = os.path.join(OPT["dans"], "mod_%s" % SEUL); json.dump(dict(ordre=[o.name for o in PIECES], decors=DECORS, lignes=LIGNES, feux=FEUX), open(f + ".json", "w", encoding="utf-8"), default=simple)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f + ".blend", compress=True); print("range", f, "en %.1f s" % (time.time() - T0), flush=True); sys.stdout.flush(); import atexit; atexit._run_exitfuncs(); os._exit(0)
# ------------------------------------------------------------------ plaques et etiquettes : objets a part, avec la meme articulation que leur piece porteuse
from formes import repere
for d in DECORS:
    o = bpy.data.objects.get(d["sur"])
    if o is None:
        print("decor sans piece porteuse :", d["nom"], d["sur"]); continue
    q = AT.pose_decor(o, d, repere(d["o"], d["n"], d["x"])); q.name = "ETIQUETTE_" + d["nom"].upper(); q.data.name = q.name
    for c in list(q.users_collection):
        c.objects.unlink(q)
    collection(COLL).objects.link(q)
    for k in ("groupe", "os", "repere", "eclate"):
        q[k] = o[k]
    if d.get("os"): q["os"] = d["os"]                                              # etiquette d'un groupe a elle : page d'ecran que l'on montre ou cache
    q["atlas"] = "E"; q["niv"] = 1                                             # les etiquettes ont leur propre planche, tiree directement des dessins, avec transparence
    q["libelle"] = d.get("libelle", "Étiquette"); q["ref"] = d.get("ref", ""); q["densite"] = 1.0; q["coupe"] = 0; q["module"] = d["module"]; q["decor"] = d.get("image", d["nom"]); q["cote"] = o.get("cote", ""); PIECES.append(q)


IMAGES = {d["nom"]: d["image"] for d in DECORS if d.get("image")}              # une meme image peut servir a plusieurs etiquettes


def verre_mince(m, teinte):
    """Verre mince pour les apercus : on voit au travers, et la face exterieure garde son reflet entier (Fresnel, indice 1,5)."""
    nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); o_, mx, tr, gl, fr, ge, un, mu = (N.new("ShaderNode" + k) for k in ("OutputMaterial", "MixShader", "BsdfTransparent", "BsdfGlossy", "Fresnel", "NewGeometry", "Math", "Math"))
    tr.inputs[0].default_value = (*teinte, 1); gl.inputs[0].default_value = (1, 1, 1, 1); gl.inputs["Roughness"].default_value = .02; fr.inputs[0].default_value = 1.5; un.operation = "SUBTRACT"; un.inputs[0].default_value = 1.0; mu.operation = "MULTIPLY"
    L.new(ge.outputs["Backfacing"], un.inputs[1]); L.new(fr.outputs[0], mu.inputs[0]); L.new(un.outputs[0], mu.inputs[1]); L.new(mu.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o_.inputs[0])


def matieres_apercu():
    """Matieres simples d'apres finitions.py, pour les rendus de controle."""
    for m in bpy.data.materials:
        m.use_nodes = True; b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None:
            continue
        if m.name in F:
            c, r, me = F[m.name][:3]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = me
            if m.name in ("vitre", "vitre_cabine", "verre_feu") or m.name.startswith("glace_"): verre_mince(m, tuple(min(1.0, .82 + .18 * v / max(max(c), 1e-3)) for v in c) if m.name in ("vitre", "verre_feu") else tuple(.25 + .75 * v / max(max(c), 1e-3) for v in c))
            if m.name in ("diode_blanche", "eclairage") or m.name.startswith("lumiere_"): b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = 1.5
        elif m.name.startswith("decor_"):
            n_ = IMAGES.get(m.name[6:], m.name[6:]); f = os.path.join(SORTIE, "decors", n_ + ".png"); f = f if os.path.exists(f) else os.path.join(chemin.DOSSIER, "decors", n_ + ".png")
            if os.path.exists(f):
                t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f); u = m.node_tree.nodes.new("ShaderNodeUVMap"); u.uv_map = "DECOR"; m.node_tree.links.new(u.outputs[0], t.inputs[0]); m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"]); m.node_tree.links.new(t.outputs["Alpha"], b.inputs["Alpha"]); b.inputs["Roughness"].default_value = .35


bilan = {}
for o in PIECES:
    o.data.calc_loop_triangles(); bilan[o["os"]] = bilan.get(o["os"], 0) + len(o.data.loop_triangles)
print("triangles", bilan, "total", sum(bilan.values())); print("plus lourds", sorted(((len(o.data.loop_triangles), o.name) for o in PIECES), reverse=True)[:12])
if BRUT:
    matieres_apercu()
else:
    # ------------------------------------------------------------------ UV : un atlas par famille ; normales ponderees, sauf pour les fonderies qui portent deja les leurs
    for o in PIECES:
        if len(o.data.polygons) and o.get("normales") != "champ" and "decor" not in o:
            AT.normales_ponderees(o)
    for lettre, nom, taille in ATLAS:
        lots = [(o, None) for o in PIECES if o["atlas"] == lettre and len(o.data.polygons)]
        if lots:
            cote = taille; SC["ppi_" + lettre] = AT.range_atlas(nom, lots, 0, 0, cote, taille, marge_px=4, bavard=10, mini=FA.MINI.get(lettre, .12))      # trois pixels en travers au moins
    SC["decors"] = json.dumps([dict(nom=d["nom"], rug=d.get("rug", .34), met=d.get("met", 0.0)) for d in DECORS if bpy.data.objects.get("ETIQUETTE_" + d["nom"].upper())])
SC["lignes"] = json.dumps(LIGNES); SC["feux"] = json.dumps(FEUX); SC.unit_settings.system = "METRIC"; SC.unit_settings.length_unit = "MILLIMETERS"; SC["source"] = FA.TITRE; os.makedirs(SORTIE, exist_ok=True); 
if not BRUT:                                                                   # lus par la peinture et l'export
    for n_ in ("lignes", "feux"): open(os.path.join(SORTIE, n_ + ".json"), "w", encoding="utf-8").write(SC[n_])
    json.dump([dict(nom=d["nom"], image=d.get("image", d["nom"]), sur=d["sur"]) for d in DECORS if bpy.data.objects.get("ETIQUETTE_" + d["nom"].upper())], open(os.path.join(SORTIE, "decors.json"), "w", encoding="utf-8"))
bpy.context.preferences.filepaths.save_version = 0
f = os.path.join(SORTIE, OPT.get("nom", "ens0.blend" if BRUT else "ens1.blend")); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("enregistre", f, "en %.1f s" % (time.time() - T0))
