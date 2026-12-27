# -*- coding: utf-8 -*-
"""Controle des comportements et des extraits de configuration, sans le simulateur.
python verifier_integration.py <dossier du projet> [dossier ModelBehaviorDefs du SDK]

1. XML bien forme, gabarits, fonctions et noms de parametres connus du SDK installe
2. noeuds et animations cites presents dans les glTF, a chaque niveau ou ils servent
3. calculs RPN executes sur des cas types (portes, bouchon, affichage du moteur, calage des pales)
4. seuils d'affichage compares a la courbe de sommets de la documentation
5. extraits .cfg : alias, noeuds et cles obligatoires"""
import glob, json, os, re, sys
import xml.etree.ElementTree as ET
sys.dont_write_bytecode = True

P = sys.argv[1]; SDK = sys.argv[2] if len(sys.argv) > 2 else "C:/MSFS 2024 SDK/ModelBehaviorDefs"
M = os.path.join(P, "model"); fautes = []
for q in (os.path.join(os.path.dirname(os.path.realpath(__file__)), "poste"), os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "..", "poste", "outils")):      # le poste emploie les gabarits de haut niveau, qui fabriquent leurs noms de parametres : il faut les developper pour les verifier
    if os.path.exists(os.path.join(q, "developpe.py")): sys.path.append(q); break


def dit(ok, texte):
    print("%-6s %s" % ("ok" if ok else "ECHEC", texte))
    if not ok:
        fautes.append(texte)


DEVELOPPE = any(os.path.exists(os.path.join(q, "developpe.py")) for q in sys.path); DYNAMIQUES = {"ASOBO_CT_Simple_Interaction_Template": ("ON_EVENT", "ON_RELEASE", "ON_EVENT_INC", "ON_EVENT_DEC")}      # noms fabriques par le gabarit lui-meme

# ---------------------------------------------------------------- SDK
textes = [open(f, encoding="utf-8", errors="replace").read() for f in glob.glob(SDK + "/Asobo_EX1/**/*.xml", recursive=True)]
SDK_TOUT = "\n".join(textes)
GABARITS = set(re.findall(r'<Template Name="([^"]+)"', SDK_TOUT)) | set(re.findall(r"<TemplateAlias>\s*([^<\s]+)\s*</TemplateAlias>", SDK_TOUT)); FONCTIONS = set(re.findall(r'<ParametersFn Name="([^"]+)"', SDK_TOUT))
DEFINITIONS = {}
for t, n, corps in re.findall(r'<(Template|ParametersFn) Name="([^"]+)"(.*?)</\1>', SDK_TOUT, re.S):
    DEFINITIONS[n] = DEFINITIONS.get(n, "") + corps
for n, cible in re.findall(r'<Macro Name="([^"]+)">([^<]+)</Macro>', SDK_TOUT):      # un gabarit peut en appeler un autre par une macro
    if cible in DEFINITIONS:
        DEFINITIONS.setdefault(n, cible)
dit(len(GABARITS) > 0 and len(FONCTIONS) > 0, "SDK lu : %d gabarits, %d fonctions de parametres" % (len(GABARITS), len(FONCTIONS)))


def mots_connus(gabarit):
    """Tous les mots des definitions atteintes depuis ce gabarit : un parametre absent de cette liste serait ignore."""
    vus, reste, mots = set(), [gabarit], set()
    for corps in re.findall(r'<UseTemplate Name="%s">(.*?)</UseTemplate>' % re.escape(gabarit), SDK_TOUT, re.S):      # parametres que le SDK donne lui-meme a ce gabarit
        mots |= set(re.findall(r"<([A-Z][A-Z0-9_]*)[\s/>]", corps))
    while reste:
        n = reste.pop()
        if n in vus or n not in DEFINITIONS:
            continue
        vus.add(n); m = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", DEFINITIONS[n])); mots |= m; reste += [x for x in m if x in DEFINITIONS]
    return mots


# ---------------------------------------------------------------- glTF
def gltf(nom):
    return json.load(open(os.path.join(M, nom), encoding="utf-8"))


def contenu(nom):
    g = gltf(nom); return {n.get("name") for n in g["nodes"]}, {a.get("name") for a in g.get("animations", [])}, \
        sum(g["accessors"][p["attributes"]["POSITION"]]["count"] for m in g.get("meshes", []) for p in m["primitives"])


