# -*- coding: utf-8 -*-
"""Ecrit les fichiers du module TBM960_Tablette autres que les modeles : comportement, panel.cfg, extraits d'attached_objects.cfg et de cameras.cfg, .png.xml, LISEZMOI des variables. python comportement.py [dossier de sortie]"""
import os, sys, uuid
import numpy as np
NORM_XML = '<BitmapConfiguration><BitmapSlot>MTL_BITMAP_NORMAL</BitmapSlot></BitmapConfiguration>'
ICI = os.path.dirname(os.path.abspath(__file__)); S = sys.argv[1] if len(sys.argv) > 1 and __name__ == "__main__" else os.path.join(ICI, "..", "sortie"); GUID = str(uuid.uuid5(uuid.NAMESPACE_URL, "Rays/TBM960_Tablette/model/TBM960_TABLETTE.xml"))
XML = '''<?xml version="1.0" encoding="utf-8"?>
<ModelInfo guid="{%s}" version="1.1">
	<LODS>
		<LOD minSize="18" ModelFile="TBM960_TABLETTE_LOD0.gltf"/>
		<LOD minSize="6" ModelFile="TBM960_TABLETTE_LOD1.gltf"/>
		<LOD minSize="2" ModelFile="TBM960_TABLETTE_LOD2.gltf"/>
		<LOD minSize="0" ModelFile="TBM960_TABLETTE_LOD3.gltf"/>
	</LODS>
	<CompileBehaviors version="2">
		<Include ModelBehaviorFile="Asobo_EX1\\Index.xml"/>
		<Include ModelBehaviorFile="Asobo_EX1\\DefaultConfig.xml"/>
		<Include ModelBehaviorFile="ASOBO_EX1\\InteriorDefs.xml"/>
		<!-- TBM 960 : tablette Raystudio. L:1:TBM960_TAB_VISIBLE est la demande (1 = sur la glace du pilote, 0 = rangée dans la planche), L:1:TBM960_TAB_POS le mouvement (100 = sur la glace, 0 = rangée), L:1:TBM960_TAB_ALLUMEE l'alimentation de l'écran -->
		<!-- Course : 100 à 86 les griffes du haut s'ouvrent, 88 à 50 la tablette bascule et quitte le berceau, 50 à 47 rien n'est visible, 47 à 0 elle glisse dans le logement -->
		<!-- Réglages communs des interactions, à charger avant les gabarits de clic -->
		<Component ID="CONFIG">
			<Parameters Type="Override">
				<UseParametersFn Name="ASOBO_Configure_Global_Parameters"/>
			</Parameters>
		</Component>
		<!-- Mouvement : une seconde et demie d'un bout à l'autre, quelle que soit la cadence d'images. Au chargement, la tablette est tout de suite à la place demandée : 60 passages sans mouvement, le temps que les variables gardées soient relues -->
		<Component ID="TABLETTE_MOUVEMENT">
			<UseTemplate Name="ASOBO_Update_Template">
				<UPDATE_FREQUENCY>60</UPDATE_FREQUENCY>
				<UPDATE_CODE>
					(E:SIMULATION TIME, second) sp0 l0 (O:TBM960_TAB_HEURE) - 0 max 0.1 min 66.7 * sp1 l0 (&gt;O:TBM960_TAB_HEURE)
					(L:1:TBM960_TAB_VISIBLE, number) 0 &gt; 100 * sp2 (L:1:TBM960_TAB_POS, number) sp3
					(O:TBM960_TAB_DEPART) 60 &lt; if{
						(O:TBM960_TAB_DEPART) 1 + (&gt;O:TBM960_TAB_DEPART) l2 sp3
					} els{
						l3 l2 &lt; if{ l3 l1 + l2 min sp3 } els{ l3 l1 - l2 max sp3 }
					}
					l3 (&gt;L:1:TBM960_TAB_POS, number)
				</UPDATE_CODE>
			</UseTemplate>
		</Component>
		<!-- La glace est sur la porte pilote : support et tablette suivent la porte tant qu'ils sont sur la glace. Même animation et même commande que la porte du fuselage -->
		<Component ID="TABLETTE_PORTE">
			<UseTemplate Name="ASOBO_GT_Anim_Template">
				<ANIM_NAME>TAB_PORTE</ANIM_NAME>
				<ANIM_CODE>(L:1:TBM960_TAB_POS, number) 48.5 &gt; if{ (A:INTERACTIVE POINT OPEN:'PortePilote'_n, percent) } els{ 0 }</ANIM_CODE>
				<ANIM_LAG>0</ANIM_LAG>
			</UseTemplate>
		</Component>
		<Component ID="TABLETTE_GRIFFES">
			<UseTemplate Name="ASOBO_GT_Anim_Template">
				<ANIM_NAME>TAB_GRIFFES</ANIM_NAME>
				<ANIM_CODE>(L:1:TBM960_TAB_POS, number)</ANIM_CODE>
				<ANIM_LAG>0</ANIM_LAG>
			</UseTemplate>
		</Component>
		<Component ID="TABLETTE_CORPS">
			<UseTemplate Name="ASOBO_GT_Anim_Template">
				<ANIM_NAME>TAB_CORPS</ANIM_NAME>
				<ANIM_CODE>(L:1:TBM960_TAB_POS, number)</ANIM_CODE>
				<ANIM_LAG>0</ANIM_LAG>
			</UseTemplate>
		</Component>
		<!-- Le support disparaît avec la tablette. Le saut de la glace à la planche se fait quand rien n'est visible -->
		<Component ID="TABLETTE_SUPPORT_VISIBLE">
			<UseTemplate Name="ASOBO_GT_Component_Visibility_Template">
				<NODE_ID>TAB_SUPPORT</NODE_ID>
				<COMPONENT_ID>VISIBLE_TAB_SUPPORT</COMPONENT_ID>
				<VISIBILITY_CODE>(L:1:TBM960_TAB_POS, number) 50 &gt;=</VISIBILITY_CODE>
			</UseTemplate>
			<UseTemplate Name="ASOBO_GT_Component_Visibility_Template">
				<NODE_ID>TAB_GRIFFES</NODE_ID>
				<COMPONENT_ID>VISIBLE_TAB_GRIFFES</COMPONENT_ID>
				<VISIBILITY_CODE>(L:1:TBM960_TAB_POS, number) 50 &gt;=</VISIBILITY_CODE>
			</UseTemplate>
		</Component>
		<Component ID="TABLETTE_CORPS_VISIBLE">
			<UseTemplate Name="ASOBO_GT_Component_Visibility_Template">
				<NODE_ID>TAB_CORPS</NODE_ID>
				<COMPONENT_ID>VISIBLE_TAB_CORPS</COMPONENT_ID>
				<VISIBILITY_CODE>(L:1:TBM960_TAB_POS, number) 50 &gt;= (L:1:TBM960_TAB_POS, number) 47 &lt; or</VISIBILITY_CODE>
			</UseTemplate>
		</Component>
		<!-- La page n'est dessinée que sur la glace : rangée, la tablette montre sa vitre noire -->
		<Component ID="TABLETTE_ECRAN_VISIBLE">
			<UseTemplate Name="ASOBO_GT_Component_Visibility_Template">
				<NODE_ID>TBM960_ECRAN_T</NODE_ID>
				<COMPONENT_ID>VISIBLE_TBM960_ECRAN_T</COMPONENT_ID>
				<VISIBILITY_CODE>(L:1:TBM960_TAB_POS, number) 50 &gt;=</VISIBILITY_CODE>
			</UseTemplate>
		</Component>
		<!-- Lumière de la vitre : la même règle que les écrans de l'avion. L:1:TBM960_LUM_ECRANS, écrite par le poste d'après le capteur de lumière du jeu, vaut 0,0032 la nuit (64 cd/m²) et 1 en plein soleil (20 000 cd/m²). Le réglage « Brightness » de la tablette s'y ajoute, dans sa page. Sans cette règle, la vitre éclaire à 20 000 cd/m² jour et nuit -->
		<Component ID="TABLETTE_ECRAN_LUEUR">
			<UseTemplate Name="ASOBO_GT_Component_Emissive_Template">
				<NODE_ID>TBM960_ECRAN_T</NODE_ID>
				<COMPONENT_ID>LUEUR_TBM960_ECRAN_T</COMPONENT_ID>
				<EMISSIVE_CODE>(L:1:TBM960_LUM_ECRANS, number) 0.0032 max</EMISSIVE_CODE>
			</UseTemplate>
		</Component>
		<!-- Clic sur une pince de droite : la tablette se range dans la planche. Pas de zone autour de l'écran : le jeu prend la boîte entière du noeud, la page ne recevrait plus les clics -->
		<Component ID="TABLETTE_RANGER_H">
			<UseTemplate Name="ASOBO_CT_Simple_Interaction_Template">
				<IN_BASE_NAME>TAB_ZONE_PINCE_H</IN_BASE_NAME>
				<IE_TYPE>HANDLING</IE_TYPE>
				<IE_NAME>TABLETTE_PINCE_H</IE_NAME>
				<SaveParameters ID="Interaction_Parameters">
					<TOOLTIPS_TITLE>(L:1:TBM960_TAB_VISIBLE, number) 0 &gt; if{ 'Tablet: stow' } els{ 'Tablet: mount on window' }</TOOLTIPS_TITLE>
					<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>
				</SaveParameters>
				<NO_TOOLTIP_VALUE/>
				<ON_EVENT>(L:1:TBM960_TAB_VISIBLE, number) 0 &gt; ! (&gt;L:1:TBM960_TAB_VISIBLE, number)</ON_EVENT>
			</UseTemplate>
		</Component>
		<Component ID="TABLETTE_RANGER_B">
			<UseTemplate Name="ASOBO_CT_Simple_Interaction_Template">
				<IN_BASE_NAME>TAB_ZONE_PINCE_B</IN_BASE_NAME>
				<IE_TYPE>HANDLING</IE_TYPE>
				<IE_NAME>TABLETTE_PINCE_B</IE_NAME>
				<SaveParameters ID="Interaction_Parameters">
					<TOOLTIPS_TITLE>(L:1:TBM960_TAB_VISIBLE, number) 0 &gt; if{ 'Tablet: stow' } els{ 'Tablet: mount on window' }</TOOLTIPS_TITLE>
					<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>
				</SaveParameters>
				<NO_TOOLTIP_VALUE/>
				<ON_EVENT>(L:1:TBM960_TAB_VISIBLE, number) 0 &gt; ! (&gt;L:1:TBM960_TAB_VISIBLE, number)</ON_EVENT>
			</UseTemplate>
		</Component>
		<!-- Clic sur la partie qui dépasse du logement, ou sur le logement vide : la tablette sort ou se range -->
		<Component ID="TABLETTE_SORTIR">
			<UseTemplate Name="ASOBO_CT_Simple_Interaction_Template">
				<IN_BASE_NAME>TAB_ZONE_LOGEMENT</IN_BASE_NAME>
				<IE_TYPE>HANDLING</IE_TYPE>
				<IE_NAME>TABLETTE_LOGEMENT</IE_NAME>
				<SaveParameters ID="Interaction_Parameters">
					<TOOLTIPS_TITLE>(L:1:TBM960_TAB_VISIBLE, number) 0 &gt; if{ 'Tablet: stow here' } els{ 'Tablet: mount on window' }</TOOLTIPS_TITLE>
					<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>
				</SaveParameters>
				<NO_TOOLTIP_VALUE/>
				<ON_EVENT>(L:1:TBM960_TAB_VISIBLE, number) 0 &gt; ! (&gt;L:1:TBM960_TAB_VISIBLE, number)</ON_EVENT>
			</UseTemplate>
		</Component>
		<!-- Bouton rouge, sur la tranche du haut : allume ou éteint l'écran -->
		<Component ID="TABLETTE_ALIMENTATION">
			<UseTemplate Name="ASOBO_CT_Simple_Interaction_Template">
				<IN_BASE_NAME>TAB_ZONE_BOUTON</IN_BASE_NAME>
				<IE_TYPE>HANDLING</IE_TYPE>
				<IE_NAME>TABLETTE_ALIMENTATION</IE_NAME>
				<SaveParameters ID="Interaction_Parameters">
					<TOOLTIPS_TITLE>(L:1:TBM960_TAB_ALLUMEE, number) 0 &gt; if{ 'Tablet: screen off' } els{ 'Tablet: screen on' }</TOOLTIPS_TITLE>
					<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>
				</SaveParameters>
				<NO_TOOLTIP_VALUE/>
				<ON_EVENT>(L:1:TBM960_TAB_ALLUMEE, number) 0 &gt; ! (&gt;L:1:TBM960_TAB_ALLUMEE, number)</ON_EVENT>
			</UseTemplate>
		</Component>
	</CompileBehaviors>
</ModelInfo>
''' % GUID
PANEL = """; TBM 960 : ecran de la tablette Raystudio, dessine sur la vitre du modele TBM960_TABLETTE
; texture = nom de la matiere de la vitre, sans $ [D] page panel.cfg. Cette section n'existe que dans ce fichier [D] page Modular SimObject Merging
; 1464 x 984 points pour une dalle de 244 x 164 mm : 6 points par millimetre

[Version]
major = 1
minor = 1

; tablette
[VCockpit04]
size_mm = 1464,984
pixel_size = 1464,984
texture = TBM960_ECRAN_T
background_color = 0,0,0
htmlgauge00 = Rays/TBM960/Tablette/TBM960_Tablette.html?Index=4, 0, 0, 1464, 984
"""
ATTACHE = """; tablette Raystudio : sur la glace du pilote avec son support a ventouses, ou rangee dans le logement de la planche
; accroche au modele interieur, comme le poste : ses zones de clic et sa vitre recoivent la souris [D] pages attached_objects.cfg et panel.cfg
; always_execute_model_behavior = 1 : le mouvement et le suivi de la porte continuent en vue exterieure [D]
[SIM_ATTACHMENT.%d]
attachment_root="SimObjects/Airplanes/Rays_TBM960_Nez/attachments/Rays/TBM960_Tablette/"
attachment_file="model/TBM960_TABLETTE.xml"
attach_to_model="interior"
attach_to_model_minsize=0
attach_offset=0,0,-1.10
always_execute_model_behavior=1
alias="TBM960_TABLETTE"
"""
VARIABLES = """; variables de la tablette gardees d'un vol a l'autre et valeurs de depart, a ajouter dans [LocalVars_EX1] de systems.cfg (la numerotation suit celle du fichier)
; TAB_POS n'y est pas : le module la calcule tout seul au chargement
LocalVar.N = TBM960_TAB_VISIBLE
LocalVarDefault.N = 1
LocalVar.N = TBM960_TAB_ALLUMEE
LocalVarDefault.N = 1
LocalVar.N = TBM960_TAB_LUM
LocalVarDefault.N = 70
"""


