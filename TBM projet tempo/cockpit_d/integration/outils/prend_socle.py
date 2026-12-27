# -*- coding: utf-8 -*-
"""prend_socle.py : prend l'export deja fait par le socle (cockpit_d/socle/jeu) comme prochain export de l'integration, sans Blender. Ensuite : SANS_EXPORT=1 bash outils/reprend.sh
Copie dans travail/jeu_neuf ; provisoire.json est ecrit en dernier, integre.py prend alors la place de travail/jeu. Refuse un export plus vieux qu'un depot de zone ou plein de zones absentes."""
import glob, json, os, shutil, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path.insert(0, ICI); import lieux; DE = lieux.D + "/socle/jeu"; VERS = lieux.JEU + "_neuf"
ZONES = ("coque", "planche_centre", "planche_cotes", "console", "volants", "plafond", "sieges"); h = lambda t: time.strftime("%H:%M", time.localtime(t))
f0 = DE + "/model/%s_LOD0.gltf" % lieux.NOM; quand = os.path.getmtime(f0); F = {}; tard = []
for z in ZONES:
    L = [p for p in glob.glob(lieux.D + "/zones/%s/sortie/*_bas.blend" % z)]; assert len(L) == 1, (z, L); F[z] = h(os.path.getmtime(L[0]))
    if os.path.getmtime(L[0]) > quand: tard.append("%s %s" % (z, F[z]))
assert not tard, "depots plus recents que l'export du socle (%s) : %s" % (h(quand), tard)
if os.path.exists(VERS): shutil.rmtree(VERS)
avant = {p: os.path.getmtime(p) for p in glob.glob(DE + "/**/*", recursive=True) if os.path.isfile(p)}; shutil.copytree(DE, VERS, ignore=shutil.ignore_patterns("*.neuf", "LISEZMOI.md"))
assert avant == {p: os.path.getmtime(p) for p in glob.glob(DE + "/**/*", recursive=True) if os.path.isfile(p)}, "le socle a ecrit pendant la copie : relancer"
N = {}
for g in sorted(glob.glob(VERS + "/model/*_LOD*.gltf")): j = json.load(open(g, encoding="utf-8")); N[g[-6]] = [sum(j["accessors"][p["indices"]]["count"] // 3 for n in j["nodes"] if "mesh" in n for p in j["meshes"][n["mesh"]]["primitives"]), sum(j["accessors"][a]["count"] for a in {p["attributes"]["POSITION"] for m in j["meshes"] for p in m["primitives"]})]
j = json.load(open(VERS + "/model/%s_LOD0.gltf" % lieux.NOM, encoding="utf-8")); noms = {n["name"] for n in j["nodes"]}; mauvais = sorted(n for n in noms if "PROVISOIRE" in n or n.startswith("SIE_CASQUE") or n == "COQ_ARRIERE_PROVISOIRE"); assert not mauvais, "pieces qui ne doivent pas partir : %s" % mauvais
absents = sorted({i["uri"].rsplit("/", 1)[-1] for g in glob.glob(VERS + "/model/*.gltf") for i in json.load(open(g, encoding="utf-8")).get("images", [])} - set(os.listdir(VERS + "/texture"))); assert not absents, absents
json.dump(dict(heure=time.strftime("%d/%m %H:%M", time.localtime(quand)), zones=list(ZONES), fichiers=F, sans_cartes={}, defauts=[], absentes=[], niveaux=N, source="socle/jeu"), open(VERS + "/provisoire.json.neuf", "w", encoding="utf-8"), indent=1); os.replace(VERS + "/provisoire.json.neuf", VERS + "/provisoire.json")
print("EXPORT TERMINE (repris du socle, %s) : %d noeuds, triangles %s, zones %s" % (h(quand), len(noms), {k: v[0] for k, v in N.items()}, F))
