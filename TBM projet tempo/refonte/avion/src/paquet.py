# -*- coding: utf-8 -*-
"""Paquet MSFS 2024 du nez du TBM 960 : met a jour les modeles et les textures du projet, puis verifie les liens entre fichiers.
python paquet.py <dossier du projet>            met a jour paquet\\PackageSources puis verifie
python paquet.py <dossier du projet> verifier   verifie seulement
Les reglages (cfg, xml, vignettes) du dossier paquet ne sont jamais modifies par ce script."""
import json, os, re, shutil, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verres_uv, noeuds_effets, allegement, anneaux, films, etiquettes_loin, cable_suspendu, ressorts, modeles_jeu, plein_format, champ_peaux, baie_issue, seuils, decoupe, grain_force, retouches

PROJET = os.path.abspath(sys.argv[1]); SEUL = len(sys.argv) > 2 and sys.argv[2] == "verifier"
PAQUET = os.path.join(PROJET, "paquet"); OBJET = "Rays_TBM960_Nez"; NOM = "rays-aircraft-tbm960-nez"; SOCIETE = "Rays"
RACINE = os.path.join(PAQUET, "PackageSources", "SimObjects", "Airplanes", OBJET)
MODULES = {"TBM960_Helice": "TBM960_HELICE", "TBM960_Capot": "TBM960_CAPOT", "TBM960_Moteur": "TBM960_MOTEUR", "TBM960_Train": "TBM960_TRAIN"}
for x in decoupe.MODELES:                                                         # fuselage, empennage, portes, cabine : quatre modules de meme origine (src/decoupe.py)
    if os.path.exists(os.path.join(PROJET, "model", x + ".xml")): MODULES[decoupe.DOSSIER[x]] = x
for m, x in (("Aile_Gauche", "AILE_GAUCHE"), ("Aile_Droite", "AILE_DROITE"), ("Train_Gauche", "TRAIN_GAUCHE"), ("Train_Droit", "TRAIN_DROIT"), ("Groupe_Parc", "GROUPE_PARC"), ("Poste", "POSTE"), ("Tablette", "TABLETTE")):      # ailes, train principal, groupe de parc et commandes du poste
    if os.path.exists(os.path.join(PROJET, "model", "TBM960_%s.xml" % x)): MODULES["TBM960_" + m] = "TBM960_" + x
CALES = tuple("TBM960_CALES_" + x for x in ("AVANT", "GAUCHE", "DROITE", "ZONES") if os.path.exists(os.path.join(PROJET, "model", "TBM960_CALES_%s.xml" % x)))
if CALES: MODULES["TBM960_Cales"] = CALES                                           # cales de roue : trois modeles et leurs zones de clic, un seul dossier de textures
PARTAGE = dict({"TBM960_" + m: "TBM960_Aile_Gauche" for m in ("Aile_Droite", "Train_Gauche", "Train_Droit")}, TBM960_Poste="TBM960_Fuselage", **{decoupe.DOSSIER[m]: "TBM960_Fuselage" for m in decoupe.MODELES[1:]})      # modules sans textures a eux : leur texture\\texture.cfg renvoie au dossier de l'aile gauche ou du fuselage
LIVREES = {"Blanc_Neutre": "texture.BLANC_NEUTRE", "Cone_Noir": "texture.CONE_NOIR", "Noir_Integral": "texture.NOIR_INTEGRAL"}
if os.path.isdir(os.path.join(PROJET, "texture.RAYSTUDIO_N530VX")): LIVREES["Raystudio_N530VX"] = "texture.RAYSTUDIO_N530VX"      # livree de l'utilisateur, d'apres son archive 4K
QUALITE = tuple(n + "_ALBD.png.xml" for n in ["TBM960_CAPOT", "TBM960_AILE", "TBM960_VOILURE", "TBM960_CONE"] + [decoupe.jeux().JEUX[l]["mat"] for l in decoupe.PEINTES if l in decoupe.jeux().JEUX])      # couleur des peintures : compression de haute qualite, deux fois plus lourde ; sinon plaques de teinte sur les grandes surfaces unies
ok = True
modeles = lambda m: [MODULES[m]] if isinstance(MODULES[m], str) else list(MODULES[m])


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


