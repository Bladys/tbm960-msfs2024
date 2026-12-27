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

CALAGE = """		<!-- Calage des pales : image = 90 moins l'angle à la station 30 in. Drapeau 86,1° = image 3,9 ; petit pas 19,5° = 70,5 ; inversion -9,3° = 99,3 -->
		<Component ID="HELICE_CALAGE">
			<UseTemplate Name="ASOBO_GT_Anim_Template">
				<ANIM_NAME>PROPELLER_PITCH</ANIM_NAME>
				<ANIM_CODE>90 (A:PROP BETA:1, degrees) - dnor</ANIM_CODE>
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
""" + CALAGE

ARRET = "(A:SIM ON GROUND, Bool) (A:GENERAL ENG COMBUSTION:1, Bool) ! and"       # les portes ne s'ouvrent qu'au sol, moteur arrete


def porte(cote, lettre, titre, fermeture=""):
    return """		<!-- %s : clic sur la porte. Au sol, moteur arrêté%s -->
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


CAPOT = porte("GAUCHE", "G", "Capot moteur gauche", "(L:1:Anim_Oil_Cap_Position_Progression) 0.001 &lt;") + porte("DROIT", "D", "Capot moteur droit")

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
				<TOOLTIP_ID>OIL_COVER</TOOLTIP_ID>
				<IE_TOOLTIP_DESCRIPTION_ID>@TT_Package.ACTION.OPEN_CLOSE</IE_TOOLTIP_DESCRIPTION_ID>
				<NO_TOOLTIP_VALUE/>
			</UseTemplate>
		</Component>
"""

TRAIN = """		<!-- Relevage et amortisseur : 0 a 50 % de l'animation = rentre a sorti, 50 a 100 % = amortisseur detendu a comprime -->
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

MODELES = {"TBM960_TRAIN": TRAIN, "TBM960_HELICE": HELICE, "TBM960_HELICE_INTERNE": CALAGE, "TBM960_CAPOT": REGLAGES + CAPOT, "TBM960_MOTEUR": REGLAGES + MOTEUR}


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