def plancher(sommets):
    """Taille minimale a l'ecran imposee par le simulateur pour ce nombre de sommets, en % de la hauteur."""
    x, y = [0, 2500, 5000, 30000, 60000, 150000, 250000, 500000], [0, 1, 2, 12, 24, 60, 100, 141]
    for i in range(1, len(x)):
        if sommets <= x[i]:
            return y[i - 1] + (y[i] - y[i - 1]) * (sommets - x[i - 1]) / (x[i] - x[i - 1])
    return 141.0


# ---------------------------------------------------------------- RPN
def rpn(code, v):
    pile = []
    for t in re.findall(r"\([^)]*\)|[^\s()]+", code):
        if t[0] == "(":
            k = t[1:-1].split(",")[0].strip(); pile.append(float(v.get(k, 0)))
        elif re.fullmatch(r"-?\d+(\.\d+)?", t):
            pile.append(float(t))
        elif t == "!":
            pile.append(float(not pile.pop()))
        elif t == "dnor":
            pile.append(pile.pop() % 360)
        else:
            b, a = pile.pop(), pile.pop()
            pile.append(float({"+": a + b, "-": a - b, "*": a * b, ">": a > b, "<": a < b, ">=": a >= b, "<=": a <= b, "and": bool(a) and bool(b), "or": bool(a) or bool(b), "max": max(a, b), "min": min(a, b)}[t]))
    assert len(pile) == 1, "pile non vide : " + code
    return pile[0]


# ---------------------------------------------------------------- fichiers des modeles
NOEUD = ("IN_BASE_NAME", "NODE_ID", "NODE_VISIBLE_AT_HIGH_RPM", "NODE_VISIBLE_AT_LOW_RPM", "FX_NODE"); par_id = {}
for f in sorted(glob.glob(M + "/*.xml")):
    nom = os.path.basename(f)[:-4]; r = ET.parse(f).getroot(); print("\n== " + nom)
    dit(r.tag == "ModelInfo" and bool(re.fullmatch(r"\{[0-9a-f-]{36}\}", r.get("guid", ""))), "racine ModelInfo et identifiant")
    niv = [(float(l.get("minSize")), l.get("ModelFile")) for l in r.find("LODS")]; c = [contenu(n) for _, n in niv]
    dit(all(a[0] > b[0] for a, b in zip(niv, niv[1:])), "%d niveaux, seuils decroissants" % len(niv))
    for (s, n), (_, _, q) in zip(niv, c):
        print("       %-28s seuil %5.1f %%  sommets %7d  plancher du simulateur %5.1f %%" % (n, s, q, plancher(q)))
    b = r.find("CompileBehaviors"); dit(b is not None and b.get("version") == "2", "CompileBehaviors version 2")
    for i in b.findall("Include"):
        dit(os.path.exists(os.path.join(SDK, i.get("ModelBehaviorFile").replace("\\", "/"))), "inclusion " + i.get("ModelBehaviorFile"))
    clics = any("Interact" in u.get("Name") for u in b.iter("UseTemplate")); regle = [u for u in b.iter("UseParametersFn") if u.get("Name") == "ASOBO_Configure_Global_Parameters"]
    if clics: dit(len(regle) == 1 and b.find("Component").get("ID") == "CONFIG", "reglages communs des interactions avant les gabarits de clic (sans eux, le compilateur refuse le fichier)")
    ids = [k.get("ID") for k in b.findall("Component")]; dit(len(ids) == len(set(ids)), "composants : " + ", ".join(ids))
    if DEVELOPPE: import developpe; k, d, _ = developpe.charge(f); dit(not d.notes, "gabarits developpes comme le fait le simulateur : %d remarque(s) %s" % (len(d.notes), d.notes[:3] or ""))
    for u in b.iter("UseParametersFn"):
        dit(u.get("Name") in FONCTIONS, "fonction " + u.get("Name"))
    for k in b.findall("Component"):
        for u in k.findall("UseTemplate"):
            p = {e.tag: (e.text or "").strip() for e in u}; par_id[(nom, p.get("COMPONENT_ID", k.get("ID")))] = p; connus = mots_connus(u.get("Name")); inconnus = [t for t in p if t not in connus and not re.fullmatch(r"FX_GRAPH_PARAM_\d+", t)]
            inconnus = [] if nom == "TBM960_POSTE" else [x for x in inconnus if x not in DYNAMIQUES.get(u.get("Name"), ())]; dit(u.get("Name") in GABARITS and not inconnus, "%s : %s, %d parametres%s" % (k.get("ID"), u.get("Name"), len(p), " ; inconnus : %s" % inconnus if inconnus else ""))
            for t in NOEUD:
                if t in p:
                    ou = [i for i, x in enumerate(c) if p[t] in x[0]]; loin = ("Visibility" in u.get("Name") or "Emissive" in u.get("Name") or nom == "TBM960_POSTE") and ou == list(range(len(ou)))      # piece retiree des niveaux lointains : plus rien a cacher
                    dit(0 in ou and (t not in ("NODE_ID", "FX_NODE") and not t.startswith("NODE_V") or len(ou) == len(c) or loin), "noeud %s : niveaux %s%s" % (p[t], ou, " (retire plus loin)" if loin and len(ou) < len(c) else ""))
            if "ANIM_NAME" in p:
                ou = [i for i, x in enumerate(c) if p["ANIM_NAME"] in x[1]]; dit(0 in ou, "animation %s : niveaux %s" % (p["ANIM_NAME"], ou))