OEIL = (.32004, .56632, -3.61952); OEIL_CFG = "-15.484, -1.050, 1.858"            # point de l'oeil : repere des modeles (gauche, haut, avant) et ligne eyepoint de cameras.cfg


def camera(S, C, g, cap, tan, recul=.270, monte=.0095):
    """vue rapprochee : l'oeil dans l'axe de l'ecran, a recul metres. InitialXyz : droite, haut, avant depuis l'oeil ; InitialPbh : tangage positif vers le haut, cap positif vers la droite, comme les autres vues"""
    h, p = np.radians([cap, tan]); haut = np.array([np.sin(h) * np.sin(p), np.cos(p), -np.cos(h) * np.sin(p)])                     # monte : l'oeil un peu au-dessus de l'axe ; la barre d'outils du jeu, invisible, prend les clics tout en haut de l'image
    x, y, z = [float(c - recul * v + monte * w) for c, v, w in zip(C, g, haut)]; t = """; ---------- Vue rapprochee de la tablette Raystudio, quand elle est sur la glace du pilote ----------
; InitialXyz compte depuis eyepoint = %s. Cadrage verifie dans le jeu
[CAMERADEFINITION.%d]
Title = "INSTRUMENT_TABLETTE"
UITitle = "Tablet"
GUID = {%s}
Description = "Tablette Raystudio sur la glace du pilote"
Origin = "Virtual Cockpit"
Category = "Cockpit"
SubCategory = "Instrument"
SubCategoryItem = "None"
InitialZoom = 0.30
InitialXyz = %.3f, %.3f, %.3f
InitialPbh = %.1f, 0.0, %.1f
""" % (OEIL_CFG, 35, str(uuid.uuid5(uuid.NAMESPACE_URL, "Rays/TBM960_Nez/camera/INSTRUMENT_TABLETTE")).upper(), OEIL[0] - x, y - OEIL[1], z - OEIL[2], tan, cap)
    p = os.path.join(S, "config", "cameras_tablette_extrait.cfg"); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8", newline="").write(t); return OEIL[0] - x, y - OEIL[1], z - OEIL[2]


