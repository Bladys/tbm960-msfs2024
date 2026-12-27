# -*- coding: utf-8 -*-
"""Comportements MSFS 2024 des modeles : echange des deux versions de l'helice, calage des pales, portes du capot moteur, bouchon d'huile, train avant.
python comportements.py <dossier du projet>

Ecrit la partie <CompileBehaviors> des fichiers model/TBM960_*.xml et garde leur identifiant et leurs niveaux de detail. Les deux scripts d'export
l'appellent a la fin. Gabarits et ecriture : documentation MSFS 2024 (pages Propellers, Doors, Preflight, General Template XML Properties)."""
import os, re, sys

TETE = """	<CompileBehaviors version="2">
		<Include ModelBehaviorFile="Asobo_EX1\\Index.xml"/>
		<Include ModelBehaviorFile="Asobo_EX1\\DefaultConfig.xml"/>
		<Include ModelBehaviorFile="ASOBO_EX1\\ExteriorDefs.xml"/>
"""
REGLAGES = """		<!-- Réglages communs des interactions, à charger avant les gabarits de clic -->
		<Component ID="CONFIG">
			<Parameters Type="Override">
				<UseParametersFn Name="ASOBO_Configure_Global_Parameters"/>
			</Parameters>
		</Component>
"""
PIED = "	</CompileBehaviors>\n"

# ------------------------------------------------------------------ depart, regime et arret de l'helice
# Valeurs relevees image par image sur les films du TBM 960 (cockpit/faits/faits_helice_moteur.md) : allumage 9,5 a 10,5 s apres l'appui sur le demarreur, sortie du drapeau
# quand le generateur de gaz passe 46,5 %, en 16 a 17 s et pas a vitesse constante, mise en drapeau en 2,8 s (27 degres/s) des la coupure du carburant.
lire = lambda n: "(L:1:TBM960_%s, number)" % n
ecrire = lambda n: "(&gt;L:1:TBM960_%s, number)" % n
REGIME = [l % {k: v for n in ("HELICE_HEURE", "HELICE_AGE", "BETA", "HORS_DRAPEAU", "DEMARREUR_T", "RALENTI_T", "GND_FEATHER", "GND_FEATHER_DEMANDE") for k, v in ((n, lire(n)), (n + ">", ecrire(n)))} for l in (
    # vol recommence (l'horloge du simulateur saute) : tout reprend comme au chargement
    "(E:SIMULATION TIME, second) %(HELICE_HEURE)s - abs 5 &gt; if{ 0 %(BETA>)s }",
    # temps ecoule depuis le passage precedent (l1), combustion (l2), regime du generateur de gaz en % (l3)
    "(E:SIMULATION TIME, second) sp0 l0 %(HELICE_HEURE)s - 0 max 0.25 min sp1 l0 %(HELICE_HEURE>)s (A:GENERAL ENG COMBUSTION:1, Bool) sp2 (A:TURB ENG N1:1, percent) sp3",
    # premier passage : en drapeau. Moteur trouve en marche dans les cinq secondes qui suivent le chargement (depart en vol ou sur la piste) : tout de suite au petit pas
    "%(BETA)s 1 &lt; if{ 86.1 %(BETA>)s 0 %(HORS_DRAPEAU>)s 0 %(HELICE_AGE>)s }",
    "%(HELICE_AGE)s l1 + 99 min %(HELICE_AGE>)s",
    "%(HELICE_AGE)s 5 &lt; l2 and if{ 11 %(BETA>)s 1 %(HORS_DRAPEAU>)s }",
    # demarreur en action : carburant retenu 9,5 s, puis libere ; par securite, libere aussi des 15,5 %
    "(A:GENERAL ENG STARTER ACTIVE:1, Bool) if{ %(DEMARREUR_T)s l1 + 99 min %(DEMARREUR_T>)s } els{ 0 %(DEMARREUR_T>)s }",
    "(A:GENERAL ENG STARTER ACTIVE:1, Bool) %(DEMARREUR_T)s 9.5 &lt; and l3 15.5 &lt; and (A:FUELSYSTEM VALVE SWITCH:1, Bool) and if{ 1 (&gt;K:FUELSYSTEM_VALVE_CLOSE) }",
    "(A:GENERAL ENG STARTER ACTIVE:1, Bool) %(DEMARREUR_T)s 9.5 &gt;= l3 15.5 &gt;= or and l3 8 &gt; and (A:FUELSYSTEM VALVE SWITCH:1, Bool) ! and if{ 1 (&gt;K:FUELSYSTEM_VALVE_OPEN) }",
    # les pales quittent le drapeau moteur allume au-dessus de 46,5 %, et y retournent des que la flamme s'eteint
    "l2 l3 46.5 &gt; and if{ 1 %(HORS_DRAPEAU>)s }",
    "l2 ! l3 52 &lt; and if{ 0 %(HORS_DRAPEAU>)s }",
    # GND FEATHER : au sol, moteur en marche, manette au ralenti depuis 5 s ; quitter le ralenti l'annule
    "(A:SIM ON GROUND, Bool) l2 and (A:GENERAL ENG THROTTLE LEVER POSITION:1, percent) abs 2 &lt; and if{ %(RALENTI_T)s l1 + 99 min %(RALENTI_T>)s } els{ 0 %(RALENTI_T>)s }",
    "%(GND_FEATHER_DEMANDE)s (A:PROP FEATHER SWITCH:1, Bool) or %(RALENTI_T)s 5 &gt;= and %(GND_FEATHER>)s",
    # angle des pales : sortie du drapeau a la vitesse relevee pour chaque angle, retour a 27 degres/s
    "%(BETA)s sp4 %(HORS_DRAPEAU)s %(GND_FEATHER)s ! and",
    "if{ l4 l4 80 &gt; if{ 2.7 } els{ l4 60 &gt; if{ 5.5 } els{ l4 44 &gt; if{ 4.5 } els{ l4 35 &gt; if{ 2.3 } els{ 8 } } } } l1 * - 11 max %(BETA>)s }",
    "els{ l4 (A:PROP BETA:1, degrees) max 27 l1 * + 86.1 min %(BETA>)s }",
    # l'angle est impose au simulateur tant qu'il depasse 11 degres ; ensuite, le regulateur du simulateur reprend la main
    "%(BETA)s (&gt;A:PROP BETA FORCED POSITION:1, degrees)",
    "%(BETA)s 11 &gt; (&gt;A:PROP BETA FORCED ACTIVE:1, Bool)")]
