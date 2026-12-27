# -*- coding: utf-8 -*-
"""Construit le fichier maitre du fuselage du TBM 960 (toutes les pieces dans l'etat FERME : portes et trappes fermees, escaliers releves, gouvernes au neutre).
blender --background --python construire_fus.py -- <dossier de travail> [brut] [modules=peau,coffre,...] [nom=fus0.blend]
brut : pas de rangement des UV ; matieres d'apercu, pour les controles de forme.
module=<nom> dans=<dossier> : construit un seul module et le range dans <dossier> (mod_<nom>.blend et .json) ; plusieurs peuvent tourner ensemble.
pieces=<dossier> : reprend les modules ainsi ranges au lieu de les reconstruire.
vues=<vues.npz> : retire, avant de ranger les planches, les faces que personne ne peut voir (calcul de refonte/outils/faces_vues.py) ; la scene porte alors faces_vues = 1."""
import sys, os, math, json, time, importlib
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import file_attente                                                             # cinq programmes a la fois, selon la memoire libre
import bpy, bmesh
import numpy as np
from geo import *
import mouvement_fus as K
import atlas as AT
import jeux_fus as JF
from finitions import F

ARGS = sys.argv[sys.argv.index("--") + 1:]; SORTIE = ARGS[0]; BRUT = "brut" in ARGS[1:]; OPT = dict(a.split("=", 1) for a in ARGS[1:] if "=" in a); T0 = time.time()
ATLAS = tuple((l, j["mat"][7:], j["cote"]) for l, j in JF.JEUX.items()); TOUS = K.MODULES; MODULES = OPT["modules"].split(",") if "modules" in OPT else TOUS; SEUL = OPT.get("module"); RANGES = OPT.get("pieces"); MODULES = [SEUL] if SEUL else MODULES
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
    p = d["p"]; o = p if hasattr(p, "data") else objet(p, d["nom"], angle=getattr(p, "angle", 35.0)); assert d["os_"] in K.GROUPES, (d["nom"], d["os_"]); assert d["nom"] not in {x.name for x in PIECES}, "nom en double " + d["nom"]
    if d.get("rangement"): o["rangement"] = d["rangement"]                          # planche rangee d'apres la vraie forme des ilots (atlas.py)
    o.name = d["nom"]; o.data.name = d["nom"]
    for c in list(o.users_collection):
        c.objects.unlink(o)
    collection("FUSELAGE").objects.link(o); inconnues = [m.name for m in o.data.materials if m.name not in F]; assert not inconnues, (d["nom"], "finitions inconnues", inconnues)
    o["groupe"] = "FUSELAGE"; o["os"] = d["os_"]; o["libelle"] = d["libelle"]; o["ref"] = str(d.get("ref", "")); o["repere"] = "helice"; o["eclate"] = [float(x) for x in d.get("eclate", (0, 0, 0))]; o["atlas"] = d.get("atlas", "D"); o["densite"] = float(d.get("densite", 1.0)); o["coupe"] = int(d.get("coupe", 0)); o["module"] = module
    o["niv"] = int(d.get("niv", 0))                                            # dernier niveau de detail ou la piece existe encore : 0 = automatique, 1 = le plus fin seulement, 5 = tous
    for k in ("detail", "jumeau", "dedans"):                                       # detail : grain fin (jeux_fus.DETAILS) ; jumeau : piece identique deja depliee, dont celle-ci reprend les UV ; dedans : a ranger avec la cabine
        if d.get(k): o[k] = d[k]
    assert not d.get("detail") or (o["atlas"] in JF.JEUX and d["detail"] in JF.DETAILS), (d["nom"], "detail inconnu", d.get("detail")); assert o["atlas"] in JF.JEUX or o["atlas"] in JF.SANS_CARTE, (d["nom"], "planche inconnue", o["atlas"])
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
        o = par[nom]; assert o.name == nom, (m, nom, o.name); collection("FUSELAGE").objects.link(o); PIECES.append(o); o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
        for s in o.material_slots:
            b = s.material.name
            if b[-4:-3] == "." and b[:-4] in bpy.data.materials: s.material = bpy.data.materials[b[:-4]]
    return n, d


