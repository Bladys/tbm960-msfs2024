# -*- coding: utf-8 -*-
"""Ajoute les ailes et le train principal aux reglages du paquet : pieces rattachees, cales des roues principales, feux, effets, textures partagees, circuits, textes affiches.
python ailes_paquet.py <dossier du projet> <version>      a lancer une seule fois, quand les quatre modeles existent ; tout est verifie avant la premiere ecriture."""
import os, re, sys, glob, math, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zones_cales

PROJET, VERSION = os.path.abspath(sys.argv[1]), sys.argv[2]
PAQUET = os.path.join(PROJET, "paquet"); RACINE = os.path.join(PAQUET, "PackageSources", "SimObjects", "Airplanes", "Rays_TBM960_Nez"); PIECES = os.path.join(RACINE, "attachments", "Rays")
MODULES = (("TBM960_Aile_Gauche", "TBM960_AILE_GAUCHE"), ("TBM960_Aile_Droite", "TBM960_AILE_DROITE"), ("TBM960_Train_Gauche", "TBM960_TRAIN_GAUCHE"), ("TBM960_Train_Droit", "TBM960_TRAIN_DROIT"))
manque = [x for _, x in MODULES if not os.path.exists(os.path.join(PROJET, "model", x + ".xml"))]
if manque: raise SystemExit("modeles absents : " + ", ".join(manque))
ECRIT = {}                                                                       # fichier -> texte, ecrit seulement a la fin


def lit(p):
    s = ECRIT.get(p)
    if s is None: s = open(p, encoding="utf-8", newline="").read(); lit.fin[p] = "\r\n" if "\r\n" in s else "\n"; s = s.replace("\r\n", "\n")
    return s


lit.fin = {}


def remplace(p, a, b):
    s = lit(p); assert s.count(a) == 1, "%s : %d fois « %s »" % (os.path.relpath(p, PAQUET), s.count(a), a[:90]); ECRIT[p] = s.replace(a, b)


def valeur(p, nom, v):
    """change la valeur d'une cle ecrite une seule fois"""
    s = lit(p); r = re.compile(r"^(%s\s*=\s*).*$" % re.escape(nom), re.M); assert len(r.findall(s)) == 1, "%s : cle %s" % (os.path.relpath(p, PAQUET), nom); ECRIT[p] = r.sub(lambda m: m.group(1) + v, s)


def nouveau(p, s): assert not os.path.exists(p), "existe deja : " + p; ECRIT[p] = s; lit.fin[p] = "\r\n"


# ------------------------------------------------------------------ pieces accrochees a l'avion
pre = os.path.join(RACINE, "presets", "Rays", "TBM960_Nez", "config", "attached_objects.cfg"); s = lit(pre); n = 1 + max(int(x) for x in re.findall(r"^\[SIM_ATTACHMENT\.(\d+)\]", s, re.M)); assert "TBM960_AILE_GAUCHE" not in s, "les ailes sont deja declarees"
s = s.rstrip("\n") + "\n\n; ailes et train principal : quatre modeles, chacun avec ses niveaux de detail ; meme origine et meme decalage que le reste de l'avion\n; le puits de roue appartient a l'aile : il reste ferme quand le modele du train change de niveau\n"
for k, (m, x) in enumerate(MODULES): s += "[SIM_ATTACHMENT.%d]\nattachment_root=\"SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/%s/\"\nattachment_file=\"model/%s.xml\"\nattach_to_model=\"exterior\"\nattach_to_model_minsize=0\nattach_offset=0,0,-1.10\nalias=\"%s\"\n\n" % (n + k, m, x, x)
zones_cales.ecrit(os.path.join(PROJET, "model"))                                  # zones de clic des trois paires de cales : attachees a l'avion, pas aux jambes
s += "; zones de clic des cales : les cales elles-memes sont attachees aux jambes du train, et un clic peut se perdre sur une piece attachee a une autre\n[SIM_ATTACHMENT.%d]\nattachment_root=\"SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Cales/\"\nattachment_file=\"model/TBM960_CALES_ZONES.xml\"\nattach_to_model=\"exterior\"\nattach_to_model_minsize=0\nattach_offset=0,0,-1.10\nalways_execute_model_behavior=1\nalias=\"TBM960_CALES_ZONES\"\n" % (n + len(MODULES))
ECRIT[pre] = s.rstrip("\n") + "\n"