DEPART = """		<!-- Départ, régime et arrêt de l'hélice, d'après des films du TBM 960 : pales en drapeau moteur arrêté ; carburant 9,5 s après l'appui sur le démarreur ; sortie du drapeau en 16 à 17 s
		     dès que le générateur de gaz passe 46,5 pour cent ; retour au drapeau en 2,8 s à la coupure. L:1:TBM960_GND_FEATHER_DEMANDE mis à 1 : drapeau au sol, moteur au ralenti (futur bouton du poste).
		     Il faut always_execute_model_behavior=1 dans attached_objects.cfg, et beta_forced_prop_pitch_rate=0 dans engines.cfg. Sans cet automatisme, le moteur démarre quand même -->
		<Component ID="HELICE_REGIME">
			<UseTemplate Name="ASOBO_Update_Template">
				<UPDATE_FREQUENCY>30</UPDATE_FREQUENCY>
				<UPDATE_CODE>
%s
				</UPDATE_CODE>
			</UseTemplate>
		</Component>
""" % "\n".join("\t\t\t\t\t" + l for l in REGIME)
CALAGE = """		<!-- Calage des pales : image = 90 moins l'angle à la station 30 in. Drapeau 86,1° = image 3,9 ; petit pas 19,5° = 70,5 ; inversion -9,3° = 99,3.
		     Pendant les phases de drapeau, l'angle de l'automatisme HELICE_REGIME l'emporte s'il est plus grand que celui du simulateur -->
		<Component ID="HELICE_CALAGE">
			<UseTemplate Name="ASOBO_GT_Anim_Template">
				<ANIM_NAME>PROPELLER_PITCH</ANIM_NAME>
				<ANIM_CODE>90 (A:PROP BETA:1, degrees) (L:1:TBM960_BETA, number) 11 &gt; (L:1:TBM960_BETA, number) 100 + * 100 - max - dnor</ANIM_CODE>
				<ANIM_LENGTH>360</ANIM_LENGTH>
				<ANIM_LAG>100</ANIM_LAG>
				<ANIM_WRAP>True</ANIM_WRAP>
			</UseTemplate>
		</Component>
"""
HELICE = """		<!-- Au-dessus de 20 tr/min, la version d'un seul maillage et d'un seul matériau (flou de rotation) remplace la version détaillée au cône séparé -->
		<Component ID="HELICE_VERSIONS">
			<UseTemplate Name="ASOBO_ET_ENGINE_Propeller_Model_Swap_RPM_Template">
				<ENG_ID>1</ENG_ID>
				<RPM_THRESHOLD>20</RPM_THRESHOLD>
				<NODE_VISIBLE_AT_HIGH_RPM>PROP_ROTATION</NODE_VISIBLE_AT_HIGH_RPM>
				<NODE_VISIBLE_AT_LOW_RPM>PROP_DETAIL</NODE_VISIBLE_AT_LOW_RPM>
			</UseTemplate>
		</Component>
""" + CALAGE + DEPART

