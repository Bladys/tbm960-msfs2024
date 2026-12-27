# -*- coding: utf-8 -*-
"""Paquet MSFS 2024 du nez du TBM 960 : met a jour les modeles et les textures du projet, puis verifie les liens entre fichiers.
python paquet.py <dossier du projet>            met a jour paquet\\PackageSources puis verifie
python paquet.py <dossier du projet> verifier   verifie seulement
Les reglages (cfg, xml, vignettes) du dossier paquet ne sont jamais modifies par ce script."""
import json, os, re, shutil, sys
from collections import Counter

PROJET = os.path.abspath(sys.argv[1]); SEUL = len(sys.argv) > 2 and sys.argv[2] == "verifier"
PAQUET = os.path.join(PROJET, "paquet"); OBJET = "Rays_TBM960_Nez"; NOM = "rays-aircraft-tbm960-nez"; SOCIETE = "Rays"
RACINE = os.path.join(PAQUET, "PackageSources", "SimObjects", "Airplanes", OBJET)
MODULES = {"TBM960_Helice": "TBM960_HELICE", "TBM960_Capot": "TBM960_CAPOT", "TBM960_Moteur": "TBM960_MOTEUR", "TBM960_Train": "TBM960_TRAIN"}
if os.path.exists(os.path.join(PROJET, "model", "TBM960_FUSELAGE.xml")): MODULES["TBM960_Fuselage"] = "TBM960_FUSELAGE"      # etape suivante : l'avion sans ses ailes
LIVREES = {"Blanc_Neutre": "texture.BLANC_NEUTRE", "Cone_Noir": "texture.CONE_NOIR", "Noir_Integral": "texture.NOIR_INTEGRAL"}
ok = True


def dit(c, txt):
    global ok
    ok &= bool(c); print("%s %s" % ("ok    " if c else "ECHEC ", txt)); return bool(c)


def copie(a, b):
    """Copie seulement si le contenu a change (taille ou date), en gardant la date : la compilation reste incrementale."""
    os.makedirs(os.path.dirname(b), exist_ok=True)
    if not os.path.exists(b) or os.path.getsize(a) != os.path.getsize(b) or abs(os.path.getmtime(a) - os.path.getmtime(b)) > 2:
        shutil.copy2(a, b); return 1
    return 0


def lods(modele):
    """Fichiers glTF cites par le fichier xml du modele."""
    x = open(os.path.join(PROJET, "model", modele + ".xml"), encoding="utf-8").read(); return re.findall(r'ModelFile="([^"]+)"', x)


def images(modele):
    im = set()
    for g in lods(modele):
        j = json.load(open(os.path.join(PROJET, "model", g), encoding="utf-8")); im |= {os.path.basename(i["uri"]) for i in j.get("images", [])}
    return sorted(im)


def attendus():
    """Fichier du projet -> fichier du paquet, pour tout ce qui vient de model et de texture."""
    L = {}
    for m, x in MODULES.items():
        d = os.path.join(RACINE, "attachments", SOCIETE, m); L[os.path.join(PROJET, "model", x + ".xml")] = os.path.join(d, "model", x + ".xml")
        for g in lods(x):
            for f in (g, json.load(open(os.path.join(PROJET, "model", g), encoding="utf-8"))["buffers"][0]["uri"]):
                L[os.path.join(PROJET, "model", f)] = os.path.join(d, "model", f)
        for t in images(x):
            for f in (t, t + ".xml"):
                L[os.path.join(PROJET, "texture", f)] = os.path.join(d, "texture", f)
    for l, t in LIVREES.items():
        for f in os.listdir(os.path.join(PROJET, t)):
            if f.endswith((".png", ".png.xml")) and "APERCU" not in f and os.path.isdir(os.path.join(RACINE, "liveries", SOCIETE, l)):
                L[os.path.join(PROJET, t, f)] = os.path.join(RACINE, "liveries", SOCIETE, l, "texture", f)
    return L


def dates():
    """Le constructeur tire l'identifiant de chaque animation de la date de son fichier xml, a la seconde pres (releve dans les paquets construits) : deux fichiers
    de meme date recevraient le meme identifiant. Les dates sont donc ecartees de deux secondes au moins ; un identifiant ecrit a la main est refuse."""
    vues = []
    for a, b in sorted(attendus().items()):
        if a.endswith(".xml") and os.path.basename(os.path.dirname(a)) == "model" and os.path.exists(b):
            t = int(os.path.getmtime(a))
            while any(abs(t - v) < 2 for v in vues):
                t -= 2
            vues.append(t)
            for p in (a, b):
                if int(os.path.getmtime(p)) != t:
                    os.utime(p, (t, t))