# ------------------------------------------------------------------ cales des roues principales, sur le tube coulissant de chaque jambe
for m, x, c, mot in (("TBM960_Train_Gauche", "GAUCHE", "G", "gauche"), ("TBM960_Train_Droit", "DROITE", "D", "droite")):
    nouveau(os.path.join(PIECES, m, "config", "attached_objects.cfg"), """; TBM 960 : cales de la roue principale %s
; Accrochees au tube coulissant : elles suivent l'essieu quand l'amortisseur s'enfonce, donc elles restent posees au sol contre le pneu
; attach_offset, en metres, depuis le noeud : 7,50 pouces plus bas que l'essieu (rayon du pneu avion pose), soit le point de contact avec le sol
; Elles ne se montrent que si le simulateur les dit en place, COVER ON:0 : voir model/TBM960_CALES_%s.xml

[Version]
major=1
minor=1

[SIM_ATTACHMENT.0]
attachment_root="SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Cales/"
attachment_file="model/TBM960_CALES_%s.xml"
attach_to_model="exterior"
attach_to_model_minsize=0
attach_to_node="COULISSE_%s"
attach_offset=0,-0.1905,0
attach_pbh=0,0,0
always_execute_model_behavior=1
alias="TBM960_CALES_%s"
""" % (mot, x, x, c, x))

# ------------------------------------------------------------------ feux du bout d'aile
FEUX = (("PhareAtterrissage", 5, 1, "TBM960_ATTERRISSAGE", "AILE_ATTERRISSAGE", "PHARE", "TBM960_AILE_PHARE"), ("PhareRoulage", 6, 1, "TBM960_ROULAGE", "AILE_ROULAGE", "ROULAGE", "TBM960_AILE_ROULAGE"), ("FeuNavigation", 3, 1, None, "AILE_NAV", None, None),
        ("FeuEclats", 2, 1, "LIGHT_ASOBO_StrobeSimple", "AILE_ECLATS", "ECLAT", "TBM960_AILE_ECLAT"), ("FeuReconnaissance", 7, 2, "LIGHT_ASOBO_BeaconTop", "AILE_RECONNAISSANCE", "RECONNAISSANCE", "TBM960_AILE_RECONNAISSANCE"))
EFFETS = {"TBM960_ATTERRISSAGE": ("Phare d'atterrissage du bout d'aile, Whelen Parmetheus Pro : 140 000 candelas avec ses trois modules [O Whelen] ; ici les deux modules serres, le module du milieu a son propre effet", 100000, 4, 18),
          "TBM960_ROULAGE": ("Phare de roulage : module du milieu du meme phare, verre strie qui etale le faisceau en largeur [O Whelen] ; intensite et angles estimes", 40000, 8, 45)}
for m, c, mot in (("TBM960_Aile_Gauche", "G", "Gauche"), ("TBM960_Aile_Droite", "D", "Droit")):
    t = """; TBM 960 : feux du bout de l'aile %s [O PIM 7.9.17 et 7.9.18]
; Chaque feu suit un noeud LUM_ du modele, place devant sa source, axe Z dans le sens de la lumiere [D] pages systems.cfg et Implementing Lights
; Index:1 : premier circuit de ce type dans common/config/systems.cfg ; Index:2 du type reconnaissance : CircuitReconnaissance, allume au sol par un comportement de l'aile gauche

[Version]
major = 1
minor = 1

[LIGHTS]
""" % ("gauche" if c == "G" else "droite")
    for k, (nom, ty, ix, eff, noeud, piece, mat) in enumerate(FEUX):
        if eff is None: eff, piece, mat = ("LIGHT_ASOBO_NavigationRed", "NAV_ROUGE", "TBM960_AILE_NAV_ROUGE") if c == "G" else ("LIGHT_ASOBO_NavigationGreen", "NAV_VERTE", "TBM960_AILE_NAV_VERTE")
        t += "lightdef.%d = Name:%s%s #Type:%d #Index:%d #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:%s #Node:LUM_%s_%s #PotentiometerIndex:1 #EmMesh:SAUMON_LUMIERE_%s_%s #EmMeshMaterialName:%s\n" % (k, nom, mot, ty, ix, eff, noeud, c, piece, c, mat)
    nouveau(os.path.join(PIECES, m, "config", "systems.cfg"), t)
    for e, (note, cd, a, b) in EFFETS.items():
        nouveau(os.path.join(PIECES, m, "effects", e + ".fx"), "; %s\n[Particle.0]\nX Scale=1.00,1.00\nY Scale=1.00,1.00\nFade In=0.75,0.75\nFade Out=0.75,0.75\n\n[ParticleAttributes.0]\nBlend Mode=2\nColor Start=245,249,255\nColor End=245,249,255\n\n[LightAttributes.0]\nType=spot\nSize=0.10\nRange=500\nIntensity=%d\nSoftness=0.35\nSpotInner=%d\nSpotOuter=%d\nVolumetric=1\nChannelInterior=1\nChannelExterior=1\n" % (note, cd, a, b))

