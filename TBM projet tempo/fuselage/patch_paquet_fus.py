# -*- coding: utf-8 -*-
"""Reglages du paquet pour le fuselage, a appliquer apres patch_paquet.py (train avant).
python patch_paquet_fus.py <dossier Rays_TBM960_Nez> <fuselage.json ecrit par exporter_fus.py>
Points interactifs, prise de parc, feux, immatriculation, textes des menus. Chaque remplacement est compte : un texte source qui a change arrete le script."""
import json, os, sys

R, INFO = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8"))


def lis(p): return open(os.path.join(R, p), encoding="utf-8", newline="").read()


def ecris(p, s):
    os.makedirs(os.path.dirname(os.path.join(R, p)), exist_ok=True); open(os.path.join(R, p), "w", encoding="utf-8", newline="").write(s)


def remplace(p, L):
    s = lis(p); nl = "\r\n" if "\r\n" in s else "\n"; s = s.replace("\r\n", "\n")
    for a, b in L:
        assert s.count(a) == 1, (p, s.count(a), a[:100]); s = s.replace(a, b)
    ecris(p, s.replace("\n", nl))


def pieds(x, y, a):
    """repere du modele (pouces : x gauche +, y haut +, a vers le nez) -> Z, X, Y en pieds depuis la reference."""
    return "%.3f, %.3f, %.3f" % (-(43.25 - a) / 12, -x / 12, y / 12)


A = "attachments/Rays/TBM960_Fuselage/"
# ------------------------------------------------------------------ 1. le module accroche au modele commun
remplace("presets/Rays/TBM960_Nez/config/attached_objects.cfg", [
    ("; TBM 960, nez : les quatre pieces accrochees au modele commun (noeud vide TBM960_ORIGINE)\n; Meme origine pour les quatre modeles",
     "; TBM 960 : les cinq pieces accrochees au modele commun (noeud vide TBM960_ORIGINE)\n; Meme origine pour les cinq modeles"),
    ('alias="TBM960_TRAIN"\n', '''alias="TBM960_TRAIN"

[SIM_ATTACHMENT.4]
attachment_root="SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Fuselage/"
attachment_file="model/TBM960_FUSELAGE.xml"
attach_to_model="exterior"
attach_to_model_minsize=0
attach_offset=0,0,-1.10
alias="TBM960_FUSELAGE"
''')])

# ------------------------------------------------------------------ 2. points interactifs
# duree complete de chaque sequence en secondes (videos : porte 5 s, escalier 5 s ; porte pilote et marchepied 10 a 15 s)
POINTS = [("PorteCabine", 10.0, (21.0, -17.7, -218.5), 0, -90, "porte de cabine, escalier et main courante"),
          ("PortePilote", 10.0, (25.5, -11.1, -130.3), 0, -90, "porte pilote et marchepied"),
          ("CoffreAvant", 4.0, (24.8, -14.0, -84.1), 1, -90, "coffre avant"),
          ("IssueSecours", 5.0, (-26.1, 7.1, -182.5), 2, 90, "issue de secours, a droite"),
          ("PriseParc", 3.0, (63.0, -52.42, -45.5), 4, -58, "bout du cable du groupe de parc, au sol")]
T = """
[INTERACTIVE POINTS]
; Name : repris par les comportements du modele TBM960_FUSELAGE
; ordre : vitesse (1 / duree en s), Z, X, Y, type, tangage, roulis, cap, six valeurs de passerelle, vitesse de panne porte ouverte (-1 : aucune) [D]
; types : 0 sortie principale, 1 soute, 2 issue de secours, 4 cable de parc [D]
; places relevees sur le modele, au milieu du bas de chaque ouverture ; durees estimees sur des videos [E]
"""
for k, (nom, s, p, t, cap, note) in enumerate(POINTS):
    T += "; %s : %g s\ninteractive_point.%d = Name:%s #Properties: %.4g, %s, %d, 0, 0, %d, 0, 0, 0, 0, 0, 0, -1\n" % (note, s, k, nom, 1 / s, pieds(*p), t, cap)
remplace("common/config/flight_model.cfg", [
    ("; TBM 960, nez seul : flight_model.cfg du dossier common", "; TBM 960 sans les ailes : flight_model.cfg du dossier common"),
    ("\n[FUEL_SYSTEM]\n", T + "\n[FUEL_SYSTEM]\n"),
    # assiette au sol : sur les photos, le sol est 1,7 po plus haut sous les roues principales que sous la roue avant ; la hauteur des escaliers en depend
    ("; avion a plat au repos [E]\nstatic_pitch = 0\n", "; au repos, nez leve de 0.85 degre par rapport a l'axe du modele : le sol est 1.7 in plus haut sous les roues principales que sous la roue avant [mesure sur photos, a 0.2 degre pres]\nstatic_pitch = 0.85\n"),
    ("static_cg_height = 4.500\n", "; au droit du centre de gravite, avec cette assiette : 4.378 ft\nstatic_cg_height = 4.378\n"),
    ("; Y = -(4.500 + ecrasement statique), car le point est donne amortisseur detendu [D]\n", "; Y = -(hauteur au repos + ecrasement statique), car le point est donne amortisseur detendu [D] ; au repos : 4.500 ft a l'avant, 4.358 ft aux roues principales\n"),
    ("point.1 = Name:RoueGauche #Properties: 1, -17.028, -6.355, -4.760,", "point.1 = Name:RoueGauche #Properties: 1, -17.028, -6.355, -4.618,"),
    ("point.2 = Name:RoueDroite #Properties: 1, -17.028, 6.355, -4.760,", "point.2 = Name:RoueDroite #Properties: 1, -17.028, 6.355, -4.618,")])