for m in MODULES:
    if RANGES:
        t = time.time(); n, d = reprend(m); LIGNES += d["lignes"]; FEUX += d["feux"]; DECORS += d["decors"]; print("module %-10s %3d objets %7d triangles  repris en %.1f s" % (m, len(d["ordre"]), n, time.time() - t), flush=True); continue
    if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pieces_fus_%s.py" % m)):
        print("module absent :", m); continue
    prete = []
    if SEUL and OPT.get("avec"):                                               # avec=NOM@fichier.blend : piece voisine presente pendant la construction (la peau sous les vis du coffre), puis retiree
        nom_, f_ = OPT["avec"].split("@")
        with bpy.data.libraries.load(f_, link=False) as (src, dst): dst.objects = [nom_]
        prete = [o for o in dst.objects if o]; assert prete, OPT["avec"]
        for o in prete: SC.collection.objects.link(o)
        bpy.context.view_layer.update()
    t = time.time(); mod = importlib.import_module("pieces_fus_" + m); L = mod.pieces(); n = 0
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
    for x in [x for x in bpy.data.objects if x not in PIECES]: bpy.data.objects.remove(x)          # pieces retirees par branche6 : leur nom genait le module qui les remplace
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
    collection("FUSELAGE").objects.link(q)
    for k in ("groupe", "os", "repere", "eclate"):
        q[k] = o[k]
    q["atlas"] = "E"; q["niv"] = 1                                             # les etiquettes ont leur propre planche, tiree directement des dessins, avec transparence
    q["libelle"] = d.get("libelle", "Étiquette"); q["ref"] = d.get("ref", ""); q["densite"] = 1.0; q["coupe"] = 0; q["module"] = d["module"]; q["decor"] = d["nom"]; PIECES.append(q)


