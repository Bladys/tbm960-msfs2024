# Écrit la partie 9 (sources) : chaque marque du texte -> adresse réellement lue. Échoue si une marque n'est pas définie ou une adresse pas lue.
import glob, re, sys, os
R = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/msfs_technique/"
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/"
BD = "https://docs.flightsimulator.com/msfs2024/retail/"
BG = "https://microsoft.github.io/msfs-avionics-mirror/2024/docs/"
lues = set()
for f in glob.glob(R + "doc/*.txt") + glob.glob(R + "avionique/*.txt") + glob.glob(R + "forum/*.txt") + glob.glob(S + "sdkdoc/*.txt") + glob.glob(S + "sdkfus/*.txt") + glob.glob(S + "sdkmaj/*.txt"):
    m = re.match(r"SOURCE (https?://\S+)", open(f, encoding="utf-8", errors="replace").readline())
    if m: lues.add(m.group(1).rstrip("/"))
MB = "content-configuration/models/modelbehaviors/"
UB = MB + "usingbehaviours/"
CK = "models-and-textures/modeling/aircraft/cockpit/"
CC = "content-configuration/cfg-files/"
D = {
 "projet": ("structure d'un avion modulaire", ["content-configuration/modular-simobjects/modular-simobject-project-structure"]),
 "fusion": ("ordre et règles de fusion des fichiers", ["content-configuration/modular-simobjects/modular-simobject-merging"]),
 "attach": ("`attached_objects.cfg`", [CC + "attached_objects.cfg"]),
 "attachment.cfg": ("`attachment.cfg`", [CC + "attachment.cfg"]),
 "model.cfg": ("`model.cfg`, options d'affichage", ["content-configuration/models/model.cfg"]),
 "modele-xml": ("fichier XML du modèle", ["content-configuration/models/model-xml-properties", "content-configuration/models/simobject-model-xml-and-cfg-setup"]),
 "pieces": ("pièces attachées, pièces fournies", ["content-configuration/modular-simobjects/simattachments/sim-attachments", "content-configuration/modular-simobjects/simattachments/included-attachments/included-attachments", "content-configuration/modular-simobjects/simattachments/included-attachments/instrument-attachments"]),
 "lod": ("choix du niveau de détail par le simulateur", ["models-and-textures/modeling/lods/lod-selection-system"]),
 "lod-tech": ("niveaux de détail, conseils", ["models-and-textures/modeling/lods/lod-technical-information"]),
 "poste-lod": ("niveaux de détail du poste", [CK + "cockpit-and-cabin-lods"]),
 "poste": ("poste : principes et budget de triangles", [CK + "cockpit-and-cabin-modeling-general-principles"]),
 "poste-fichiers": ("poste : découpage du fichier 3D", [CK + "file-setup"]),
 "geometrie": ("poste : alléger la géométrie", [CK + "geometry-optimisation"]),
 "technique": ("modélisation : règles techniques", ["models-and-textures/modeling/modeling-technical-information"]),
 "collisions": ("PANEL_COLLISION, WINDSHIELD_COLLISION, occulteur", [CK + "cockpit-collision-meshes-and-occluders"]),
 "vr": ("repères pour la réalité virtuelle", [CK + "vr-helpers"]),
 "cadrans": ("cadrans et écrans : modelage", [CK + "gauges"]),
 "animations": ("conventions d'animation du poste", [CK + "animations/animations-overview", CK + "animations/button-knob-and-lever-animation", CK + "animations/yoke-wheel-and-collective-animation", CK + "animations/peddle-animation"]),
 "lampes": ("lampes et gravures du poste", [CK + "cockpit-and-cabin-lights"]),
 "textures": ("textures : tailles, formats, mémoire", ["models-and-textures/textures/texturing-technical-information", CK + "textures/cockpit-textures-and-materials", CK + "textures/material-mapping", CK + "textures/decals-and-detail-maps", CK + "textures/ambient-occlusion", CK + "textures/translucent-elements"]),
 "vitres": ("pare-brise et vitres", ["models-and-textures/modeling/aircraft/airframe/windshield-and-windows"]),
 "givre": ("givre", ["models-and-textures/modeling/aircraft/airframe/frost-and-ice"]),
 "feux-ext": ("feux extérieurs, valeurs émissives", ["models-and-textures/modeling/aircraft/airframe/exterior-lights"]),
 "cameras": ("caméras", [CC + "cameras.cfg", CC + "camera/implementing-cameras", CC + "camera/cameras.cfg-examples", "content-configuration/cameras/cameras"]),
 "cockpit.cfg": ("`cockpit.cfg`", [CC + "cockpit.cfg"]),
 "reflets": ("capture des reflets du poste", ["devmode/editors/simobject-editor/cfgs/cockpit-reflection-cubemap-capture-tool"]),
 "profil": ("analyseur : limites officielles", ["devmode/menus/tools_info/the-simobject-statistics-profiler", "sdk-faqs/simobject-profiler-faq"]),
 "debug-lods": ("fenêtre des niveaux de détail", ["devmode/menus/debug_info/debug-lods"]),
 "notes": ("notes de version du kit", ["introduction/sdk-release-notes"]),
 "blender": ("module Blender, fusion, pièces attachées", ["models-and-textures/modeling/submodel-merging", "models-and-textures/modeling/model-attachments", "models-and-textures/plugins/blender-plugin/blender-plugin-properties", "models-and-textures/plugins/blender-plugin/the-blender-exporter"]),
 "mb": ("comportements : règles générales", [MB + "model-behaviors", MB + "general-template-xml-properties", MB + "program-template-xml-properties", UB + "using-model-behaviors", UB + "model-behaviors-component-overview", UB + "model-behaviors-parameters"]),
 "mb-maison": ("écrire ses propres gabarits", [UB + "templates/custom-templates"]),
 "mb-poste": ("commandes du poste, pas à pas", [UB + "interactions/creating-cockpit-interactions"]),
 "mb-reglages": ("réglages (`GET_SETTINGS_CONFIG`)", [UB + "interactions/interaction-configurations"]),
 "mb-avance": ("boutons joints, manches, sons de levier", [UB + "interactions/advanced-interactions"]),
 "mb-procedures": ("procédures et interpolations", [UB + "interactions/interaction-procedures"]),
 "mb-sons": ("sons des commandes", [UB + "interactions/adding-sound-to-interactions"]),
 "mb-entrees": ("liaisons avec les touches du simulateur", [UB + "model-behaviors-inputs"]),
 "mb-gabarits": ("liste des gabarits importants", [UB + "templates/important-templates", UB + "templates/default-templates", UB + "templates/model-behaviors-templates"]),
 "bulles": ("info-bulles (page vide) et identifiants de textes", [UB + "interactions/creating-interaction-tooltips", MB + "tooltip-text-ids", MB + "help-text-ids"]),
 "ie": ("événements d'entrée `B:`", [MB + "input-event-xml-properties"]),
 "freq": ("fréquences de calcul", [MB + "update-frequency-preset-xml-properties"]),
 "profils": ("profils de commandes du joueur", ["content-configuration/input/input-profiles", "content-configuration/input/aircraft-specific-input-profiles", "content-configuration/input/actiondb-xml-properties", "devmode/editors/simobject-editor/input/inputs"]),
 "env": ("variables d'environnement", ["programming-apis/environment-variables"]),
 "feux": ("lampes `lightdef`", [CC + "system/implementing-lights"]),
 "fx": ("fichiers `.fx`", [CC + "system/light-fx-properties"]),
 "elec": ("système électrique modulaire", [CC + "system/modular-electrical-system-information", CC + "system/electric-system-setup-information"]),
 "debug-feux": ("fenêtre des lampes", ["devmode/editors/simobject-editor/debug/debug-lights"]),
 "panel": ("`panel.cfg`", [CC + "panel.cfg", CC + "panel/panel.cfg-examples"]),
 "panel.xml": ("`panel.xml`", ["content-configuration/modular-simobjects/aircraft/instruments/panel-xml-properties", "content-configuration/modular-simobjects/aircraft/instruments/panel-xml-logic-elements"]),
 "js": ("instruments HTML et JavaScript", ["programming-apis/javascript/javascript", "programming-apis/javascript/baseinstruments.js", "programming-apis/javascript/simvar.js", "programming-apis/javascript/coherent-gt-debugger", "programming-apis/javascript/js-gauge-tutorial/creating-an-html-js-css-instrument"]),
 "wasm": ("programmes WASM", ["programming-apis/wasm/webassembly"]),
 "wasm-debug": ("fenêtre WASM", ["devmode/menus/debug_info/wasm-debug"]),
 "web-profil": ("mesure des écrans HTML", ["devmode/menus/debug_info/web-view-profiler"]),
 "touches": ("événements `K:` (dix pages)", ["programming-apis/key-events/aircraft-" + x for x in ("autopilot-and-flight-assistance-events", "electrical-events", "engine-events", "flight-control-events", "fuel-system-events", "general-systems-events", "instrumentation-events", "miscellaneous-events", "radio-navigation-events")] + ["programming-apis/key-events/miscellaneous-events"]),
 "variables": ("variables `A:` (huit pages)", ["programming-apis/simvars/aircraft-simvars/aircraft-" + x for x in ("autopilot-and-assistant-variables", "brake-and-landing-gear-variables", "control-variables", "electrics-variables", "engine-variables", "fuel-variables", "miscellaneous-variables", "system-variables")]),
 "pilote": ("pilote visible, graphe de navigation, FLT attendus", ["content-configuration/careers/general-career-information/spawn-pilot-transversal"]),
 "sieges": ("sièges logiques, entrée et sortie", ["content-configuration/careers/general-career-information/aircraft-seats-and-seatbelts"]),
 "sieges-modele": ("modelage des sièges et des ceintures", [CK + "seats-and-seatbelts"]),
 "prevol": ("visite avant vol", ["content-configuration/careers/general-career-information/preflight"]),
 "interactions": ("séquences d'interaction toutes prêtes", ["content-configuration/navigation-services/interaction-presets", "content-configuration/navigation-services/interaction-xml-properties", "content-configuration/navigation-services/navigation-services-and-interactions"]),
 "personnages": ("personnages (page vide)", ["content-configuration/modular-simobjects/simobjects/procedural-characters"]),
 "passagers": ("passagers, vols commerciaux", ["content-configuration/careers/commercial-flights-and-passengers"]),
 "charter": ("vols à la demande", ["content-configuration/careers/charter-service"]),
 "aircraft.cfg": ("`aircraft.cfg` : pilote, réalité virtuelle", [CC + "aircraft.cfg"]),
 "systems.cfg": ("`systems.cfg` : variables gardées, programmes", [CC + "systems.cfg"]),
 "son": ("sons et Wwise", ["sound/sound", "sound/using-wwise", "sound/aircraft-audio/setting-up-wwise", "sound/aircraft-audio/creating-aircraft-audio"]),
 "son-xml": ("`sound.xml`", ["content-configuration/sounds/sound-xml-properties", "content-configuration/sounds/sound-xml-examples", "sound/aircraft-audio/creating-the-sound.xml"]),
 "son-modulaire": ("sons d'un avion modulaire", ["sound/sounds-and-modular-simobjects"]),
 "son-limites": ("nombre de voix", ["sound/sound-optimisations"]),
 "listes": ("listes de la tablette", ["content-configuration/modular-simobjects/aircraft/checklists/" + x for x in ("checklists", "creating-a-checklist", "checklist-xml-properties", "checklist-flow", "checklist-best-practices", "checklist-examples")]),
 "flt": ("fichiers FLT", ["content-configuration/flt-files/flt-file-properties", "content-configuration/flt-files/flt-files-general-information", "content-configuration/flt-files/flt-additional-information"]),
 "efb": ("tablette : applications", ["programming-apis/efb/electronic-flight-bag-api", "programming-apis/efb/efb-notifications"]),
 "efb-modele": ("tablette : la poser dans le poste", [CK + "adding-an-efb"]),
}
G = {
 "mise-en-place": ("G3000 : écrans et tailles", ["avionics/g3000/instrument-setup", "avionics/g3000/overview"]),
 "bases": ("`panel.xml` : principes", ["avionics/g3000/panel-xml-basics"]),
 "balises": ("`panel.xml` : toutes les balises", ["avionics/g3000/panel-xml-tag-documentation"]),
 "evenements": ("événements `H:`", ["avionics/g3000/h-event-list"]),
 "modules": ("modules TypeScript", ["avionics/g3000/plugin-basics", "plugins/creating-plugins", "plugins/overview"]),
 "modules-mfd": ("modules du MFD, des PFD, des tablettes", ["avionics/g3000/mfd-plugins", "avionics/g3000/pfd-plugins", "avionics/g3000/gtc-plugins", "avionics/g3000/display-panes"]),
 "cas": ("alarmes CAS", ["framework-systems/cas/cas-system", "avionics/g3000/features/cas"]),
 "cas-xml": ("alarmes CAS en XML", ["framework-systems/cas/defining-cas-alerts-using-panel-xml"]),
 "esp": ("protections de vol", ["avionics/g3000/features/esp"]),
 "pilote-auto": ("pilote automatique, automanette", ["avionics/g3000/features/autopilot"]),
 "sons": ("alarmes sonores", ["avionics/g3000/features/aural-alerts", "framework-systems/sounds/aural-alert-system", "framework-systems/sounds/soundserver"]),
 "listes": ("listes électroniques", ["avionics/g3000/features/electronic-checklists"]),
}
F = {16855: "clic perdu dans une pièce attachée à une pièce", 14832: "`model.cfg` : true et false", 10888: "module Blender : fusion et pièces attachées", 13383: "niveaux de détail de l'intérieur",
 14624: "petits objets qui disparaissent", 18666: "pièces cachées et budget", 10750: "écrans noirs, noms de matériaux", 18009: "sens des gouttes de pluie", 16987: "reflets du pare-brise", 17291: "reflets intérieurs des vitres",
 13150: "`Include` et `IncludeBase` entre pièces", 14633: "`IE_NAME_UID`", 11222: "les événements ne sont pas des horloges", 18029: "crans de la manette", 14869: "fréquence des formules", 14468: "émissif 3 500 des écrans",
 17336: "avionique chargée deux fois", 14494: "chemin des gabarits du G3000", 11311: "coût des écrans HTML", 18347: "configuration minimale du pilote visible", 13551: "position du pilote", 14915: "personnage et nœud animé",
 15417: "épingles de la visite avant vol", 13080: "sons d'animation d'une pièce", 14554: "même son à plusieurs nœuds", 17228: "état non gardé", 17492: "variables gardées", 18788: "`ON_EVENT_INC` cassé", 16853: "panneaux noirs", 13292: "`UPDATE_ONCE`"}
