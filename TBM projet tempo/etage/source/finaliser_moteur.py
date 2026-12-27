# -*- coding: utf-8 -*-
"""Fichier maitre du moteur, de son entourage et du capot : materiaux MSFS 2024, portes articulees, lumieres et camera.
blender --background --python finaliser_moteur.py -- <dossier de travail> <dossier du projet>

Dans le fichier obtenu, l'objet COMMANDES porte les reglages PORTE_GAUCHE, PORTE_DROITE et BOUCHON_HUILE, de 0 (ferme) a 100 (ouvert)."""
import sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
import msfs, presentation as PR, articulations as AR

T, PROJET = sys.argv[-2], sys.argv[-1]
msfs.active()
bpy.ops.wm.open_mainfile(filepath=os.path.join(T, "moteur1.blend"))
SC = bpy.context.scene; M = msfs.materiaux_moteur(os.path.join(PROJET, "texture"))


# ------------------------------------------------------------------ le bouchon d'huile se separe de sa goulotte
def separe(o, fin, nom, libelle):
    """Range dans un nouvel objet les faces qui portent la finition donnee."""
    i = [k for k, m in enumerate(o.data.materials) if m.name == fin]; q = o.copy(); q.data = o.data.copy(); o.users_collection[0].objects.link(q); q.name = nom; q.data.name = nom; q["libelle"] = libelle
    for ob, garde in ((o, False), (q, True)):
        bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.material_index in i) != garde], context="FACES"); bm.to_mesh(ob.data); bm.free(); ob.data.update()
    return q


b = bpy.data.objects["BOUCHON_HUILE"]; b["libelle"] = "Bouchon de remplissage d'huile"; b["os"] = "BOUCHON"; separe(b, "fonte_sombre", "GOULOTTE_HUILE", "Goulotte de remplissage d'huile")["os"] = "FIXE"

# ------------------------------------------------------------------ libelles : le nom d'abord, le sigle entre parentheses
for n, l in dict(REGULATEUR_HELICE="Régulateur d'hélice (PCU) : pas et survitesse, piloté par l'EPECS", REGULATEUR_CARBURANT="Régulateur de carburant (FCU) : avec son alternateur à aimants", CALCULATEUR_EEC="Calculateur du moteur (EEC) : double canal de l'EPECS, derrière la cloison",
                 CARTER_REDUCTEUR="Carter du réducteur : planétaire à deux étages, 1 pour 14,9", PORTE_G="Porte supérieure gauche : deux loquets affleurants, une attache et un évent", PORTE_D="Porte supérieure droite : deux loquets affleurants, une attache et un évent", JONC_ECHAPPEMENT_G="Jonc de la découpe d'échappement gauche", JONC_ECHAPPEMENT_D="Jonc de la découpe d'échappement droite").items():
    bpy.data.objects[n]["libelle"] = l
for o in bpy.data.objects:
    if "naca" in o.get("libelle", ""):
        o["libelle"] = o["libelle"].replace("naca", "NACA")
    if o.get("libelle", "").startswith("Visserie et loquets"):
        o["libelle"] = dict(VIS_PORTE_G="Loquets, attache et évent de la porte gauche", VIS_PORTE_D="Loquets, attache et évent de la porte droite", VIS_CAPOT_INF="Visserie et trappe du capot inférieur").get(o.name, o["libelle"].replace("Visserie et loquets", "Visserie").split(" :")[0])

# ------------------------------------------------------------------ materiaux du jeu
SORTE = {"echappement_int": 2, "levre_interieure": 3, "tole_polie": 4}      # parois a simplifier a part dans les niveaux de detail ; 1 = decor (plaque, etiquette)
for o in [x for x in bpy.data.objects if x.type == "MESH"]:
    me = o.data; fin = [1 if m.name.startswith("decor_") else SORTE.get(m.name, 0) for m in me.materials]; mi = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi)
    me.attributes.new("sorte", "INT", "FACE").data.foreach_set("value", np.array(fin, np.int32)[mi]); us = sorted({p.material_index for p in me.polygons}); o["finitions"] = "|".join(me.materials[k].name for k in us)
    me.materials.clear(); me.materials.append(M[o["atlas"]]); me.polygons.foreach_set("material_index", [0] * len(me.polygons)); me.update()
    for l in [l.name for l in me.uv_layers if l.name != "UVMap"]:
        me.uv_layers.remove(me.uv_layers[l])
    for a in [a.name for a in me.attributes if a.name in ("prim", "ilot")]:
        me.attributes.remove(me.attributes[a])
    msfs.couleur_blanche(me)