ARRET = "(A:SIM ON GROUND, Bool) (A:GENERAL ENG COMBUSTION:1, Bool) ! and (A:PROP RPM:1, rpm) 10 &lt; and"       # les portes ne s'ouvrent qu'au sol, moteur arrete et helice immobile


def porte(cote, lettre, titre, fermeture=""):
    return """		<!-- %s : clic sur la porte. Au sol, moteur arrêté, hélice immobile%s -->
		<Component ID="CAPOT_MOTEUR_%s">
			<UseTemplate Name="ASOBO_CT_Toggle_Interaction_Template">
				<IN_BASE_NAME>PORTE_%s_MESH</IN_BASE_NAME>
				<IE_NAME>CAPOT_MOTEUR_%s</IE_NAME>
				<ANIM_NAME>CAPOT_PORTE_%s</ANIM_NAME>
				<VAR_NAME>TBM960_CAPOT_%s_OUVERT</VAR_NAME>
				<VAR_SCOPE>L:1</VAR_SCOPE>
				<SET_CONDITION>%s</SET_CONDITION>
%s				<LERP_MANUALLY>True</LERP_MANUALLY>
				<PROGRESS_VAR_NAME>TBM960_CAPOT_%s_POSITION</PROGRESS_VAR_NAME>
				<PROGRESS_PER_SECOND>0.42</PROGRESS_PER_SECOND>
				<SaveParameters ID="Interaction_Parameters">
					<TOOLTIPS_TITLE>'%s'</TOOLTIPS_TITLE>
					<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>
				</SaveParameters>
				<IE_TOOLTIP_DESCRIPTION_ID>@TT_Package.ACTION.OPEN_CLOSE</IE_TOOLTIP_DESCRIPTION_ID>
				<NO_TOOLTIP_VALUE/>
			</UseTemplate>
		</Component>
""" % (titre, " ; ne se referme que bouchon d'huile remis en place" if fermeture else "", cote, lettre, cote, lettre, cote, ARRET,
       "				<RESET_CONDITION>%s</RESET_CONDITION>\n" % fermeture if fermeture else "", cote, titre)


CAPOT = porte("GAUCHE", "G", "Capot moteur gauche", "(L:1:Anim_Oil_Cap_Position_Progression) 0.001 &lt;") + porte("DROIT", "D", "Capot moteur droit") + """		<!-- Air chaud des deux échappements, dès l'allumage ; aucune fumée, comme sur les films. Nœuds écrits par noeuds_effets.py : axe Y dans le sens des gaz -->
		<Component ID="ECHAPPEMENT_CHALEUR">
			<UseTemplate Name="ASOBO_ET_FX_HEAT_EXHAUST">
				<FX_NODE>FX_ECH_G</FX_NODE>
				<FX_GRAPH_PARAM_0>exhaustDiameter, 0.2</FX_GRAPH_PARAM_0>
				<FX_GRAPH_PARAM_1>aircraftType, 0</FX_GRAPH_PARAM_1>
			</UseTemplate>
			<UseTemplate Name="ASOBO_ET_FX_HEAT_EXHAUST">
				<FX_NODE>FX_ECH_D</FX_NODE>
				<FX_GRAPH_PARAM_0>exhaustDiameter, 0.2</FX_GRAPH_PARAM_0>
				<FX_GRAPH_PARAM_1>aircraftType, 0</FX_GRAPH_PARAM_1>
			</UseTemplate>
		</Component>
"""