# ---------------------------------------------------------------- logique
print("\n== Calculs")
G, D, H = par_id[("TBM960_CAPOT", "CAPOT_MOTEUR_GAUCHE")], par_id[("TBM960_CAPOT", "CAPOT_MOTEUR_DROIT")], par_id[("TBM960_MOTEUR", "HUILE_MOTEUR")]
V, W = (par_id[("TBM960_MOTEUR", c)]["VISIBILITY_CODE"] for c in ("VISIBILITE_COMPARTIMENT", "VISIBILITE_PUITS")); produites = {"L:1:" + p[k] for p in (G, D, H) for k in ("VAR_NAME", "PROGRESS_VAR_NAME")}
lues = {t for p in par_id.values() for k in ("SET_CONDITION", "RESET_CONDITION", "VISIBILITY_CODE") for t in re.findall(r"\((L:1:[^,)]+)", p.get(k, ""))}
produites |= {"L:1:TBM960_" + n for f in glob.glob("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/g3000/greffons/src/*.js") for n in re.findall(r'ecrireL\("(\w+)"', open(f, encoding="utf-8").read())}      # celles que nos ecrans ecrivent (automanette)
produites |= {"L:1:" + p[k] for p in par_id.values() for k in ("VAR_NAME", "PROGRESS_VAR_NAME") if p.get(k)} | {t for f in glob.glob(M + "/*.xml") for t in re.findall(r"\((?:>|&gt;)(L:1:[^,)]+)", open(f, encoding="utf-8").read())}; dit(lues - produites == {"L:1:TBM960_MOTEUR_TOUJOURS_VISIBLE"}, "variables lues sans etre produites : seulement le reglage TBM960_MOTEUR_TOUJOURS_VISIBLE %s" % sorted(lues - produites))


class Etat:
    """Copie simplifiee du gabarit de clic : une variable 0/1 sous condition, une position qui la suit a vitesse constante."""
    def __init__(s, **a):
        s.v = {"A:SIM ON GROUND": 1, "A:GENERAL ENG COMBUSTION:1": 0}; s.v.update(a)

    def clic(s, p):
        n = "L:1:" + p["VAR_NAME"]; nouveau = 0 if s.v.get(n) else 1
        if rpn(p.get("SET_CONDITION" if nouveau else "RESET_CONDITION") or "1", s.v):
            s.v[n] = nouveau
        return s

    def attend(s, t):
        for p in (G, D, H):
            q = "L:1:" + p["PROGRESS_VAR_NAME"]; but, x, d = s.v.get("L:1:" + p["VAR_NAME"], 0), s.v.get(q, 0), t * float(p["PROGRESS_PER_SECOND"])
            s.v[q] = min(x + d, but) if x < but else max(x - d, but)
        return s

    def position(s, p):
        return s.v.get("L:1:" + p["PROGRESS_VAR_NAME"], 0)

    def moteur(s):
        return bool(rpn(V, s.v))

    def puits(s):
        return bool(rpn(W, s.v))