# ------------------------------------------------------------------ 3. electricite : prise de parc et circuits des feux
GENRES = {"nav": ("CircuitNavigation", "CIRCUIT_LIGHT_NAV", 3, "ConsoFeux"), "strobe": ("CircuitEclats", "CIRCUIT_LIGHT_STROBE", 2, "ConsoFeux"), "givre": ("CircuitGivre", "CIRCUIT_LIGHT_WING", 8, "ConsoFeux"),
          "cabine": ("CircuitCabine", "CIRCUIT_LIGHT_CABIN", 10, "ConsoCabine"), "coffre": ("CircuitCabine", "CIRCUIT_LIGHT_CABIN", 10, "ConsoCabine"), "acces": ("CircuitCabine", "CIRCUIT_LIGHT_CABIN", 10, "ConsoCabine")}
FEUX = INFO["feux"]; inconnus = {f["genre"] for f in FEUX} - set(GENRES); assert not inconnus, inconnus
CIRC = []
for f in FEUX:
    c = GENRES[f["genre"]]
    if c[0] not in [x[0] for x in CIRC]: CIRC.append(c)
circuits = "".join("circuit.%d = Name:%s #Type:%s #ConsumerCfg:%s\n" % (9 + k, c[0], c[1], c[3]) for k, c in enumerate(CIRC))
lignes = "".join("line.%d = Name:Ligne%s #Connection:BusPrincipal,%s\n" % (12 + k, c[0][7:], c[0]) for k, c in enumerate(CIRC))
remplace("common/config/systems.cfg", [
    ("; TBM 960, nez seul : systems.cfg du dossier common", "; TBM 960 sans les ailes : systems.cfg du dossier common"),
    ("\n; batterie 24 V 42 Ah [O FICHE]", "; groupe de parc : 28 V continu, 800 A au plus [O placard de la prise]\nsupplier.3 = Name:AlimParc #SType:DC #Voltage:28\n\n; batterie 24 V 42 Ah [O FICHE]"),
    ("consumer.6 = Name:ConsoPhare #Voltage:24 #Wattage:45\n", "consumer.6 = Name:ConsoPhare #Voltage:24 #Wattage:45\n; feux a diodes du fuselage et eclairage de cabine : puissances estimees [E]\nconsumer.7 = Name:ConsoFeux #Voltage:24 #Wattage:12\nconsumer.8 = Name:ConsoCabine #Voltage:24 #Wattage:40\n"),
    ("generator.1 = Name:GeneratricePrincipale #SupplierCfg:AlimGeneratrice\n", "generator.1 = Name:GeneratricePrincipale #SupplierCfg:AlimGeneratrice\nexternalpower.1 = Name:GroupeParc #SupplierCfg:AlimParc\n"),
    ("circuit.8 = Name:CircuitAtterrissage #Type:CIRCUIT_LIGHT_LANDING #ConsumerCfg:ConsoLegere\n", "circuit.8 = Name:CircuitAtterrissage #Type:CIRCUIT_LIGHT_LANDING #ConsumerCfg:ConsoLegere\n; premier circuit de chaque type : les feux du module TBM960_Fuselage s'y rattachent par Index:1\n" + circuits),
    ("line.10 = Name:LigneAtterrissage #Connection:BusPrincipal,CircuitAtterrissage\n", "line.10 = Name:LigneAtterrissage #Connection:BusPrincipal,CircuitAtterrissage\nline.11 = Name:LigneGroupeParc #Connection:GroupeParc,BusPrincipal\n" + lignes)])