# ------------------------------------------------------------------ textures : un seul dossier pour les quatre modeles
for m in ("TBM960_Aile_Droite", "TBM960_Train_Gauche", "TBM960_Train_Droit"): nouveau(os.path.join(PIECES, m, "texture", "texture.cfg"), "; memes images que l'aile gauche : ce module n'en a pas a lui [D] page texture.cfg, dossiers de secours\n[fltsim]\nfallback.1=..\\..\\TBM960_Aile_Gauche\\texture\n")
for f in sorted(glob.glob(os.path.join(RACINE, "liveries", "Rays", "*", "texture", "texture.cfg"))):
    s = lit(f).rstrip("\n"); assert "TBM960_Aile_Gauche" not in s, f; ECRIT[f] = s + "\nfallback.%d=..\\..\\..\\..\\attachments\\Rays\\TBM960_Aile_Gauche\\texture\n" % (1 + max(int(x) for x in re.findall(r"fallback\.(\d+)", s)))

# ------------------------------------------------------------------ circuits electriques, degivrage
sy = os.path.join(RACINE, "common", "config", "systems.cfg")
remplace(sy, "; feux a diodes du fuselage et eclairage de cabine : puissances estimees [E]\n", "; feux a diodes et eclairage de cabine : puissances estimees [E]\n")
remplace(sy, "consumer.8 = Name:ConsoCabine #Voltage:24 #Wattage:40\n", "consumer.8 = Name:ConsoCabine #Voltage:24 #Wattage:40\n; deux phares de bout d'aile, 1,5 A chacun sous 28 V [O Whelen 71674]\nconsumer.9 = Name:ConsoAtterrissage #Voltage:28 #Amperage:3\n")
remplace(sy, "circuit.8 = Name:CircuitAtterrissage #Type:CIRCUIT_LIGHT_LANDING #ConsumerCfg:ConsoLegere\n", "circuit.8 = Name:CircuitAtterrissage #Type:CIRCUIT_LIGHT_LANDING #ConsumerCfg:ConsoAtterrissage\n")
remplace(sy, "; premier circuit de type TAXI : le feu du module TBM960_Train s'y rattache par Index:1\n", "; premier circuit de type TAXI : le phare de la jambe avant et les modules de roulage des bouts d'aile s'y rattachent par Index:1\n")
remplace(sy, "; CircuitCabine et CircuitCoffre empruntent les types reconnaissance et logo, absents de cet avion : le type cabine n'eclaire que le modele interieur [D] ; les portes les commandent (comportements du module)\n", "; CircuitCoffre emprunte le type logo, absent de cet avion, et CircuitCabine le premier circuit de reconnaissance : le type cabine n'eclaire que le modele interieur [D] ; les portes les commandent (comportements du module)\n; les vrais feux de reconnaissance, rouges, en bout d'aile, ont le second circuit de ce type (CircuitReconnaissance)\n")
remplace(sy, "circuit.13 = Name:CircuitEclats #Type:CIRCUIT_LIGHT_STROBE #ConsumerCfg:ConsoFeux\n", "circuit.13 = Name:CircuitEclats #Type:CIRCUIT_LIGHT_STROBE #ConsumerCfg:ConsoFeux\n; feux de reconnaissance des bouts d'aile : allumes d'eux-memes quand l'avion est au sol [O PIM 7.9.18] ; un comportement de l'aile gauche les commande\ncircuit.14 = Name:CircuitReconnaissance #Type:CIRCUIT_LIGHT_RECOGNITION #ConsumerCfg:ConsoFeux\n")
remplace(sy, "line.16 = Name:LigneEclats #Connection:BusPrincipal,CircuitEclats\n", "line.16 = Name:LigneEclats #Connection:BusPrincipal,CircuitEclats\nline.17 = Name:LigneReconnaissance #Connection:BusPrincipal,CircuitReconnaissance\n")
remplace(sy, "; non simule ici [D defaut] ; l'avion reel a des boudins pneumatiques : type 2 quand la voilure existera\nstructural_deice_type = 0\n", "; boudins pneumatiques sur les ailes et l'empennage [O PIM 7.14] : type 2 [D]\nstructural_deice_type = 2\n")

# ------------------------------------------------------------------ textes affiches
av = os.path.join(RACINE, "presets", "Rays", "TBM960_Nez", "config", "aircraft.cfg")
valeur(av, "title", '"Rays TBM 960 Complet"')
valeur(av, "description", '"TBM 960 complet vu de l\'extérieur : ailes avec volets, ailerons et déporteurs, trois jambes de train, portes et escaliers animés, coffre avant, moteur PT6E-66XT et hélice à cinq pales. Groupe de parc et cales de roue à la demande. Pas de tableau de bord actif."')
valeur(av, "short_description", '"TBM 960, avion complet vu de l\'extérieur"')
valeur(av, "ui_variation", '"Avion complet"')
valeur(av, "ui_additional_information", '"Avion de test : pas encore de poste de pilotage actif"')
for f in sorted(glob.glob(os.path.join(RACINE, "common", "**", "*.cfg"), recursive=True) + glob.glob(os.path.join(RACINE, "presets", "**", "*.cfg"), recursive=True)):
    if lit(f).startswith("; TBM 960 sans les ailes"): ECRIT[f] = lit(f).replace("; TBM 960 sans les ailes", "; TBM 960", 1)