def images_des_matieres(j):
    """{matiere: images de ses canaux} d'un modele glTF"""
    def nom(x):
        T = j["textures"][x["index"]]; s = T.get("source", next((e["source"] for e in T.get("extensions", {}).values() if "source" in e), None)); return os.path.basename(j["images"][s]["uri"])
    def tout(d): return [(k, nom(v)) if k.endswith("Texture") else q for k, v in sorted(d.items()) if isinstance(v, dict) for q in ([None] if k.endswith("Texture") else tout(v))]
    return {m["name"]: tuple(q for q in tout(m) if q) for m in j.get("materials", [])}


def images(modele):
    im = set()
    for g in lods(modele):
        j = json.load(open(os.path.join(PROJET, "model", g), encoding="utf-8")); im |= {os.path.basename(i["uri"]) for i in j.get("images", [])}
    return sorted(im)


def peintes():
    """reglages des textures de peinture, dans le dossier commun et dans chaque livree"""
    return [os.path.join(PROJET, t, f) for t in ["texture"] + sorted(LIVREES.values()) for f in QUALITE if os.path.exists(os.path.join(PROJET, t, f))]


GRAIN = dict(NORM='<BitmapSlot>MTL_BITMAP_DETAILNORMAL</BitmapSlot><UserFlags Type="_DEFAULT">+QUALITYHIGH+NOREDUCTION</UserFlags>', COMP='<BitmapSlot>MTL_BITMAP_DETAIL_METAL_ROUGH_AO</BitmapSlot><UserFlags Type="_DEFAULT">+QUALITYHIGH</UserFlags><ForceNoAlpha>true</ForceNoAlpha>',
             ALBD="<BitmapSlot>MTL_BITMAP_DETAILDIFFUSE</BitmapSlot>")               # grains fins repetes : memes fiches que refonte/outils/installe_commun.py, que l'exportateur officiel appauvrit a chaque export


def grains():
    """fiche -> texte voulu, pour les images de grain fin du dossier commun"""
    d = os.path.join(PROJET, "texture"); return {os.path.join(d, f): "<BitmapConfiguration>%s</BitmapConfiguration>" % GRAIN[f[-12:-8]] for f in sorted(os.listdir(d)) if f.startswith("TBM960_DETAIL_") and f.endswith(".png.xml") and f[-12:-8] in GRAIN}


def qualite():
    """option QUALITYHIGH du SDK sur les textures de peinture, fiches des grains fins ; sans effet si elles y sont deja"""
    n = 0
    for p, y in grains().items():
        if open(p, encoding="utf-8").read().strip() != y: open(p, "w", encoding="utf-8", newline="\n").write(y); n += 1
    for p in peintes():
        x = open(p, encoding="utf-8").read()
        if "QUALITYHIGH" not in x:
            y = x.replace("</BitmapSlot>", "</BitmapSlot><UserFlags Type=\"_DEFAULT\">+QUALITYHIGH</UserFlags>", 1); assert y != x, p; open(p, "w", encoding="utf-8", newline="\n").write(y); n += 1
    return n