MOTEUR = """		<!-- Le compartiment n'est affiché que si une porte est entrouverte : capot fermé, il ne coûte rien.
		     Mettre L:1:TBM960_MOTEUR_TOUJOURS_VISIBLE à 1 pour montrer le moteur sans son capot ; allégé pour le jeu, il lui manque ce que le capot cache toujours. -->
		<Component ID="VISIBILITE_MOTEUR">
			<UseTemplate Name="ASOBO_GT_Component_Visibility_Template">
				<NODE_ID>COMPARTIMENT_MOTEUR</NODE_ID>
				<COMPONENT_ID>VISIBILITE_COMPARTIMENT</COMPONENT_ID>
				<VISIBILITY_CODE>(L:1:TBM960_CAPOT_GAUCHE_POSITION) 0 &gt; (L:1:TBM960_CAPOT_DROIT_POSITION) 0 &gt; or (L:1:TBM960_MOTEUR_TOUJOURS_VISIBLE) or</VISIBILITY_CODE>
			</UseTemplate>
			<!-- Capot fermé mais train sorti : seules les faces que l'on voit par l'ouverture du puits sont affichées. -->
			<UseTemplate Name="ASOBO_GT_Component_Visibility_Template">
				<NODE_ID>MOTEUR_PUITS</NODE_ID>
				<COMPONENT_ID>VISIBILITE_PUITS</COMPONENT_ID>
				<VISIBILITY_CODE>(A:GEAR CENTER POSITION, percent) 0 &gt; (L:1:TBM960_CAPOT_GAUCHE_POSITION) 0 &gt; (L:1:TBM960_CAPOT_DROIT_POSITION) 0 &gt; or (L:1:TBM960_MOTEUR_TOUJOURS_VISIBLE) or ! and</VISIBILITY_CODE>
			</UseTemplate>
		</Component>
		<!-- Bouchon d'huile : un quart de tour, puis sortie par la porte gauche, donc seulement quand elle est grande ouverte -->
		<Component ID="HUILE_MOTEUR">
			<UseTemplate Name="ASOBO_CT_Toggle_Interaction_Template">
				<IN_BASE_NAME>BOUCHON_HUILE_MESH</IN_BASE_NAME>
				<IE_NAME>OIL_COVER</IE_NAME>
				<ANIM_NAME>MOTEUR_BOUCHON_HUILE</ANIM_NAME>
				<VAR_NAME>Anim_Oil_Cap_Position</VAR_NAME>
				<VAR_SCOPE>L:1</VAR_SCOPE>
				<SET_CONDITION>(L:1:TBM960_CAPOT_GAUCHE_POSITION) 0.999 &gt;</SET_CONDITION>
				<LERP_MANUALLY>True</LERP_MANUALLY>
				<PROGRESS_VAR_NAME>Anim_Oil_Cap_Position_Progression</PROGRESS_VAR_NAME>
				<PROGRESS_PER_SECOND>0.42</PROGRESS_PER_SECOND>
				<SaveParameters ID="Interaction_Parameters">
					<TOOLTIPS_TITLE>'Huile moteur : bouchon'</TOOLTIPS_TITLE>
					<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>
				</SaveParameters>
				<IE_TOOLTIP_DESCRIPTION_ID>@TT_Package.ACTION.OPEN_CLOSE</IE_TOOLTIP_DESCRIPTION_ID>
				<NO_TOOLTIP_VALUE/>
			</UseTemplate>
		</Component>
"""