def cfg(p):
    """Lecture simple d'un fichier cfg : liste de (section, cle, valeur)."""
    b = open(p, "rb").read(); dit(not b.startswith(b"\xef\xbb\xbf"), "%s : sans BOM" % os.path.relpath(p, RACINE)) if b.startswith(b"\xef\xbb\xbf") else None
    S, L = "", []
    for l in b.decode("utf-8").splitlines():
        l = l.split(";")[0].strip()
        if l.startswith("[") and l.endswith("]"):
            S = l[1:-1].strip().upper()
        elif "=" in l:
            k, v = l.split("=", 1); L.append((S, k.strip(), v.strip()))
    return L


def verifie():
    from xml.etree import ElementTree as ET
    A = attendus(); tous = [os.path.join(d, f) for d, _, F in os.walk(RACINE) for f in F]; rel = lambda p: os.path.relpath(p, RACINE).replace("\\", "/")
    dit(all(os.path.exists(b) for b in A.values()), "%d fichiers de modele et de texture presents" % len(A))
    dit(all(os.path.getsize(a) == os.path.getsize(b) for a, b in A.items() if os.path.exists(b)), "copies a jour avec les dossiers model et texture")
    # rien d'inattendu : un fichier inconnu bloque la compilation
    permis = {rel(b) for b in A.values()}; autres = [rel(p) for p in tous if rel(p) not in permis]
    regle = re.compile(r"^(common/(config/[a-z_]+\.cfg|model/(model\.cfg|exterior\.xml|interior\.xml|TBM960_ORIGINE\.gltf)|panel/panel\.cfg|panel/panel\.xml|sound/[\w.]+|thumbnail/thumbnail_shape\.png)|presets/Rays/TBM960_Nez/(config/[a-z_]+\.cfg|panel/panel\.(cfg|xml)|thumbnail/thumbnail(_button|_side|_variation)?\.png)|attachments/Rays/\w+/config/[a-z_]+\.cfg|attachments/Rays/\w+/panel/panel\.cfg|attachments/Rays/\w+/effects/\w+\.fx|liveries/Rays/\w+/(livery\.cfg|texture/texture\.cfg|thumbnail/thumbnail(_button|_side)?\.png))$")
    intrus = [p for p in autres if not regle.match(p)]; dit(not intrus, "aucun fichier inattendu dans les sources" + (" : " + ", ".join(intrus) if intrus else ""))
    # xml bien formes, cfg lisibles, version presente
    X = [p for p in tous if p.lower().endswith(".xml")] + [os.path.join(PAQUET, "TBM960_NEZ.xml"), os.path.join(PAQUET, "PackageDefinitions", NOM + ".xml")]; mauvais = []
    for p in X:
        try:
            ET.parse(p)
        except Exception as e:
            mauvais.append(rel(p) + " : " + str(e))
    dit(not mauvais, "%d fichiers xml bien formes %s" % (len(X), mauvais or ""))
    C = {rel(p): cfg(p) for p in tous if p.endswith(".cfg")}
    sans = [n for n, l in C.items() if not n.endswith(("texture.cfg", "model.cfg")) and not any(s == "VERSION" and k.lower() == "major" for s, k, _ in l)]; dit(not sans, "section [Version] dans chaque cfg qui la demande %s" % (sans or ""))
    double = [(n, s, k) for n, l in C.items() for (s, k), q in Counter((s, k.lower()) for s, k, _ in l).items() if q > 1]; dit(not double, "aucune cle ecrite deux fois %s" % (double or ""))
    # projet et definition
    D = ET.parse(os.path.join(PAQUET, "PackageDefinitions", NOM + ".xml")).getroot(); dit(D[0].tag == "PackageOrderHint" and D[0].text == "CUSTOM_SIMOBJECTS", "PackageOrderHint en premier")
    for g in D.find("AssetGroups"):
        dit(os.path.isdir(os.path.join(PAQUET, g.find("AssetDir").text)), "dossier du groupe %s (%s)" % (g.get("Name"), g.find("Type").text))
    P = ET.parse(os.path.join(PAQUET, "TBM960_NEZ.xml")).getroot(); dit(all(os.path.isfile(os.path.join(PAQUET, p.text)) for p in P.find("Packages")), "definition citee par le projet")
    # pieces rattachees
    alias = {}
    for n in [n for n in C if n.endswith("attached_objects.cfg")]:
        S = {}
        for s, k, v in C[n]:
            if s.startswith("SIM_ATTACHMENT"):
                S.setdefault(s, {})[k] = v.strip('"')
        dit(sorted(int(s.split(".")[1]) for s in S) == list(range(len(S))), "%s : %d pieces numerotees sans trou" % (n, len(S)))
        for s, a in S.items():
            r = a["attachment_root"].strip("/")
            if r.startswith("SimObjects/"):
                p = os.path.join(PAQUET, "PackageSources", *r.split("/"), *a["attachment_file"].split("/")); base = os.path.join(PAQUET, "PackageSources"); q = base; exact = True
                for m in r.split("/") + a["attachment_file"].split("/"):
                    exact &= os.path.isdir(q) and m in os.listdir(q); q = os.path.join(q, m)
                dit(exact, "%s : fichier trouve, casse comprise (%s)" % (a["alias"], a["attachment_file"])); dit(a.get("attach_to_model_minsize") == "0", "%s : attach_to_model_minsize=0" % a["alias"])
                if a.get("attach_to_node"):
                    com = json.load(open(os.path.join(RACINE, "common", "model", "TBM960_ORIGINE.gltf"), encoding="utf-8")); dit(a["attach_to_node"] in [x["name"] for x in com["nodes"]], "%s : noeud %s present dans le modele commun" % (a["alias"], a["attach_to_node"]))
            if a["alias"] in alias:
                dit(False, "alias en double : " + a["alias"])
            alias[a["alias"]] = r
    # noeuds cites par le moteur
    E = dict(((s, k.lower()), v) for s, k, v in C.get("common/config/engines.cfg", []))
    m = re.match(r"SimAttachmentAlias:(\w+)\s*#\s*Nodes:(.+)", E.get(("PROPELLER", "prop_node.0"), "")); dit(m, "prop_node.0 ecrit avec l'alias de l'helice")
    if m:
        dit(m.group(1) in alias, "alias %s connu" % m.group(1)); noeuds = [x.strip() for x in m.group(2).split(",")]
        for g in lods("TBM960_HELICE"):
            N = json.load(open(os.path.join(PROJET, "model", g), encoding="utf-8"))["nodes"]; R = {n["name"]: n for n in N}
            M = [n for n in R if "mesh" in R[n] and n != "CONE_OMBRE"]      # CONE_OMBRE : cone d'ombre, immobile ; au dernier niveau le cone est fondu dans PROP_DETAIL_MESH
            dit((all(n in R for n in noeuds) or not g.endswith("LOD0.gltf")) and all(n in noeuds and "rotation" not in R[n] for n in M), "%s : tous les maillages tournants sont cites, axe Z vers le nez (%s)" % (g, ", ".join(M)))
    # feux des pieces rattachees : effet present dans le meme module, noeud et maillage presents dans le modele le plus detaille
    for n, l in C.items():
        if n.startswith("attachments/") and n.endswith("systems.cfg"):
            m = n.split("/")[2]; N = {x["name"]: x for x in json.load(open(os.path.join(PROJET, "model", lods(MODULES[m])[0]), encoding="utf-8"))["nodes"]}
            for s, k, v in l:
                if k.startswith("lightdef"):
                    d = dict(x.strip().split(":", 1) for x in v.split("#")); dit(os.path.exists(os.path.join(RACINE, "attachments", SOCIETE, m, "effects", d["EffectFile"] + ".fx")) or d["EffectFile"].startswith("LIGHT_ASOBO"), "%s : effet %s" % (d["Name"], d["EffectFile"]))
                    e = d.get("EmMesh"); dit(d["Node"] in N and (e is None or "mesh" in N.get(e, {})), "%s : noeud %s et maillage %s dans le modele" % (d["Name"], d["Node"], e or "(materiau LIGHTS)"))
                    dit(any(s == "ELECTRICAL" and "CIRCUIT_LIGHT_%s" % {"5": "LANDING", "6": "TAXI", "3": "NAV", "2": "STROBE", "1": "BEACON", "8": "WING", "7": "RECOGNITION", "9": "LOGO"}[d["Type"]] in v for s, k, v in C.get("common/config/systems.cfg", [])), "%s : circuit electrique de ce type present" % d["Name"])
    # composants electriques et carburant cites entre fichiers
    S = C.get("common/config/systems.cfg", []); noms = {re.search(r"Name:\s*([\w]+)", v).group(1) for s, k, v in S if s == "ELECTRICAL" and "Name:" in v}
    for s, k, v in S:
        if s == "ELECTRICAL" and "Connection:" in v:
            c = [x.strip() for x in re.search(r"Connection:\s*([^#]+)", v).group(1).split(",")]; dit(all(x in noms for x in c), "systems.cfg %s : %s" % (k, " - ".join(c))) if not all(x in noms for x in c) else None
    dit(noms, "systems.cfg : %d composants electriques nommes" % len(noms))
    F = C.get("common/config/flight_model.cfg", [])
    if dit(F, "flight_model.cfg present"):
        cites = {x for s, k, v in F if s == "FUEL_SYSTEM" for x in re.findall(r"#?\s*(?:Index|Circuit):\s*([A-Za-z]\w+)", v)} | {v.strip('"') for s, k, v in F if k.lower() == "power_source_name"}
        dit(cites and all(c in noms for c in cites), "circuits cites par flight_model.cfg : %s" % ", ".join(sorted(cites)))
        L = {}; fu = [(k, v) for s, k, v in F if s == "FUEL_SYSTEM" and "Name:" in v]
        for k, v in fu:
            L[re.search(r"Name:\s*(\w+)", v).group(1)] = v
        refs = {x.strip() for k, v in fu for cle in ("Source", "Destination", "DestinationLine", "InputOnlyLines", "OutputOnlyLines") for q in re.findall(r"#?\s*%s:\s*([^#]+)" % cle, v) for x in q.split(",")}
        dit(refs and all(r.split(".")[0] in L for r in refs), "circuit de carburant : %d elements, toutes les liaisons existent %s" % (len(L), sorted(r for r in refs if r.split(".")[0] not in L) or ""))
        e = E.get(("GENERALENGINEDATA", "engine.0"), "").split(","); dit(len(e) == 3, "Engine.0 = %s" % ",".join(e))
    # preset
    p = C.get("presets/Rays/TBM960_Nez/config/aircraft.cfg", []); d = {k.lower(): v for s, k, v in p if s == "FLTSIM.0"}; dit(d.get("title") and d.get("isuserselectable") == "1", "preset : titre %s, choisissable" % d.get("title"))
    dit("common/panel/panel.cfg" in C, "panel.cfg present, sans lui l'avion n'est pas montre")
    # vignettes
    try:
        from PIL import Image
        T = {"thumbnail.png": (720, 344), "thumbnail_button.png": (830, 260), "thumbnail_side.png": (930, 340), "thumbnail_variation.png": (660, 300)}
        v = [p for p in tous if os.path.basename(p) in T]; dit(v and all(Image.open(p).size == T[os.path.basename(p)] for p in v), "%d vignettes aux tailles demandees" % len(v))
        dit(Image.open(os.path.join(PAQUET, "PackageDefinitions", NOM, "ContentInfo", "Thumbnail.jpg")).size == (360, 240), "vignette du paquet 360 x 240")
    except ImportError:
        print("       Pillow absent : tailles des vignettes non controlees")
    # textures de secours des livrees
    for n in [n for n in C if n.endswith("texture.cfg")]:
        d = os.path.join(RACINE, *n.split("/")[:-1]); r = [v for s, k, v in C[n] if k.lower().startswith("fallback")]
        dit(r and all(os.path.isdir(os.path.normpath(os.path.join(d, v))) for v in r), "%s : %d dossiers de secours trouves" % (n, len(r)))
    D = sorted(int(os.path.getmtime(b)) for a, b in A.items() if a.endswith(".xml") and os.path.basename(os.path.dirname(a)) == "model" and os.path.exists(b))
    dit(all(v - u >= 2 for u, v in zip(D, D[1:])), "dates des %d fichiers de comportements toutes differentes (identifiants d'animation)" % len(D))
    print("RESULTAT :", "tout est conforme" if ok else "au moins un controle a echoue"); return ok


if not SEUL:
    n = sum(copie(a, b) for a, b in attendus().items()); print("%d fichiers copies ou mis a jour" % n); dates()
sys.exit(0 if verifie() else 1)