def attendus():
    """Fichier du projet -> fichier du paquet, pour tout ce qui vient de model et de texture."""
    L = {}
    for m, x in ((m, x) for m in MODULES for x in modeles(m)):
        d = os.path.join(RACINE, "attachments", SOCIETE, m); L[modeles_jeu.source(PROJET, x + ".xml")] = os.path.join(d, "model", x + ".xml")
        for g in lods(x):
            for f in (g, json.load(open(os.path.join(PROJET, "model", g), encoding="utf-8"))["buffers"][0]["uri"]):
                L[modeles_jeu.source(PROJET, f)] = os.path.join(d, "model", f)
        for t in images(x):
            for f in (t, t + ".xml"):
                k, b = os.path.join(PROJET, "texture", f), os.path.join(RACINE, "attachments", SOCIETE, PARTAGE.get(m, m), "texture", f)
                while L.get(k, b) != b: k = os.path.join(os.path.dirname(k), ".", f)      # une image citee par deux groupes de modules (la tole : fuselage et aile) va dans les deux : meme fichier, ecrit autrement
                L[k] = b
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
        if a.endswith(".xml") and os.path.basename(os.path.dirname(a)) in ("model", "model_jeu") and os.path.exists(b):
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
    regle = re.compile(r"^(common/(config/[a-z_]+\.cfg|navigation_graph/navigation_graph_pilot\.cfg|model/(model\.cfg|exterior\.xml|interior\.xml|TBM960_ORIGINE\.gltf)|panel/panel\.cfg|panel/panel\.xml|sound/[\w.]+|thumbnail/thumbnail_shape\.png)|presets/Rays/(TBM960_Nez|TBM960_Sons930(?=/))/(config/[a-z_]+\.cfg|sound/[\w.]+|panel/panel\.(cfg|xml)|thumbnail/thumbnail(_button|_side|_variation)?\.png)|attachments/Rays/\w+/config/[a-z_]+\.cfg|attachments/Rays/\w+/panel/panel\.cfg|attachments/Rays/\w+/texture/texture\.cfg|attachments/Rays/\w+/effects/\w+\.fx|liveries/Rays/\w+/(livery\.cfg|texture/texture\.cfg|thumbnail/thumbnail(_button|_side)?\.png))$")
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
    listes = sorted(n for n in C if n.endswith("attached_objects.cfg")); octets = lambda n: open(os.path.join(RACINE, *n.split("/")), "rb").read()
    base_ = "presets/Rays/TBM960_Nez/config/attached_objects.cfg"; memes = [n for n in listes if n != base_ and n.startswith("presets/")]      # autre variante du meme avion : memes pieces, une seule chargee a la fois
    dit(all(octets(n) == octets(base_) for n in memes), "%d autre(s) variante(s) avec exactement les memes pieces" % len(memes))
    for n in [n for n in listes if n not in memes]:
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
                if a["alias"] == "TBM960_HELICE": dit(a.get("always_execute_model_behavior") == "1", "TBM960_HELICE : automatisme actif meme helice cachee")
                if a["alias"].startswith("TBM960_CALES"): dit(a.get("always_execute_model_behavior") == "1", "%s : comportements actifs meme cales cachees" % a["alias"])
                if a.get("attach_to_node"):                                       # le noeud appartient au modele du fichier cfg : modele commun pour un preset, modele du module pour une piece rattachee ; il faut l'y trouver a tous les niveaux
                    N_ = {g: [x["name"] for x in json.load(open(os.path.join(PROJET, "model", g), encoding="utf-8"))["nodes"]] for x_ in modeles(n.split("/")[2]) for g in lods(x_)} if n.startswith("attachments/") else {"modele commun": [x["name"] for x in json.load(open(os.path.join(RACINE, "common", "model", "TBM960_ORIGINE.gltf"), encoding="utf-8"))["nodes"]]}
                    dit(all(a["attach_to_node"] in l for l in N_.values()), "%s : noeud %s present dans %s" % (a["alias"], a["attach_to_node"], "les %d niveaux du module" % len(N_) if len(N_) > 1 else "le modele commun"))
            if a["alias"] in alias:
                dit(False, "alias en double : " + a["alias"])
            alias[a["alias"]] = r
    for m in MODULES:                                                              # chaque modele du projet est accroche a l'avion, et chaque module sans textures sait ou les trouver
        dit(any(r.rstrip("/").endswith("/" + m) for r in alias.values()), "%s : module accroche a l'avion" % m) if m != "TBM960_Moteur" else None
        if m in PARTAGE: dit("attachments/Rays/%s/texture/texture.cfg" % m in C, "%s : textures de %s" % (m, PARTAGE[m]))
        tex = {os.path.basename(b) for a, b in A.items() if "/" + PARTAGE.get(m, m) + "/texture/" in rel(b)}; im = {i for x in modeles(m) for i in images(x)}; dit(im <= tex, "%s : %d images trouvees" % (m, len(im)))
    # volumes de collision : a jour, presents a tous les niveaux de chaque piece exterieure
    K = modeles_jeu.compte(PROJET); dit(modeles_jeu.a_jour(PROJET), "volumes de collision a jour avec les modeles"); dit(K and all(K.values()) and {f for f in K} == {g for m in modeles_jeu.vol.CONNUS for g in lods(m)}, "%d modeles avec leurs volumes de collision, %d volumes au total" % (len(K), sum(K.values())))
    # une matiere appelle les memes images dans tous les modeles et a tous les niveaux : un modele refait sans ses images serait gris dans le jeu
    V = {}
    for g in [g for m in MODULES for x in modeles(m) for g in lods(x)]:
        for nom, im in images_des_matieres(json.load(open(os.path.join(PROJET, "model", g), encoding="utf-8"))).items(): V.setdefault(nom, {}).setdefault(im, []).append(g)
    differ = {n_: {str(k): len(v) for k, v in L.items()} for n_, L in V.items() if len(L) > 1}; dit(not differ, "%d matieres : memes images partout ou elles servent %s" % (len(V), differ or ""))
    # l'etat des cales du simulateur n'est remis a zero que par le module des cales : une remise a zero ailleurs les ferait disparaitre des qu'on les pose
    if "TBM960_Cales" in MODULES:
        fautifs = [rel(q) for q in tous if q.lower().endswith(".xml") and "/TBM960_Cales/" not in "/" + rel(q) and re.search(r"(&gt;|>)\s*(A:COVER ON:0|K:2:COVER_SET)", open(q, encoding="utf-8").read())]
        dit(not fautifs, "etat des cales : aucun autre fichier ne l'ecrit %s" % (fautifs or ""))
    # noeuds cites par le moteur
    E = dict(((s, k.lower()), v) for s, k, v in C.get("common/config/engines.cfg", []))
    m = re.match(r"SimAttachmentAlias:(\w+)\s*#\s*Nodes:(.+)", E.get(("PROPELLER", "prop_node.0"), "")); dit(m, "prop_node.0 ecrit avec l'alias de l'helice")
    if m:
        dit(m.group(1) in alias, "alias %s connu" % m.group(1)); noeuds = [x.strip() for x in m.group(2).split(",")]
        for g in lods("TBM960_HELICE"):
            N = json.load(open(os.path.join(PROJET, "model", g), encoding="utf-8"))["nodes"]; R = {n["name"]: n for n in N}
            M = [n for n in R if "mesh" in R[n] and n != "CONE_OMBRE"]      # CONE_OMBRE : cone d'ombre, immobile ; au dernier niveau le cone est fondu dans PROP_DETAIL_MESH
            dit((all(n in R for n in noeuds) or not g.endswith("LOD0.gltf")) and all(n in noeuds and "rotation" not in R[n] for n in M), "%s : tous les maillages tournants sont cites, axe Z vers le nez (%s)" % (g, ", ".join(M)))
    # loi de la manette et tables de couple : format, croissance, bornes, dix points au plus
    v = E.get(("TURBINEENGINEDATA", "corrected_commanded_ne_table"))
    if dit(v, "loi de la manette presente"):
        arg, val = [[[float(x) for x in b.split(",")] for b in m_.split(" : ")] for m_ in v.split(" :: ")]; dit(len(arg) == 3 and len(val) == len(arg[0]) * len(arg[1]) and all(len(l) == len(arg[2]) for l in val), "loi de la manette : %d altitudes x %d Mach x %d positions" % tuple(len(x) for x in arg))
        dit(all(x < y for a_ in arg for x, y in zip(a_, a_[1:])) and arg[0][0] == -2000 and arg[0][-1] == 50000 and arg[1][0] == 0 and arg[1][-1] == 1 and arg[2][0] == -.25 and 1 < arg[2][-1] <= 1.1, "loi de la manette : arguments croissants, bornes acceptees par le jeu (plus larges, il ignore la table : mesure du 24/12/2026)")
    for t_ in ("rpm_on_tp_torque_table", "n1_to_shaft_torque_table", "n1_to_oil_pressure_table", "density_on_torque_table"):
        v = [w for (s_, k_), w in E.items() if k_ == t_]; c = [[float(y) for y in x.split(":")] for x in v[0].split(",")] if v else []; dit(len(v) == 1 and 2 <= len(c) <= (47 if "oil" in t_ else 10) and all(x[0] < y[0] for x, y in zip(c, c[1:])), "%s : %d points croissants" % (t_, len(c)))
    dit(E.get(("PROPELLER", "beta_forced_prop_pitch_rate")) == "0" and float(E.get(("PROPELLER", "minimum_on_ground_beta"), 99)) <= 10, "angle impose sans retard, petit pas au sol sous les 11 degres de HELICE_REGIME")
    # feux des pieces rattachees : effet present dans le meme module, noeud et maillage presents dans le modele le plus detaille
    for n, l in C.items():
        if n.startswith("attachments/") and n.endswith("systems.cfg"):
            m = n.split("/")[2]; N = {x["name"]: x for x in json.load(open(os.path.join(PROJET, "model", lods(modeles(m)[0])[0]), encoding="utf-8"))["nodes"]}
            for s, k, v in l:
                if k.startswith("lightdef"):
                    d = dict(x.strip().split(":", 1) for x in v.split("#")); dit(os.path.exists(os.path.join(RACINE, "attachments", SOCIETE, m, "effects", d["EffectFile"] + ".fx")) or d["EffectFile"].startswith("LIGHT_ASOBO"), "%s : effet %s" % (d["Name"], d["EffectFile"]))
                    e = d.get("EmMesh"); dit(d["Node"] in N and (e is None or "mesh" in N.get(e, {})), "%s : noeud %s et maillage %s dans le modele" % (d["Name"], d["Node"], e or "(materiau LIGHTS)"))
                    if e and d.get("EmMeshMaterialName"):                          # le materiau que l'effet allume est bien celui de la piece
                        G_ = json.load(open(os.path.join(PROJET, "model", lods(modeles(m)[0])[0]), encoding="utf-8")); M_ = {G_["materials"][q["material"]]["name"] for q in G_["meshes"][N[e]["mesh"]]["primitives"] if "material" in q} if "mesh" in N.get(e, {}) else set()
                        dit(d["EmMeshMaterialName"] in M_, "%s : materiau %s sur %s" % (d["Name"], d["EmMeshMaterialName"], e))
                    ix = int(d.get("Index", 1)); ty = {"5": "LANDING", "6": "TAXI", "3": "NAV", "2": "STROBE", "1": "BEACON", "8": "WING", "7": "RECOGNITION", "9": "LOGO"}[d["Type"]]; dit(sum(s == "ELECTRICAL" and k.startswith("circuit") and "CIRCUIT_LIGHT_" + ty in v for s, k, v in C.get("common/config/systems.cfg", [])) >= ix, "%s : il y a bien %d circuit(s) de ce type" % (d["Name"], ix)) if ix > 1 else None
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
    titres = []
    for n_ in sorted(os.listdir(os.path.join(RACINE, "presets", "Rays"))):
        p = C.get("presets/Rays/%s/config/aircraft.cfg" % n_, []); d = {k.lower(): v for s, k, v in p if s == "FLTSIM.0"}; dit(d.get("title") and d.get("isuserselectable") == "1", "preset %s : titre %s, choisissable" % (n_, d.get("title"))); titres.append(d.get("title"))
    dit(len(set(titres)) == len(titres), "%d preset(s), titres tous differents" % len(titres))
    dit("common/panel/panel.cfg" in C, "panel.cfg present, sans lui l'avion n'est pas montre")
    # vignettes
    try:
        from PIL import Image
        T = {"thumbnail.png": (720, 344), "thumbnail_button.png": (830, 260), "thumbnail_side.png": (930, 340), "thumbnail_variation.png": (660, 300)}
        v = [p for p in tous if os.path.basename(p) in T]; dit(v and all(Image.open(p).size == T[os.path.basename(p)] for p in v), "%d vignettes aux tailles demandees" % len(v))
        dit(Image.open(os.path.join(PAQUET, "PackageDefinitions", NOM, "ContentInfo", "Thumbnail.jpg")).size == (360, 240), "vignette du paquet 360 x 240")
    except ImportError:
        print("       Pillow absent : tailles des vignettes non controlees")
    # sons : chaque fichier cite existe, aucun wav inutile
    for q in [os.path.join(RACINE, "common", "sound", "sound.xml")] + [os.path.join(RACINE, "presets", "Rays", n_, "sound", "sound.xml") for n_ in sorted(os.listdir(os.path.join(RACINE, "presets", "Rays")))]:
        if not os.path.exists(q):
            continue
        cites = set(re.findall(r'FileName="(\w+)"', open(q, encoding="utf-8").read())); la = {f[:-4] for f in os.listdir(os.path.dirname(q)) if f.endswith(".wav")}
        dit(cites and cites == la, "%d sons cites, tous presents, aucun en trop %s" % (len(cites), sorted(cites ^ la) or ""))
        x_ = open(q, encoding="utf-8").read(); mp = re.findall(r'<MainPackage Name="(\w+)"/>', x_)
        dit(len(mp) == 1 and os.path.exists(os.path.join(os.path.dirname(q), mp[0] + ".PC.PCK")), "paquet de sons principal declare : sans lui, le jeu ne joue aucun de nos wav (essaye le 24/12/2026)")
        pris = re.findall(r'WwiseEvent="(custom_\w+?)_(\d\d)"', x_); dit(len(set(pris)) == len(pris) and all(1 <= int(k) <= 12 for _, k in pris), "%d emplacements de sons, tous entre 01 et 12 et differents (au-dela de 12 le son est muet)" % len(pris))
    # ecrans : la page citee est emballee, la vitre existe dans le modele qui porte le panneau
    D = open(os.path.join(PAQUET, "PackageDefinitions", NOM + ".xml"), encoding="utf-8").read()
    G = {o.replace("\\", "/"): a.replace("\\", "/") for a, o in re.findall(r"<Type>Copy</Type>.*?<AssetDir>([^<]+)</AssetDir>\s*<OutputDir>([^<]+)</OutputDir>", D, re.S)}
    for n in [n for n in C if n.endswith("panel.cfg")]:
        t = open(os.path.join(RACINE, *n.split("/")), encoding="utf-8").read(); pages = re.findall(r"(?m)^\s*htmlgauge\d+\s*=\s*([^?,\s]+)", t); vitres = [v for v in re.findall(r"(?m)^\s*texture\s*=\s*(\S+)", t) if v != "NO_TEXTURE"]
        if not pages: continue
        for p in sorted(set(pages)):
            d, f = os.path.split("html_ui/Pages/VCockpit/Instruments/" + p); a = G.get(d + "/"); dit(a and os.path.exists(os.path.join(PAQUET, a, f)), "%s : page %s emballee" % (n, f))
        if n.startswith("attachments/"):
            m = n.split("/")[2]; noms = {x["name"] for x_ in modeles(m) for x in json.load(open(os.path.join(PROJET, "model", lods(x_)[0]), encoding="utf-8")).get("materials", [])}
            dit(vitres and set(vitres) <= noms, "%s : %d vitres d'ecran trouvees dans le modele %s" % (n, len(vitres), sorted(set(vitres) - noms) or ""))
    vus_ = {}
    for n in [n for n in C if n.endswith("panel.cfg")]:                           # textes peints (immatriculation) : numero unique dans tout l'avion, matiere presente dans le modele du module
        for s, k, v in C[n]:
            if s.startswith("VPAINTING") and k.lower() == "texture":
                dit(s not in vus_, "%s [%s] : numero unique dans l'avion %s" % (n, s, vus_.get(s, ""))); vus_[s] = n; m = n.split("/")[2] if n.startswith("attachments/") else None
                if m: L_ = [g for x_ in modeles(m) for g in lods(x_)[:4]]; M_ = [g for g in L_ if v not in {q["name"] for q in json.load(open(os.path.join(PROJET, "model", g), encoding="utf-8")).get("materials", [])}]; dit(not M_, "%s [%s] : matiere %s dans les %d premiers niveaux %s" % (m, s, v, len(L_), M_ or ""))
    # textures de secours des livrees
    for n in [n for n in C if n.endswith("texture.cfg")]:
        d = os.path.join(RACINE, *n.split("/")[:-1]); r = [v for s, k, v in C[n] if k.lower().startswith("fallback")]
        dit(r and all(os.path.isdir(os.path.normpath(os.path.join(d, v))) for v in r), "%s : %d dossiers de secours trouves" % (n, len(r)))
    u = max(verres_uv.traite(os.path.join(PROJET, "model", g), False)[1] for m in MODULES for x in modeles(m) for g in lods(x)); dit(u <= verres_uv.LIMITE, "vitres et lampes : coordonnees de texture petites (au plus %.1f)" % u)
    Z = peintes(); z = [os.path.basename(p) for p in Z if "+QUALITYHIGH</UserFlags>" not in open(p, encoding="utf-8").read()]; dit(Z and not z, "%d textures de peinture en haute qualite %s" % (len(Z), z[:4] or "")); z = [os.path.basename(p) for p, y in grains().items() if open(p, encoding="utf-8").read().strip() != y]; dit(not z, "%d fiches de grain fin %s" % (len(grains()), z[:4] or ""))
    for n_, d_ in (("dossier model", os.path.join(PROJET, "model")), ("paquet", os.path.join(RACINE, "attachments"))): c_, i_ = grain_force.pose(d_, False); dit(not c_ and not i_, "force des grains fins posee partout, %s %s" % (n_, i_ or ""))
    m_ = retouches.manquants(PROJET); dit(not m_, "comportements poses a la main (depart de l'helice, usure, efforts, vibrations) presents %s" % (("; perdus : %s ; lancer src/retouches.py pose" % ", ".join(m_)) if m_ else ""))
    D = sorted(int(os.path.getmtime(b)) for a, b in A.items() if a.endswith(".xml") and os.path.basename(os.path.dirname(a)) in ("model", "model_jeu") and os.path.exists(b))
    dit(all(v - u >= 2 for u, v in zip(D, D[1:])), "dates des %d fichiers de comportements toutes differentes (identifiants d'animation)" % len(D))
    print("RESULTAT :", "tout est conforme" if ok else "au moins un controle a echoue"); return ok


