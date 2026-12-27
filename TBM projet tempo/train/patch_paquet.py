# Reglages du paquet pour le train avant. python patch_paquet.py <dossier Rays_TBM960_Nez>
import os, sys
R=sys.argv[1]
def lis(p): return open(os.path.join(R,p),encoding="utf-8",newline="").read()
def ecris(p,s):
    os.makedirs(os.path.dirname(os.path.join(R,p)),exist_ok=True); open(os.path.join(R,p),"w",encoding="utf-8",newline="").write(s)
def remplace(p,L):
    s=lis(p); nl="\r\n" if "\r\n" in s else "\n"; s=s.replace("\r\n","\n")
    for a,b in L:
        assert s.count(a)==1,(p,s.count(a),a[:100]); s=s.replace(a,b)
    ecris(p,s.replace("\n",nl))
A="attachments/Rays/TBM960_Train/"
remplace("presets/Rays/TBM960_Nez/config/attached_objects.cfg",[
("; TBM 960, nez : les trois pieces accrochees au modele commun (noeud vide TBM960_ORIGINE)\n; Meme origine pour les trois modeles","; TBM 960, nez : les quatre pieces accrochees au modele commun (noeud vide TBM960_ORIGINE)\n; Meme origine pour les quatre modeles"),
('alias="TBM960_MOTEUR"\n','''alias="TBM960_MOTEUR"

[SIM_ATTACHMENT.3]
attachment_root="SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Train/"
attachment_file="model/TBM960_TRAIN.xml"
attach_to_model="exterior"
attach_to_model_minsize=0
attach_offset=0,0,-1.10
alias="TBM960_TRAIN"
''')])
remplace("common/config/systems.cfg",[
("consumer.5 = Name:ConsoMoteurs #Voltage:24 #Wattage:240\n","consumer.5 = Name:ConsoMoteurs #Voltage:24 #Wattage:240\n; phare a diodes de la jambe avant : 45 W [E]\nconsumer.6 = Name:ConsoPhare #Voltage:24 #Wattage:45\n"),
("circuit.6 = Name:CircuitTrain #Type:CIRCUIT_GEAR_MOTOR #ConsumerCfg:ConsoMoteurs\n","circuit.6 = Name:CircuitTrain #Type:CIRCUIT_GEAR_MOTOR #ConsumerCfg:ConsoMoteurs\n; premier circuit de type TAXI : le feu du module TBM960_Train s'y rattache par Index:1\ncircuit.7 = Name:CircuitPhareTrain #Type:CIRCUIT_LIGHT_TAXI #ConsumerCfg:ConsoPhare\n; commande des phares d'atterrissage : le module TBM960_Train la recopie sur le circuit du phare, car l'avion n'a qu'un inverseur OFF, TAXI, LDG\ncircuit.8 = Name:CircuitAtterrissage #Type:CIRCUIT_LIGHT_LANDING #ConsumerCfg:ConsoLegere\n"),
("line.8 = Name:LigneTrain #Connection:BusPrincipal,CircuitTrain\n","line.8 = Name:LigneTrain #Connection:BusPrincipal,CircuitTrain\nline.9 = Name:LignePhareTrain #Connection:BusPrincipal,CircuitPhareTrain\nline.10 = Name:LigneAtterrissage #Connection:BusPrincipal,CircuitAtterrissage\n")])
remplace("common/config/flight_model.cfg",[
(''';   rayon 45.5 in [O PIM 1.3] + garde au sol mini 8.15 in [O PIM 1.2] = 53.65 in = 4.471 ft = 1.363 m
static_cg_height = 4.471''',''';   54.0 in = 4.500 ft = 1.372 m, hauteur du train avant modelise, avion pose [mesure sur photos] ;
;   au moins 45.5 in de rayon [O PIM 1.3] + 8.15 in de garde au sol [O PIM 1.2] = 53.65 in
static_cg_height = 4.500'''),
("spring_exponential_fix = 0","; 1 : la courbe du ressort suit l'exposant de chaque point (roue avant : 3) [D page Additional Flight Model Information]\nspring_exponential_fix = 1"),
('''; Y = -(4.471 + ecrasement statique), car le point est donne amortisseur detendu [D]
; ecrasement, rapport, amortissement et choc : exemple tricycle de la page Modular SimObject Merging [D]
''','''; Y = -(4.500 + ecrasement statique), car le point est donne amortisseur detendu [D]
; roue avant : 5.00 in d'ecrasement avion pose, 7.30 in en butee, comme l'animation TRAIN_AVANT (images 200 a 400), rapport 7.30 / 5.00 = 1.46 ;
;   exposant 3 : l'effort en butee vaut quatre fois l'effort avion pose. Ne pas changer ces trois valeurs sans refaire l'animation
; roues principales, amortissement et choc : exemple tricycle de la page Modular SimObject Merging [D]
'''),
("; braquage 28 degres [O PIM 7.5] ; 150 et 178 KIAS [O PIM 2.2] ; 7 s, aucune duree publiee [E]","; braquage 20 degres au palonnier ; 28 au plus avec le freinage differentiel ou au tractage [O PIM 7.5] ; 150 et 178 KIAS [O PIM 2.2]\n; sortie 5.4 s, rentree 5.6 s [chronometre sur une video de TBM 850] ; pour les changer : 12e et 13e valeurs des trois points"),
("point.0 = Name:RoueAvant #Properties: 1, -7.464, 0, -4.681, 2000, 0, 0.59, 28, 0.21, 3, 0.5, 7, 7, 0, 150, 178, 1, 1","point.0 = Name:RoueAvant #Properties: 1, -7.464, 0, -4.917, 2000, 0, 0.59, 20, 0.4167, 1.46, 0.6, 5.4, 5.6, 0, 150, 178, 3, 1"),
("point.1 = Name:RoueGauche #Properties: 1, -17.028, -6.355, -4.731, 2000, 1, 0.75, 0, 0.26, 3, 0.5, 7, 7, 2, 150, 178, 1, 1","point.1 = Name:RoueGauche #Properties: 1, -17.028, -6.355, -4.760, 2000, 1, 0.75, 0, 0.26, 3, 0.5, 5.4, 5.6, 2, 150, 178, 1, 1"),
("point.2 = Name:RoueDroite #Properties: 1, -17.028, 6.355, -4.731, 2000, 2, 0.75, 0, 0.26, 3, 0.5, 7, 7, 3, 150, 178, 1, 1","point.2 = Name:RoueDroite #Properties: 1, -17.028, 6.355, -4.760, 2000, 2, 0.75, 0, 0.26, 3, 0.5, 5.4, 5.6, 3, 150, 178, 1, 1")])
remplace("presets/Rays/TBM960_Nez/config/aircraft.cfg",[
("; TBM 960, nez seul - la variante montree dans les menus","; TBM 960, nez et train avant - la variante montree dans les menus"),
('description = "Nez du TBM 960 avec son moteur PT6E-66XT, son capot et ses cinq pales. Sans fuselage, ni ailes, ni train, ni cabine."','description = "Nez du TBM 960 avec son moteur PT6E-66XT, son capot, ses cinq pales et son train avant. Sans fuselage, ni ailes, ni train principal, ni cabine."'),
('short_description = "Nez du TBM 960, sans fuselage"','short_description = "Nez du TBM 960 et son train avant, sans fuselage"'),
('ui_variation = "Nez seul"','ui_variation = "Nez et train avant"')])
ecris(A+"config/systems.cfg",'''; TBM 960 : phare a diodes de la jambe avant, present sur les avions livres depuis 2024
; Le feu suit le noeud PHARE_TRAIN_LUMIERE du modele : il rentre et sort avec la jambe [D] pages systems.cfg et Implementing Lights
; Type:6 roulage, Index:1 premier circuit CIRCUIT_LIGHT_TAXI de common/config/systems.cfg (CircuitPhareTrain) ; les phares d'atterrissage l'allument aussi (comportement TRAIN_AVANT_PHARE)
; Position et rotation nulles : le noeud est place devant la glace, son axe Z dans le sens du faisceau

[Version]
major = 1
minor = 1

[LIGHTS]
lightdef.0 = Name:PhareTrainAvant #Type:6 #Index:1 #LocalPosition:0,0,0 #LocalRotation:0,0,0 #EffectFile:TBM960_PHARE_TRAIN #Node:PHARE_TRAIN_LUMIERE #PotentiometerIndex:1 #EmMesh:PHARE_TRAIN_DIODES #EmMeshMaterialName:LIGHTS
''')
ecris(A+"effects/TBM960_PHARE_TRAIN.fx",'''; Phare a diodes du train avant : 136 295 candelas au plus [Daher, annonce du modele 2024], faisceau de 12 x 12 degres [phare PAR-36 de meme puissance]
[Particle.0]
X Scale=1.00,1.00
Y Scale=1.00,1.00
Fade In=0.75,0.75
Fade Out=0.75,0.75

[ParticleAttributes.0]
Blend Mode=2
Color Start=245,249,255
Color End=245,249,255

[LightAttributes.0]
Type=spot
Size=0.10
Range=500
Intensity=136295
Softness=0.35
SpotInner=4
SpotOuter=20
Volumetric=1
ChannelInterior=1
ChannelExterior=1
''')
print("reglages du train ecrits dans", R)