dit(not Etat().moteur(), "tout ferme : moteur masque")
SORTI = {"A:GEAR CENTER POSITION": 100}
dit(Etat(**SORTI).puits() and not Etat(**SORTI).moteur() and not Etat(**{"A:GEAR CENTER POSITION": 0}).puits(), "capot ferme : le puits du train montre le moteur seulement train sorti")
e = Etat(**SORTI).clic(G).attend(1); dit(e.moteur() and not e.puits(), "porte ouverte et train sorti : le moteur n'est pas dessine deux fois")
e = Etat().clic(G).attend(1); dit(0 < e.position(G) < 1 and e.moteur(), "porte gauche a mi-course : moteur affiche")
e.clic(H).attend(4); dit(e.position(H) == 0 and e.position(G) == 1, "bouchon refuse tant que la porte gauche n'est pas ouverte a fond")
e.clic(H).attend(4); dit(e.position(H) == 1, "bouchon accepte ensuite")
e.clic(G).attend(4); dit(e.position(G) == 1, "porte gauche retenue tant que le bouchon est retire")
e.clic(H).attend(4).clic(G).attend(1); dit(0 < e.position(G) < 1 and e.moteur(), "fermeture : moteur visible jusqu'au bout")
e.attend(4); dit(e.position(G) == 0 and not e.moteur(), "porte refermee : moteur masque")
dit(Etat().clic(D).attend(4).moteur(), "porte droite seule : moteur affiche")
dit(Etat(**{"A:SIM ON GROUND": 0}).clic(G).attend(4).position(G) == 0, "en vol : portes bloquees")
dit(Etat(**{"A:GENERAL ENG COMBUSTION:1": 1}).clic(D).attend(4).position(D) == 0, "moteur en marche : portes bloquees")
dit(Etat(**{"A:PROP RPM:1": 60}).clic(D).attend(4).position(D) == 0, "helice encore en mouvement : portes bloquees")
e = Etat().clic(G).attend(4); e.v["A:GENERAL ENG COMBUSTION:1"] = 1; dit(e.clic(G).attend(4).position(G) == 0, "moteur en marche : une porte ouverte peut toujours se refermer")
dit(Etat(**{"L:1:TBM960_MOTEUR_TOUJOURS_VISIBLE": 1}).moteur(), "reglage TBM960_MOTEUR_TOUJOURS_VISIBLE : moteur affiche")
code = par_id[("TBM960_HELICE", "HELICE_CALAGE")]["ANIM_CODE"]; calc = [rpn(code, {"A:PROP BETA:1": b}) for b in (86.1, 38.4, 19.5, -9.3)]
dit([round(rpn(code, {"A:PROP BETA:1": b, "L:1:TBM960_BETA": f}), 1) for b, f in ((65, 86.1), (86.1, 40), (30, 11), (-9.3, 11))] == [3.9, 3.9, 60.0, 99.3], "image du calage : l'angle impose l'emporte en phase de drapeau, le simulateur ensuite")
dit([round(x, 1) for x in calc] == [3.9, 51.6, 70.5, 99.3], "image du calage pour 86,1 / 38,4 / 19,5 / -9,3 degres : %s" % ", ".join("%.1f" % x for x in calc))

# ---------------------------------------------------------------- extraits
print("\n== Extraits de configuration")


def cfg(nom):
    s, cle = {}, None
    for l in open(os.path.join(P, "integration", nom), encoding="ascii"):
        l = l.split(";")[0].strip()
        if l.startswith("["):
            cle = l[1:-1]; assert cle not in s, (nom, cle); s[cle] = {}
        elif "=" in l:
            a, b = l.split("=", 1); a = a.strip(); assert a not in s[cle], (nom, a); s[cle][a] = b.strip().strip('"')
    return s


av, mo, he = cfg("attached_objects_avion.cfg"), cfg("attached_objects_moteur.cfg"), cfg("engines_helice.cfg")["PROPELLER"]
alias = {s["alias"]: s for k, s in av.items() if k.startswith("SIM_ATT")}
for c in (av, mo):
    dit(c.get("Version") in ({"major": "1", "minor": "0"}, {"major": "1", "minor": "1"}) and all({"attachment_root", "attachment_file", "attach_to_model", "alias"} <= set(s) for k, s in c.items() if k != "Version"), "version et cles requises, %d objet(s) attache(s)" % (len(c) - 1))