def ecrit(S):
    e = lambda p, t: (os.makedirs(os.path.dirname(p), exist_ok=True), open(p, "w", encoding="utf-8", newline="").write(t)); e(os.path.join(S, "model", "TBM960_TABLETTE.xml"), XML); e(os.path.join(S, "panel", "panel.cfg"), PANEL); e(os.path.join(S, "config", "attached_objects_extrait.cfg"), ATTACHE % 12); e(os.path.join(S, "config", "variables_extrait.cfg"), VARIABLES)
    e(os.path.join(S, "texture", "TBM960_TABLETTE_ALBD.png.xml"), '<BitmapConfiguration><BitmapSlot>MTL_BITMAP_DECAL0</BitmapSlot><UserFlags Type="_DEFAULT">+QUALITYHIGH</UserFlags></BitmapConfiguration>'); e(os.path.join(S, "texture", "TBM960_TABLETTE_COMP.png.xml"), '<BitmapConfiguration><BitmapSlot>MTL_BITMAP_METAL_ROUGH_AO</BitmapSlot><ForceNoAlpha>true</ForceNoAlpha></BitmapConfiguration>'); e(os.path.join(S, "texture", "TBM960_TABLETTE_NORM.png.xml"), NORM_XML)


if __name__ == "__main__":
    ecrit(S); import xml.dom.minidom as m; m.parseString(XML.encode("utf-8")); print("ecrit", S, GUID)