for m in list(bpy.data.materials):
    if m.name not in {x.name for x in M.values()}:
        bpy.data.materials.remove(m)

# ------------------------------------------------------------------ articulations, pilotees par l'objet COMMANDES
cmd = bpy.data.objects.new("COMMANDES", None); cmd.empty_display_type = "SPHERE"; cmd.empty_display_size = .06; cmd.location = (0, .9, .75); art = bpy.data.collections.new("ARTICULATIONS"); SC.collection.children.link(art); art.objects.link(cmd)
for n, d in (("PORTE_GAUCHE", "Ouverture de la porte gauche"), ("PORTE_DROITE", "Ouverture de la porte droite"), ("BOUCHON_HUILE", "Dévissage et levée du bouchon d'huile")):
    cmd[n] = 0.0; cmd.id_properties_ui(n).update(min=0.0, max=100.0, soft_min=0.0, soft_max=100.0, description=d)


def pilote(o, voie, i, expr, prop):
    f = o.driver_add(voie, i); v = f.driver.variables.new(); v.name = "v"; v.targets[0].id = cmd; v.targets[0].data_path = '["%s"]' % prop; f.driver.expression = expr


def aide(nom, repos, parent=None, taille=.10):
    h = bpy.data.objects.new(nom, None); h.empty_display_type = "ARROWS"; h.empty_display_size = taille; h.rotation_mode = "ZYX"; art.objects.link(h); L = repos
    if parent:
        h.parent = parent; h.matrix_parent_inverse = Matrix(); L = REPOS[parent.name].inverted() @ repos
    h.location = L.translation; h.rotation_euler = L.to_euler("ZYX"); REPOS[nom] = repos; return h


REPOS = {}
lisse = lambda a, b: "smoothstep(%g,%g,v)" % (a, b)          # expression simple : fonctionne meme si les scripts Python sont bloques


def attache(o, h):
    o.parent = h; o.matrix_parent_inverse = REPOS[h.name].inverted(); o.matrix_basis = Matrix()


for n, d in AR.liste(SC["portes"]).items():
    h = aide("AXE_" + n, d["repos"], bpy.data.objects["AXE_" + d["parent"]] if d["parent"] else None); z = h.rotation_euler[2]
    prop = "PORTE_GAUCHE" if d["cote"] == "G" else "PORTE_DROITE"
    if d["angle"]:
        pilote(h, "rotation_euler", 2, "%.6f+%.6f*%s" % (z, math.radians(d["angle"]), lisse(*d["plage"])), prop)
    if d.get("course"):                                       # tige du tirant : glisse suivant son axe Z, exprime dans le repere de son parent
        k = (REPOS["AXE_" + d["parent"]].inverted() @ d["repos"]).to_3x3() @ Vector((0, 0, d["course"] * AR.IN))
        for i in range(3):
            pilote(h, "location", i, "%.6f%+.6f*%s" % (h.location[i], k[i], lisse(*d["plage"])), prop)
    for o in [x for x in bpy.data.objects if x.type == "MESH" and x.get("os") == n]:
        attache(o, h)
h = aide("AXE_BOUCHON_HUILE", AR.bouchon(), taille=.05); z = h.rotation_euler[2]; attache(b, h)
pilote(h, "rotation_euler", 2, "%.6f+%.6f*%s" % (z, math.radians(AR.TOUR_BOUCHON), lisse(*AR.VISSE)), "BOUCHON_HUILE")
for i in range(3):
    pas = [((AR.VB @ Vector(d))[i] * AR.IN, p) for d, p in AR.CHEMIN_BOUCHON]; pilote(h, "location", i, "%.6f" % h.location[i] + "".join("%+.6f*%s" % (d, lisse(*p)) for d, p in pas if abs(d) > 1e-6), "BOUCHON_HUILE")
bpy.context.view_layer.update()
simples = [f.driver.is_simple_expression for o in art.objects if o.animation_data for f in o.animation_data.drivers]; print("pilotes : %d, expressions simples : %d" % (len(simples), sum(simples)))
ec = max(max(abs(x) for r in (o.matrix_world - Matrix()) for x in r) for o in bpy.data.objects if o.type == "MESH"); print("ecart de repos le plus grand : %.2e m" % ec)

PR.installe((-3.1, -2.9, 1.25), (0, .85, -.10), 42, (0, .9, 0), 1.15)
SC.frame_start, SC.frame_end = 0, AR.IMAGES; SC.render.fps, SC.render.fps_base = 30, 1.0          # cadence attendue par le simulateur
os.makedirs(PROJET, exist_ok=True); PR.enregistre(os.path.join(PROJET, "TBM960_MOTEUR.blend"))