parts = sorted(glob.glob(R + "brouillon/partie_[0-8]*.md"))
txt = "\n".join(open(p, encoding="utf-8").read() for p in parts)
pb = []
ud = set(re.findall(r"\[D:([^\]]+)\]", txt)) - {"nom"}
ug = set(re.findall(r"\[G:([^\]]+)\]", txt)) - {"nom"}
uf = {int(n) for b in re.findall(r"\[F ([^\]]+)\]", txt) for n in re.findall(r"\d{4,5}", b)}
for u, dic, n in ((ud, D, "D"), (ug, G, "G"), (uf, F, "F")):
    if u - set(dic): pb.append((n, "non définies", sorted(u - set(dic))))
    if set(dic) - u: pb.append((n, "définies mais pas employées", sorted(set(dic) - u)))
forum = {}
for a in lues:
    m = re.match(r"https://devsupport\.flightsimulator\.com/t/[^/]+/(\d+)$", a)
    if m: forum[int(m.group(1))] = a
l = ["## 9. Sources\n", "Toutes ces pages ont été lues le 23/12/2026. Les textes nettoyés sont dans `recherche/msfs_technique/doc`, `avionique` et `forum` ; chacun commence par une ligne `SOURCE`.\n",
     "### 9.1 Documentation officielle du kit\n", "Adresse de base : `%s`\n" % BD, "| Marque | Sujet | Pages |", "|---|---|---|"]
