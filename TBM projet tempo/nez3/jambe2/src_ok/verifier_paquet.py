# -*- coding: utf-8 -*-
"""Controle du paquet construit par l'outil du SDK : tout ce qui est dans les sources doit se retrouver dans le paquet.
python verifier_paquet.py <dossier du projet de paquet> [dossier du paquet construit]
Par defaut le paquet construit est cherche dans <projet>\\Packages\\rays-aircraft-tbm960-nez."""
import json, os, re, sys

PROJET = os.path.abspath(sys.argv[1]); NOM = "rays-aircraft-tbm960-nez"; OBJET = "Rays_TBM960_Nez"
SORTIE = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.join(PROJET, "Packages", NOM)
S = os.path.join(PROJET, "PackageSources", "SimObjects", "Airplanes", OBJET); C = os.path.join(SORTIE, "SimObjects", "Airplanes", OBJET); ok = True


def dit(c, txt, detail=""):
    global ok
    ok &= bool(c); print("%s %s%s" % ("ok    " if c else "ECHEC ", txt, "" if c or not detail else " : %s" % (detail,))); return bool(c)


def tous(r):
    return sorted(os.path.relpath(os.path.join(d, f), r).replace("\\", "/") for d, _, F in os.walk(r) for f in F)


if not dit(os.path.isdir(C), "avion present dans le paquet construit", C):
    sys.exit(1)
m = json.load(open(os.path.join(SORTIE, "manifest.json"), encoding="utf-8")); dit(m.get("content_type") and m.get("title"), "manifest.json : %s, %s, version %s, simulateur %s" % (m.get("title"), m.get("content_type"), m.get("package_version"), m.get("minimum_game_version")))
L = json.load(open(os.path.join(SORTIE, "layout.json"), encoding="utf-8"))["content"]; sur = {f for f in tous(SORTIE)} - {"manifest.json", "layout.json"}; dedans = {x["path"].replace("\\", "/"): x["size"] for x in L}
bas = {f.lower(): f for f in sur}; manque = [p for p in dedans if p.lower() not in bas]; dit(not manque, "layout.json : %d fichiers cites, tous presents" % len(dedans), manque[:5])
faux = [p for p, t in dedans.items() if p.lower() in bas and os.path.getsize(os.path.join(SORTIE, bas[p.lower()])) != t]; dit(not faux, "layout.json : tailles exactes", faux[:5])
hors = [f for f in sur if f.lower() not in {p.lower() for p in dedans} and not f.lower().startswith("contentinfo/")]; dit(not hors, "aucun fichier hors de layout.json", hors[:5])

src, out = tous(S), tous(C); O = {f.lower() for f in out}
# modeles et niveaux de detail
for x in [f for f in src if f.endswith(".xml") and "/model/" in f]:
    G = re.findall(r'ModelFile="([^"]+)"', open(os.path.join(S, x), encoding="utf-8").read()); d = x.rsplit("/", 1)[0]
    dit(x.lower() in O and all("%s/%s" % (d.lower(), n.lower()) in O for g in G for n in [g] + [b["uri"] for b in json.load(open(os.path.join(S, d, g), encoding="utf-8")).get("buffers", [])]), "%s : %d niveaux de detail avec leurs donnees" % (x, len(G)))
# textures converties
T = [f for f in src if f.endswith(".png") and "/texture/" in f]; conv = lambda f: any((f + e).lower() in O or (f[:-4] + e).lower() in O for e in (".ktx2", ".dds")); reste = [f for f in T if not conv(f)]; dit(T and not reste, "%d textures converties" % len(T), reste[:4])
tj = [f for f in T if (f + ".ktx2").lower() in O and (f + ".ktx2.json").lower() not in O]; dit(not tj, "chaque texture a sa fiche json", tj[:4])
# reglages
for f in [f for f in src if f.endswith(".cfg") and not f.endswith("texture.cfg")]:
    if not dit(f.lower() in O, "%s copie" % f):
        continue
    a, b = (re.sub(r"\s+", " ", open(os.path.join(r, f), encoding="utf-8", errors="replace").read()).strip() for r in (S, C))
    if a != b:
        dit(all(l.strip() in b for l in re.findall(r"[\w.]+ ?= ?[^;=]{1,40}", a)[:40]), "%s : contenu garde" % f)
v = open(os.path.join(C, "common", "config", "flight_model.cfg"), encoding="utf-8", errors="replace").read(); dit(v.count("_table") > 30 and "lift_coef_pitch_rate" in v and "aileron_load_factor_effectiveness_table" in v, "flight_model.cfg complet, cles de l'ancien modele comprises")
dit("common/panel/panel.cfg" in O and "presets/rays/tbm960_nez/panel/panel.cfg" in O, "panel.cfg dans common et dans le preset")
# comportements et identifiants
G = []
for x in [f for f in src if f.endswith(".xml") and "/model/" in f and "<CompileBehaviors" in open(os.path.join(S, f), encoding="utf-8").read()]:
    b = x[:-4] + ".behavior.xml"
    if dit(b.lower() in O, "%s compile" % b):
        t = open(os.path.join(C, b), encoding="utf-8").read(); A = re.findall(r'<Animation [^>]*Name="(\w+)" Guid="([^"]+)"', t); G += A; voulu = set(re.findall(r"<ANIM_NAME>(\w+)<", open(os.path.join(S, x), encoding="utf-8").read())); dit(voulu <= {n for n, _ in A}, "   animations : %s" % (", ".join(sorted(voulu)) or "aucune"), voulu - {n for n, _ in A})
        for g in re.findall(r'ModelFile="([^"]+LOD0\.gltf)"', open(os.path.join(S, x), encoding="utf-8").read()):
            j = json.load(open(os.path.join(S, x.rsplit("/", 1)[0], g), encoding="utf-8")); noms = {a["name"] for a in j.get("animations", [])}; dit({n for n, _ in A} <= noms, "   chaque animation existe dans %s" % g, {n for n, _ in A} - noms)
dit(G and len({g for _, g in G}) == len(G), "%d animations, identifiants tous differents" % len(G))
# fichiers lus par le constructeur
r = os.path.join(PROJET, "_PackageInt", "_RPTInputs.xml")
if os.path.exists(r):
    lus = open(r, encoding="utf-8", errors="replace").read().lower().replace("\\", "/"); non = [f for f in src if f.lower() not in lus]; dit(not non, "les %d fichiers sources ont tous ete lus" % len(src), non[:6])
    e = open(os.path.join(PROJET, "_PackageInt", "_RPTErrors.xml"), encoding="utf-8", errors="replace").read(); dit(e.strip().endswith("<RPTErrors/>"), "rapport d'erreurs du constructeur vide", e[:300])
print("RESULTAT :", "paquet conforme" if ok else "au moins un controle a echoue"); sys.exit(0 if ok else 1)