def matieres_apercu():
    """Matieres simples d'apres finitions.py, pour les rendus de controle."""
    for m in bpy.data.materials:
        m.use_nodes = True; b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if b is None:
            continue
        if m.name in F:
            c, r, me = F[m.name][:3]; b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = me
            if m.name in ("vitre", "vitre_cabine", "verre_feu"): b.inputs["Base Color"].default_value = (.03, .035, .04, 1); b.inputs["Roughness"].default_value = .02; b.inputs["Alpha"].default_value = .16; m.surface_render_method = "BLENDED"
            if m.name in ("diode_blanche", "eclairage"): b.inputs["Emission Color"].default_value = (1, .96, .88, 1); b.inputs["Emission Strength"].default_value = 1.5
        elif m.name.startswith("decor_"):
            f = os.path.join(SORTIE, "decors", m.name[6:] + ".png"); f = f if os.path.exists(f) else os.path.join(os.path.dirname(os.path.abspath(__file__)), "decors", m.name[6:] + ".png")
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
    if OPT.get("vues"):                                                          # faces jamais vues : retirees une fois les normales posees sur la piece entiere, pour que rien ne change au bord des trous
        Z = np.load(OPT["vues"]); SI = json.loads(str(Z["signature"])); ote = [0, 0]; vides = []
        for o in PIECES:
            if "decor" in o or o.name not in SI: assert "decor" in o, (o.name, "absente du calcul des faces vues : le relancer"); continue
            me = o.data; g = Z[o.name] > 0; c = np.empty(3 * len(me.vertices), np.float32); me.vertices.foreach_get("co", c); assert len(me.polygons) == SI[o.name][0] and abs(float(c.astype(float).sum()) - SI[o.name][1]) < 1e-3 * max(1, len(c) ** .5), (o.name, "a change depuis le calcul des faces vues : le relancer")
            ote[0] += len(g); ote[1] += int((~g).sum())
            if o["atlas"] in "ABFQD" and (Z[o.name] > 1).any():                        # sur les planches de peinture, le dos des toles et ce qu'on ne devine que par une fente reste en place mais prend dix fois moins de pixels
                q = me.attributes.new("place", "FLOAT", "FACE"); q.data.foreach_set("value", np.where(Z[o.name] > 1, .3, 1).astype(np.float32))
            if g.all(): continue
            if o.name.startswith(("KARMAN_CARENAGE_NERVURE_", "KARMAN_CARENAGE_RAIDISSEURS_")): o["densite"] = .02; continue      # sert de patron a fermeture_karman.py, puis l'export la retire : une place infime sur la planche
            if not g.any(): vides.append(o); continue
            tot = np.empty(len(g), np.int32); me.polygons.foreach_get("loop_total", tot); n = np.empty(3 * len(me.loops), np.float32); me.corner_normals.foreach_get("vector", n); n = n.reshape(-1, 3)[np.repeat(g, tot)]
            bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.flatnonzero(~g)], context="FACES"); bm.to_mesh(me); bm.free(); assert len(me.loops) == len(n), o.name; me.normals_split_custom_set(n.tolist()); me.update()
        for o in vides: PIECES.remove(o); bpy.data.objects.remove(o)
        SC["faces_vues"] = 1; print("faces jamais vues retirees : %d sur %d ; pieces entierement cachees : %d" % (ote[1], ote[0], len(vides)), flush=True)
    for o in PIECES:                                                             # le ventre se voit de loin ou accroupi : un peu moins de pixels, pour en donner aux flancs
        if o.name in ("PEAU_AV_V", "PEAU_MI_V", "PEAU_AR_V") and o["densite"] == 1.0: o["densite"] = .75
    for lettre, nom, taille in ATLAS:
        lots = [(o, None) for o in PIECES if o["atlas"] == lettre and len(o.data.polygons) and not o.get("jumeau")]
        if lots and JF.JEUX[lettre].get("fige"):                                     # planche gardee telle quelle : UV relevees une fois pour toutes, controlees sommet par sommet
            Z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), JF.JEUX[lettre]["fige"])); SC["ppi_" + lettre] = float(Z["ppi"])
            for o, _ in lots:
                c = np.empty(3 * len(o.data.vertices), np.float32); o.data.vertices.foreach_get("co", c); assert o.name in Z and len(c) == len(Z["co|" + o.name]) and np.abs(c - Z["co|" + o.name]).max() < 2e-5, (o.name, "a change : sa planche est figee"); o.data.uv_layers["UVMap"].data.foreach_set("uv", Z[o.name])
            print("atlas %-12s fige, %d pieces" % (nom, len(lots)), flush=True)
        elif lots:
            cote = taille; SC["ppi_" + lettre] = AT.range_atlas(nom, lots, 0, 0, cote, taille, marge_px=4, bavard=10, mini=JF.JEUX[lettre]["mini"])      # trois pixels en travers au moins
    for o in [x for x in PIECES if x.get("jumeau")]:                                # piece jumelle : memes UV que son modele, sans place de plus sur la planche
        a = bpy.data.objects[o["jumeau"]]; assert len(a.data.loops) == len(o.data.loops) and a["atlas"] == o["atlas"], (o.name, "pas la jumelle de", a.name)
        v = [np.empty(len(q.data.loops), np.int32) for q in (a, o)]
        for q, w in zip((a, o), v): q.data.loops.foreach_get("vertex_index", w)
        assert (v[0] == v[1]).all(), (o.name, "faces dans un autre ordre que", a.name); u = np.empty(2 * len(a.data.loops), np.float32); a.data.uv_layers["UVMap"].data.foreach_get("uv", u); o.data.uv_layers["UVMap"].data.foreach_set("uv", u); o.data.update()
    SC["decors"] = json.dumps([dict(nom=d["nom"], rug=d.get("rug", .34), met=d.get("met", 0.0)) for d in DECORS if bpy.data.objects.get("ETIQUETTE_" + d["nom"].upper())])
SC["lignes"] = json.dumps(LIGNES); SC["feux"] = json.dumps(FEUX); SC.unit_settings.system = "METRIC"; SC.unit_settings.length_unit = "MILLIMETERS"; SC["source"] = "Fuselage du TBM 960"; os.makedirs(SORTIE, exist_ok=True); 
if not BRUT:                                                                   # lus par peindre_fus.py et exporter_fus.py
    for n_ in ("lignes", "feux"): open(os.path.join(SORTIE, n_ + ".json"), "w", encoding="utf-8").write(SC[n_])
bpy.context.preferences.filepaths.save_version = 0
f = os.path.join(SORTIE, OPT.get("nom", "fus0.blend" if BRUT else "fus1.blend")); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print("enregistre", f, "en %.1f s" % (time.time() - T0))