de = os.path.join(PAQUET, "PackageDefinitions", "rays-aircraft-tbm960-nez.xml"); s = lit(de); s2 = re.sub(r'<AssetPackage Version="[\d.]+">', '<AssetPackage Version="%s">' % VERSION, s); s2 = re.sub(r"\[E\] Version [\d.]+ : [^\n]+", "[E] Version %s : avion complet, avec ses ailes et son train principal ; 0.3.0 : groupe de parc et cales ; 0.2.0 : avion sans les ailes ; 0.1.0 : nez seul." % VERSION, s2); assert s2.count("<Title>TBM 960 sans ailes (essai)</Title>") == 1 and s2 != s; ECRIT[de] = s2.replace("<Title>TBM 960 sans ailes (essai)</Title>", "<Title>TBM 960 (essai)</Title>")

# ------------------------------------------------------------------ points de contact des bouts d'aile, vues fixes
fm = os.path.join(RACINE, "common", "config", "flight_model.cfg")
# premier point du bout d'aile a toucher en roulis (18,1 deg, voilure du modele) : 6,22 m de l'axe, 4 cm au-dessus de l'axe de l'helice
remplace(fm, "point.6 = Name:AileGauche #Properties: 2, -16.6, -20.8, 0.75,", "point.6 = Name:AileGauche #Properties: 2, -16.87, -20.42, 0.14,"); remplace(fm, "point.7 = Name:AileDroite #Properties: 2, -16.6, 20.8, 0.75,", "point.7 = Name:AileDroite #Properties: 2, -16.87, 20.42, 0.14,")
ca = os.path.join(RACINE, "common", "config", "cameras.cfg"); _e = [float(q) * .3048 for q in re.search(r"(?m)^eyepoint = ([-\d.]+), ([-\d.]+), ([-\d.]+)", open(ca, encoding="utf-8").read()).groups()]; OEIL = (_e[1], _e[2], _e[0])      # la cle eyepoint, en metres : X droite, Y haut, Z avant


def vue(k, titre, desc, H, cible):
    """vue fixe : place et point vise en pouces, repere des modeles (x a gauche de l'avion, y en haut, a vers le nez)"""
    p, v = ((-q[0] * .0254, q[1] * .0254, (q[2] - 43.25) * .0254) for q in (H, cible)); w = [v[i] - p[i] for i in range(3)]
    return "[CAMERADEFINITION.%d]\n; Avion : %.2f, %.2f, %.2f\nTitle = \"%s\"\nGUID = {%s}\nDescription = \"%s\"\nOrigin = \"Virtual Cockpit\"\nCategory = \"FixedOnPlane\"\nSubCategory = \"FixedOnPlaneExtern\"\nSubCategoryItem = \"None\"\nInitialZoom = 0.35\nInitialXyz = %.2f, %.2f, %.2f\nInitialPbh = %.1f, 0.0, %.1f\n" % (
        k, *p, titre, str(uuid.uuid5(uuid.NAMESPACE_URL, "tbm960-camera-" + titre)).upper(), desc, *(p[i] - OEIL[i] for i in range(3)), math.degrees(math.atan2(w[1], math.hypot(w[0], w[2]))), math.degrees(math.atan2(w[0], w[2])))


s = lit(ca); m = re.search(r"\[CAMERADEFINITION\.20\]\n.*?(?=\n\[CAMERADEFINITION\.21\])", s, re.S); assert m and "CAMERADEFINITION.26" not in s
s = s[:m.start()] + vue(20, "AVION_ENTIER", "Avion entier de trois quarts avant gauche", (267, 83, 66), (30, 0, -199)) + s[m.end():]      # recule pour garder les deux bouts d'aile dans l'image
ECRIT[ca] = s.rstrip("\n") + "\n\n" + vue(26, "VOLETS", "Volet gauche, ses rails et le train principal, vus de l'arrière", (176, -36, -232), (112, -9, -178)) + "\n" + vue(27, "TRAIN_PRINCIPAL", "Jambe gauche du train principal et son puits, vus de l'avant", (22, -45, -92), (70, -29, -158)) + "\n" + vue(28, "BOUT_AILE", "Bout d'aile gauche, phares et winglet", (296, 24, -88), (243, 6, -157))

for p, s in ECRIT.items():
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p + ".neuf", "w", encoding="utf-8", newline="").write(s.replace("\n", lit.fin.get(p, "\n"))); os.replace(p + ".neuf", p); print("ecrit", os.path.relpath(p, PAQUET))