TRAIN = """		<!-- Relevage et amortisseur : 0 a 50 % de l'animation = rentre a sorti, 50 a 100 % = amortisseur detendu a comprime.
		     La jambe part vite, comme sur l'avion, et ralentit avant de se verrouiller -->
		<Component ID="TRAIN_AVANT_RELEVAGE">
			<UseTemplate Name="ASOBO_ET_LANDING_Gear_Center_Template">
				<ANIM_NAME>TRAIN_AVANT</ANIM_NAME>
			</UseTemplate>
		</Component>
		<!-- Direction : un tour complet sur l'animation. La commande s'efface des que la jambe quitte sa position verrouillee, comme sur l'avion ou la came abandonne les galets -->
		<Component ID="TRAIN_AVANT_ORIENTATION">
			<UseTemplate Name="ASOBO_ET_LANDING_Gear_Steering_Template">
				<ANIM_NAME>TRAIN_AVANT_DIRECTION</ANIM_NAME>
				<ANIM_CODE>(A:GEAR CENTER STEER ANGLE, degrees) (A:GEAR CENTER POSITION, percent) 70 - 30 / 0 max 1 min * dnor 360 / 100 *</ANIM_CODE>
			</UseTemplate>
		</Component>
		<!-- Roue : detaillee jusqu'a 400 tr/min, floue au-dela -->
		<Component ID="TRAIN_AVANT_ROUES">
			<UseTemplate Name="ASOBO_ET_LANDING_Gear_Center_Tire_Template">
				<ANIM_NAME>TRAIN_AVANT_ROUE</ANIM_NAME>
				<NODE_ID_STILL>ROUE_DETAIL</NODE_ID_STILL>
				<NODE_ID_BLURRED>ROUE_FLOUE</NODE_ID_BLURRED>
			</UseTemplate>
		</Component>
		<!-- Train rentre, le mecanisme reste affiche : derriere les trappes fermees, le logement est ouvert et laisse voir la roue -->
		<!-- Phare : sur l'avion, un seul inverseur (OFF, TAXI, LDG) commande tout. Ici, la commande des phares d'atterrissage allume ou eteint aussi ce phare,
		     qui depend du circuit CircuitPhareTrain. Les deux circuits sont dans common/config/systems.cfg -->
		<Component ID="TRAIN_AVANT_PHARE">
			<UseTemplate Name="ASOBO_Update_Template">
				<UPDATE_FREQUENCY>4</UPDATE_FREQUENCY>
				<UPDATE_CODE>(A:LIGHT LANDING:'CircuitAtterrissage'_n, Bool) (L:1:TBM960_PHARE_ATTERRISSAGE) != if{ (A:LIGHT LANDING:'CircuitAtterrissage'_n, Bool) (&gt;L:1:TBM960_PHARE_ATTERRISSAGE) 'CircuitPhareTrain'_n (A:LIGHT LANDING:'CircuitAtterrissage'_n, Bool) (&gt;K:2:TAXI_LIGHTS_SET) }</UPDATE_CODE>
			</UseTemplate>
		</Component>
"""

MODELES = {"TBM960_TRAIN": TRAIN, "TBM960_HELICE": HELICE, "TBM960_CAPOT": REGLAGES + CAPOT, "TBM960_MOTEUR": REGLAGES + MOTEUR}


def inscrit(dossier, noms=None):
    """Reecrit chaque fichier present : identifiant et niveaux de detail tels quels, comportements remis a jour."""
    for nom, corps in MODELES.items():
        p = os.path.join(dossier, nom + ".xml")
        if (noms and nom not in noms) or not os.path.exists(p):
            continue
        t = open(p, encoding="utf-8").read(); racine = re.search(r"<ModelInfo\b[^>]*>", t).group(0); niveaux = re.findall(r"<LOD\b[^>]*?/>", t); assert niveaux, p
        open(p, "w", encoding="utf-8", newline="\n").write('<?xml version="1.0" encoding="utf-8"?>\n%s\n\t<LODS>\n%s\t</LODS>\n%s%s%s</ModelInfo>\n' % (racine, "".join("\t\t%s\n" % n for n in niveaux), TETE, corps, PIED)); print("comportements :", os.path.basename(p))


if __name__ == "__main__":
    inscrit(os.path.join(sys.argv[1], "model"))