dit(len(alias) >= 4 and all(os.path.exists(os.path.join(P, s["attachment_file"])) for s in alias.values()), "alias %s : fichiers presents" % ", ".join(alias))
j = mo["SIM_ATTACHMENT.0"]; n, a = re.search(r"'([^@']+)@([^']+)'", j["behavior_parameter.0"]).groups(); LOD0 = contenu("TBM960_MOTEUR_LOD0.gltf")
dit(n in LOD0[1] and a in alias and j["attach_to_node"] in LOD0[0], "jauge d'huile : animation %s de %s, noeud %s" % (n, a, j["attach_to_node"]))
obligatoires = "beta_feather beta_max beta_min defeathering_accumulators_available fixed_pitch_beta gear_reduction_ratio low_speed_theory_limit min_gov_rpm min_rpm_for_feather power_absorbed_cf prop_auto_feathering_available prop_feathering_available prop_tc propeller_blades propeller_diameter propeller_moi propeller_type".split()
dit(not set(obligatoires) - set(he), "[PROPELLER] : %d cles, les %d obligatoires y sont" % (len(he), len(obligatoires)))
a, n = re.fullmatch(r"SimAttachmentAlias:(\S+) # Nodes:(.+)", he["prop_node.0"]).groups(); hel = [contenu("TBM960_HELICE_LOD%d.gltf" % i)[0] for i in range(5)]
nn = [x.strip() for x in n.split(",")]; dit(a in alias and all(x in hel[0] for x in nn) and all(x in s for x in nn if x.endswith("_MESH") for s in hel), "prop_node : alias %s, noeuds %s presents dans le LOD0, maillages presents aux 5 niveaux" % (a, n))
t = open(os.path.join(P, "integration", "navigation_graph_preflight_extrait.cfg"), encoding="ascii").read(); vus = {k: p.get("IN_BASE_NAME") for (_, k), p in par_id.items()}
dit(all(vus.get(k) == b for k, b in re.findall(r"^mouserectLinked = (\w+):(\w+)\s*$", t, re.M)), "visite prevol : composants et noeuds connus")

# identifiants des noeuds : le compilateur refuse un modele entier des qu'un seul noeud n'a pas le sien
import json as _json, collections as _co
_m = _k = 0; _pb = []
for _d, _, _F in os.walk(os.path.join(P, "paquet", "PackageSources")):
    for _f in (x for x in _F if x.lower().endswith(".gltf")):
        _j = _json.load(open(os.path.join(_d, _f), encoding="utf-8")); _U = [(x.get("extensions") or {}).get("ASOBO_unique_id", {}).get("id") for x in _j.get("nodes", [])]; _m += 1; _k += len(_U)
        if "ASOBO_unique_id" in _j.get("extensionsUsed", []) or any(_U): _pb += ["%s : %s" % (_f, x.get("name")) for x, u in zip(_j["nodes"], _U) if not u] + ["%s : %s en double" % (_f, u) for u, c in _co.Counter(_U).items() if u and c > 1]
dit(_m > 0 and not _pb, "identifiants des noeuds : %d modeles, %d noeuds, %d defaut(s) %s" % (_m, _k, len(_pb), _pb[:4] or ""))

# maillages a os : le jeu deforme a partir de la position de repos des noeuds ; et il mesure la taille d'un module sur la sphere de son dernier niveau (vus dans le jeu le 24/12/2026)
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import numpy as _np, repos_os as _ro, plein_format as _pf
_A = os.path.join(P, "paquet", "PackageSources", "SimObjects", "Airplanes"); _os = [(os.path.basename(f), *x) for f in glob.glob(_A + "/*/attachments/*/*/model/*.gltf") for x in _ro.controle(f)]; _pb = [x[:2] for x in _os if x[3] > .1 or x[4] > .1]
dit(_os and not _pb, "maillages a os : %d, repos des os = liaison, %d defaut(s) %s" % (len(_os), len(_pb), _pb[:4] or ""))
_T, _F = {}, {}
import decoupe as _dc
for _x in glob.glob(_A + "/*/attachments/*/*/model/*.xml"):
    _L = re.findall(r'<LOD\s+(?:minSize="[\d.]+"\s+)?ModelFile="([^"]+)"', open(_x, encoding="utf-8").read())
    if len(_L) > 1:
        (_a, _z), (_c, _d) = (_pf.boite(_pf.Modele(os.path.join(os.path.dirname(_x), _f))) for _f in (_L[0], _L[-1])); _m = os.path.basename(_x)[:-4]
        if _dc.MESURE_COMMUNE and _m in _dc.MODELES: _F[_m] = (_a, _z, _c, _d)       # les quatre modules du fuselage se mesurent sur la boite du fuselage entier
        else: _T[_m] = _np.linalg.norm(_d - _c) / _np.linalg.norm(_z - _a)
if _F: _r = _np.linalg.norm(_np.max([v[1] for v in _F.values()], 0) - _np.min([v[0] for v in _F.values()], 0)); _T.update({m: _np.linalg.norm(v[3] - v[2]) / _r for m, v in _F.items()})
_pb = {k: round(float(v), 2) for k, v in _T.items() if not .85 <= v <= 1.18}
dit(_T and not _pb, "dernier niveau de detail a la taille du modele : %d modules, %d defaut(s) %s" % (len(_T), len(_pb), _pb or ""))

print("\nRESULTAT :", "tout est conforme" if not fautes else "%d ECHEC(S)\n  " % len(fautes) + "\n  ".join(fautes)); sys.exit(bool(fautes))