# ------------------------------------------------------------------ 4. feux du module
EFFET = {"nav": "LIGHT_ASOBO_NavigationWhite", "strobe": "LIGHT_ASOBO_StrobeSimple", "givre": "TBM960_PHARE_GIVRE", "cabine": "TBM960_CABINE", "coffre": "TBM960_COFFRE", "acces": "TBM960_COFFRE"}
C = """; TBM 960 : feux du fuselage. Chaque feu suit un noeud LUM_ du modele, place devant sa source, axe Z dans le sens de la lumiere
; Index:1 : premier circuit de ce type dans common/config/systems.cfg [D] pages systems.cfg et Implementing Lights

[Version]
major = 1
minor = 1

[LIGHTS]
"""
for k, f in enumerate(FEUX):
    c = GENRES[f["genre"]]; m = " #EmMesh:%s #EmMeshMaterialName:LIGHTS" % f["maille"] if f.get("maille") else ""
    C += "lightdef.%d = Name:%s #Type:%d #Index:1 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:%s #Node:LUM_%s #PotentiometerIndex:1%s\n" % (k, f["nom"], c[2], EFFET[f["genre"]], f["nom"], m)
ecris(A + "config/systems.cfg", C)


def effet(nom, titre, genre, taille, portee, cd, couleur, dedans=20, dehors=60, volume=0, interieur=1):
    ecris(A + "effects/%s.fx" % nom, """; %s
[Particle.0]
X Scale=1.00,1.00
Y Scale=1.00,1.00
Fade In=0.20,0.20
Fade Out=0.20,0.20

[ParticleAttributes.0]
Blend Mode=2
Color Start=%s
Color End=%s

[LightAttributes.0]
Type=%s
Size=%g
Range=%g
Intensity=%g
Softness=0.6
%sVolumetric=%d
ChannelInterior=%d
ChannelExterior=1
""" % (titre, couleur, couleur, genre, taille, portee, cd, "SpotInner=%g\nSpotOuter=%g\n" % (dedans, dehors) if genre == "spot" else "", volume, interieur))


effet("TBM960_PHARE_GIVRE", "Phare de givre de la porte pilote, dirige vers le bord d'attaque de l'aile gauche ; intensite estimee", "spot", .05, 25, 1500, "245,249,255", 12, 32)
effet("TBM960_CABINE", "Liseuse de cabine a diodes ; intensite estimee", "spot", .03, 4, 60, "255,236,210", 18, 50)
effet("TBM960_COFFRE", "Eclairage du coffre avant et des seuils ; intensite estimee", "spot", .06, 4, 80, "245,247,255", 40, 80)

# ------------------------------------------------------------------ 4 bis. immatriculation ecrite par le simulateur sur les deux flancs
ecris(A + "panel/panel.cfg", """; TBM 960 : immatriculation des flancs arriere, sur le materiau Registration_Number du modele TBM960_FUSELAGE
; Le texte est celui de atc_id (preset, aircraft.cfg) ou celui que le joueur choisit dans le simulateur [D] pages Registration Numbers et panel.cfg
; Blanc, comme sur les avions photographies a fond sombre ; l'inclinaison des lettres est donnee par la surface du modele

[Version]
major = 1
minor = 0

[VPainting01]
size_mm = 2048,512
texture = Registration_Number
location = exterior
painting00 = Registration/Registration.html?font_style=bold&font_color=white, 0, 0, 2048, 512
""")

# ------------------------------------------------------------------ 5. services et textes des menus
remplace("common/config/aircraft.cfg", [
    ("; TBM 960, nez seul - partie commune", "; TBM 960 sans les ailes - partie commune"),
    ("; [D] pilote toujours masque, car il n'y a pas de cabine autour de lui", "; [E] pilote masque : les sieges sont vides, faute de fichier de placement du pilote"),
    ("; [D] aucun service : il n'y a ni porte, ni soute, ni bouchon de carburant", "; [D] seul le groupe de parc est propose : sa prise est modelisee ; le bouchon de carburant est dans l'aile, qui manque"),
    ("GROUND_POWER_UNIT = 0", "GROUND_POWER_UNIT = 1")])
remplace("presets/Rays/TBM960_Nez/config/aircraft.cfg", [
    ("; TBM 960, nez et train avant - la variante montree dans les menus", "; TBM 960 sans les ailes - la variante montree dans les menus"),
    ('title = "Rays TBM 960 Nez"', 'title = "Rays TBM 960 Sans Ailes"'),
    ('description = "Nez du TBM 960 avec son moteur PT6E-66XT, son capot, ses cinq pales et son train avant. Sans fuselage, ni ailes, ni train principal, ni cabine."',
     'description = "TBM 960 sans ses ailes : fuselage et empennage, portes et escaliers animes, coffre avant, prise de parc, train avant, moteur PT6E-66XT et helice a cinq pales. Ni ailes, ni train principal, ni tableau de bord actif."'),
    ('short_description = "Nez du TBM 960 et son train avant, sans fuselage"', 'short_description = "TBM 960 sans les ailes"'),
    ('ui_variation = "Nez et train avant"', 'ui_variation = "Sans ailes"'),
    ('ui_additional_information = "Avion de test, le fuselage viendra plus tard"', 'ui_additional_information = "Avion de test : les ailes et le train principal manquent"')])
print("reglages du fuselage ecrits dans", R, ":", len(POINTS), "points interactifs,", len(FEUX), "feux,", len(CIRC), "circuits")