def ligne(n, k, dic, base):
    s, ps = dic[k]
    for p in ps:
        if (base + p) not in lues: pb.append((n, "adresse pas lue", k, p))
    return "| %s | %s | %s |" % (k, s, " ; ".join("`%s`" % p for p in ps))
for k in sorted(D, key=str.lower):
    if k in ud: l.append(ligne("D", k, D, BD))
l += ["\n### 9.2 Documentation du G3000 (Working Title)\n", "Adresse de base : `%s`\n" % BG, "| Marque | Sujet | Pages |", "|---|---|---|"]
for k in sorted(G):
    if k in ug: l.append(ligne("G", k, G, BG))
l += ["\n### 9.3 Forum officiel des développeurs\n", "| Sujet | Contenu | Adresse |", "|---|---|---|"]
for k in sorted(F):
    if k in uf:
        if k not in forum: pb.append(("F", "adresse pas lue", k)); continue
        l.append("| %d | %s | %s |" % (k, F[k], forum[k]))
l += ["\n### 9.4 Sur cette machine\n", "| Quoi | Où |", "|---|---|",
 "| Kit 1.8.1 : gabarits 2024 | `C:/MSFS 2024 SDK/ModelBehaviorDefs/Asobo_EX1` ; relevé dans `recherche/msfs_technique/kit/gabarits_du_kit.json` (1 214 noms) et `notices_du_kit.json` (92 notices) |",
 "| Gabarits du G3000 | `C:/MSFS 2024 SDK/ModelBehaviorDefs/WorkingTitle/GlassCockpit/G3000v2/BehaviorsV1` |",
 "| Manuel du TBM 960 | `C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim_txt.txt` |",
 "| Avion actuel | `C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez` ; triangles recomptés par `scripts/compte_triangles.py` |",
 "| Faits voisins | `faits_commandes.md`, `faits_avionique.md`, `faits_systemes.md` dans ce même dossier |"]
open(R + "brouillon/partie_9.md", "w", encoding="utf-8", newline="\n").write("\n".join(l) + "\n")
print("pages lues en tout :", len(lues), "| marques D", len(ud), "G", len(ug), "F", len(uf))
for p in pb: print("  A VOIR", p)