if not SEUL:
    for n_, e_ in allegement.pose(os.path.join(PROJET, "model")).items(): dit(not e_.startswith("A REFAIRE"), "%s : %s" % (n_, e_))
    for l in anneaux.tout(os.path.join(PROJET, "model")): print("image recalee sur les niveaux eloignes :", l)
    print("%d noeuds d'aide remis dans les modeles (echappements, appui des cales avant)" % sum(noeuds_effets.tout(os.path.join(PROJET, "model")).values()))
    for l in films.tout(os.path.join(PROJET, "model")): print("films poses sur la tole :", l)
    print(etiquettes_loin.tout(os.path.join(PROJET, "model")))
    for l in cable_suspendu.tout(os.path.join(PROJET, "model")): print(l)
    for l in baie_issue.tout(os.path.join(PROJET, "model")): print(l)
    for l in champ_peaux.tout(os.path.join(PROJET, "model")): print("boite au repos elargie :", l)
    for l in plein_format.tout(os.path.join(PROJET, "model")): print(l)
    grain_force.pose(os.path.join(PROJET, "model"))                              # force des grains fins, que l'exportateur officiel n'ecrit pas : apres les etapes qui touchent aux modeles, avant les copies de model_jeu
    ressorts.tout(PROJET)
    print("%d fiches de peinture ou de grain fin remises en haute qualite" % qualite())
    print("%d vitres et lampes : coordonnees de texture remises au propre" % sum(verres_uv.traite(os.path.join(PROJET, "model", g), True)[0] for m in MODULES for x in modeles(m) for g in lods(x)))
    for l in seuils.tout(os.path.join(PROJET, "model")): print(l)                 # en dernier : les etapes ci-dessus ajoutent quelques sommets
    print(modeles_jeu.tout(PROJET))
    n = sum(copie(a, b) for a, b in attendus().items()); print("%d fichiers copies ou mis a jour" % n); dates()
sys.exit(0 if verifie() else 1)
