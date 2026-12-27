# -*- coding: utf-8 -*-
"""Comportements MSFS 2024 du fuselage : portes, coffre, issue de secours, trappes, prise de parc, gouvernes et compensateurs. S'ajoute a comportements.MODELES.

Depuis la coupe en quatre modeles (src/decoupe.py), chaque comportement est ecrit une seule fois, dans le modele qui porte ses noeuds : TBM960_FUSELAGE (remplissage d'oxygene), TBM960_EMPENNAGE (gouvernes et
compensateurs), TBM960_PORTES (tous les ouvrants, prise de parc, eclairages qui suivent les portes) ; TBM960_CABINE n'en a aucun.

Chaque ouvrant suit un point interactif du simulateur (flight_model.cfg) : un clic dessus, la touche des portes, l'embarquement des passagers ou
l'avatar le font bouger de la meme facon. Au sol seulement : une porte ouverte en vol fait echouer le vol. Gabarits : pages Common\\Shared\\Templates\\Common et Doors du SDK."""
import comportements as C

GOAL, OPEN = "INTERACTIVE POINT GOAL:'%s'_n", "INTERACTIVE POINT OPEN:'%s'_n"
# point interactif, animation, zones de clic (noeuds : la premiere porte aussi l'animation), titre, note
OUVRANTS = [("PorteCabine", "PORTE_CABINE", ["PORTE_CABINE_MESH", "ESCALIER_MESH"], "Porte de cabine", "poignee, porte, escalier puis main courante, dans cet ordre"),
            ("PortePilote", "PORTE_PILOTE", ["PORTE_PILOTE_MESH"], "Porte pilote", "poignee, porte, puis marchepied"),
            ("CoffreAvant", "PORTE_COFFRE", ["PORTE_SOUTE_MESH"], "Coffre avant", "loquets, puis porte"),
            ("IssueSecours", "ISSUE_SECOURS", ["ISSUE_MESH", "ISSUE_BAIE_MESH"], "Issue de secours", "poignee, bascule, puis depose")]
APRES_EXPORT = ("ISSUE_BAIE_MESH",)                                               # noeuds poses par une etape de paquet.py : absents de l'export brut
NOTES = {"ISSUE_BAIE_MESH": "Issue de secours ouverte : elle est posee dans la cabine ; un clic dans la baie vide la remet en place. ISSUE_BAIE_MESH : voile invisible, pose par baie_issue.py"}


def bascule(point):
    return "(A:SIM ON GROUND, Bool) if{ (A:%s, Percent) ! 100 * (&gt;A:%s, Percent) }" % (GOAL % point, GOAL % point)


def ouvrant(point, anim, zones, titre, note):
    t = """		<!-- %s : %s. Clic au sol, ou touche des portes du simulateur -->
		<Component ID="OUVRANT_%s">
			<UseTemplate Name="ASOBO_CT_Interactive_Point_Toggle_Template">
				<POINT_ID>'%s'_n</POINT_ID>
				<IN_BASE_NAME>%s</IN_BASE_NAME>
				<IE_NAME>%s</IE_NAME>
				<ANIM_NAME>%s</ANIM_NAME>
				<TOGGLE_INTERACTIVE_POINT>%s</TOGGLE_INTERACTIVE_POINT>
				<SaveParameters ID="Interaction_Parameters">
					<TOOLTIPS_TITLE>'%s'</TOOLTIPS_TITLE>
					<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>
				</SaveParameters>
				<IE_TOOLTIP_DESCRIPTION_ID>@TT_Package.ACTION.OPEN_CLOSE</IE_TOOLTIP_DESCRIPTION_ID>
				<NO_TOOLTIP_VALUE/>
			</UseTemplate>
		</Component>
""" % (titre, note, anim, point, zones[0], anim, anim, bascule(point), titre)
    for k, z in enumerate(zones[1:], 2):
        t += "\t\t<!-- %s -->\n" % NOTES[z] if z in NOTES else ""
        t += """		<Component ID="OUVRANT_%s_%d">
			<UseTemplate Name="ASOBO_CT_Simple_Interaction_Template">
				<IN_BASE_NAME>%s</IN_BASE_NAME>
				<IE_NAME>%s_%d</IE_NAME>
				<ON_EVENT>%s</ON_EVENT>
				<SaveParameters ID="Interaction_Parameters">
					<TOOLTIPS_TITLE>'%s'</TOOLTIPS_TITLE>
					<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>
				</SaveParameters>
				<IE_TOOLTIP_DESCRIPTION_ID>@TT_Package.ACTION.OPEN_CLOSE</IE_TOOLTIP_DESCRIPTION_ID>
				<NO_TOOLTIP_VALUE/>
			</UseTemplate>
		</Component>
""" % (anim, k, z, anim, k, bascule(point), titre)
    return t


PARC = """		<!-- Trappe de la prise de parc : elle s'ouvre d'un clic, et toute seule quand un groupe de parc se branche -->
		<Component ID="TRAPPE_GPU_CLIC">
			<UseTemplate Name="ASOBO_CT_Simple_Interaction_Template">
				<IN_BASE_NAME>%s</IN_BASE_NAME>
				<IE_NAME>TRAPPE_GPU</IE_NAME>
				<ON_EVENT>(A:SIM ON GROUND, Bool) if{ (L:1:TBM960_TRAPPE_GPU_OUVERTE, Bool) ! (L:1:TBM960_GPU_CABLE, number) 0 &gt; or (&gt;L:1:TBM960_TRAPPE_GPU_OUVERTE, Bool) }</ON_EVENT>
				<SaveParameters ID="Interaction_Parameters">
					<TOOLTIPS_TITLE>'Prise de parc : trappe'</TOOLTIPS_TITLE>
					<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>
				</SaveParameters>
				<IE_TOOLTIP_DESCRIPTION_ID>@TT_Package.ACTION.OPEN_CLOSE</IE_TOOLTIP_DESCRIPTION_ID>
				<NO_TOOLTIP_VALUE/>
			</UseTemplate>
		</Component>
		<Component ID="TRAPPE_GPU_MOUVEMENT">
			<UseTemplate Name="ASOBO_GT_Anim_Template">
				<ANIM_NAME>TRAPPE_GPU</ANIM_NAME>
				<ANIM_CODE>(L:1:TBM960_TRAPPE_GPU_OUVERTE, Bool) 100 * (A:INTERACTIVE POINT OPEN:'PriseParc'_n, Percent) 0 &gt; 100 * max</ANIM_CODE>
				<ANIM_LAG>85</ANIM_LAG>
			</UseTemplate>
		</Component>
		<!-- Cable et prise du groupe de parc : caches tant qu'aucun groupe n'est branche ; ils n'apparaissent que trappe ouverte -->
		<Component ID="CABLE_GPU">
			<UseTemplate Name="ASOBO_GT_Component_Visibility_Template">
				<NODE_ID>GPU_CABLE</NODE_ID>
				<COMPONENT_ID>VISIBILITE_CABLE_GPU</COMPONENT_ID>
				<VISIBILITY_CODE>(A:INTERACTIVE POINT OPEN:'PriseParc'_n, Percent) 75 &gt;</VISIBILITY_CODE>
			</UseTemplate>
		</Component>
"""
APPEL = """		<!-- Clic sur la prise, trappe ouverte : appelle le groupe de parc Raystudio (module TBM960_GroupeParc) et le branche ; nouveau clic, sur la prise ou sur la fiche branchée : il se débranche et repart. La trappe ne se referme pas sur le câble -->
		<Component ID="GROUPE_DE_PARC_APPEL">
			<UseTemplate Name="ASOBO_CT_Simple_Interaction_Template">
				<IN_BASE_NAME>%s</IN_BASE_NAME>
				<IE_NAME>GROUPE_DE_PARC</IE_NAME>
				<ON_EVENT>(A:SIM ON GROUND, Bool) (A:INTERACTIVE POINT OPEN:'PriseParc'_n, Percent) 1 &lt; and if{ (L:1:TBM960_GPU_DEMANDE, number) ! sp0 l0 (&gt;L:1:TBM960_GPU_DEMANDE, number) l0 (&gt;L:1:TBM960_GPU_BRANCHER, number) }</ON_EVENT>
				<SaveParameters ID="Interaction_Parameters">
					<TOOLTIPS_TITLE>'Groupe de parc : appeler, renvoyer'</TOOLTIPS_TITLE>
					<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>
				</SaveParameters>
				<IE_TOOLTIP_DESCRIPTION_ID>@TT_Package.ACTION.TOGGLE</IE_TOOLTIP_DESCRIPTION_ID>
				<NO_TOOLTIP_VALUE/>
			</UseTemplate>
		</Component>
"""
OXYGENE = """		<!-- Porte de remplissage d'oxygene, dans le carenage droit -->
		<Component ID="TRAPPE_OXYGENE">
			<UseTemplate Name="ASOBO_CT_Toggle_Interaction_Template">
				<IN_BASE_NAME>%s</IN_BASE_NAME>
				<IE_NAME>TRAPPE_OXYGENE</IE_NAME>
				<ANIM_NAME>TRAPPE_OXYGENE</ANIM_NAME>
				<VAR_NAME>TBM960_TRAPPE_OXYGENE_OUVERTE</VAR_NAME>
				<VAR_SCOPE>L:1</VAR_SCOPE>
				<SET_CONDITION>(A:SIM ON GROUND, Bool)</SET_CONDITION>
				<LERP_MANUALLY>True</LERP_MANUALLY>
				<PROGRESS_VAR_NAME>TBM960_TRAPPE_OXYGENE_POSITION</PROGRESS_VAR_NAME>
				<PROGRESS_PER_SECOND>1</PROGRESS_PER_SECOND>
				<SaveParameters ID="Interaction_Parameters">
					<TOOLTIPS_TITLE>'Oxygène'</TOOLTIPS_TITLE>
					<TOOLTIPS_TITLE_IS_DYNAMIC>True</TOOLTIPS_TITLE_IS_DYNAMIC>
				</SaveParameters>
				<IE_TOOLTIP_DESCRIPTION_ID>@TT_Package.ACTION.OPEN_CLOSE</IE_TOOLTIP_DESCRIPTION_ID>
				<NO_TOOLTIP_VALUE/>
			</UseTemplate>
		</Component>
"""


def eclaire(ident, points, circuit, evenement, note):
    """Eclairage qui suit les portes, comme le contacteur du cadre : allume a l'ouverture, eteint a la fermeture ; entre les deux, le joueur garde la main. Au chargement, un premier ordre met la lampe d'accord avec la porte (variable _PRET)."""
    ouvert = " ".join("(A:%s, Percent) 3 &gt;" % (OPEN % p) for p in points) + " or" * (len(points) - 1)
    return """		<!-- %s -->
		<Component ID="%s">
			<UseTemplate Name="ASOBO_Update_Template">
				<UPDATE_FREQUENCY>2</UPDATE_FREQUENCY>
				<UPDATE_CODE>%s sp0 l0 (L:1:TBM960_%s, Bool) != (L:1:TBM960_%s_PRET, Bool) ! or if{ 1 (&gt;L:1:TBM960_%s_PRET, Bool) l0 (&gt;L:1:TBM960_%s, Bool) '%s'_n l0 (&gt;K:2:%s) }</UPDATE_CODE>
			</UseTemplate>
		</Component>
""" % (note, ident, ouvert, ident, ident, ident, ident, circuit, evenement)


# les feux de type cabine n'eclairent que la vue interieure [D] page systems.cfg ; notre cabine est dans le modele exterieur : circuits de feu de logo (coffre) et de reconnaissance (cabine), que le TBM n'a pas, empruntes pour elle
ECLAIRAGE = (("CoffreAvant",), eclaire("ECLAIRAGE_COFFRE", ("CoffreAvant",), "CircuitCoffre", "LOGO_LIGHTS_SET", "Lampe du coffre avant : elle suit la porte du coffre")), (("PorteCabine", "PortePilote"), eclaire("ECLAIRAGE_CABINE", ("PorteCabine", "PortePilote"), "CircuitCabine", "RECOGNITION_LIGHTS_SET", "Lampes de cabine : elles suivent la porte de cabine et la porte pilote"))


def anime(ident, anim, code, note):
    return """		<!-- %s -->
		<Component ID="%s">
			<UseTemplate Name="ASOBO_GT_Anim_Template">
				<ANIM_NAME>%s</ANIM_NAME>
				<ANIM_CODE>%s</ANIM_CODE>
			</UseTemplate>
		</Component>
""" % (note, ident, anim, code)


def tab(var, bas, haut):
    """le compensateur va a l'oppose de l'effet demande ; course officielle differente dans les deux sens."""
    return "(A:%s, degrees) neg s0 0 &lt; if{ l0 %g / } els{ l0 %g / } 50 * 50 + 0 max 100 min" % (var, bas, haut)


GOUVERNES = (anime("DIRECTION", "GOUVERNE_DIRECTION", "(A:RUDDER DEFLECTION PCT, percent) 100 + 2 /", "Direction : 0 = 26 degres a gauche, 50 = neutre, 100 = 35 degres a droite")
             + anime("PROFONDEUR", "GOUVERNE_PROFONDEUR", "(A:ELEVATOR DEFLECTION PCT, percent) 100 + 2 /", "Profondeur : 0 = 10 degres a piquer, 50 = neutre, 100 = 30 degres a cabrer")
             + anime("COMPENSATEUR_LACET", "COMPENSATEUR_DIRECTION", tab("RUDDER TRIM", 9.5, 13.5), "Compensateur de direction : 9,5 degres pour virer a droite, 13,5 a gauche")
             + anime("COMPENSATEUR_TANGAGE", "COMPENSATEUR_PROFONDEUR", tab("ELEVATOR TRIM POSITION", 15, 20), "Compensateurs de profondeur : 15 degres vers le bas pour cabrer, 20 vers le haut pour piquer"))


def textes(noeuds=None, anims=None):
    """comportements de chaque modele, complets, ou limites aux noeuds et animations qui existent (essais partiels)."""
    ok = lambda z: noeuds is None or z in noeuds or z in APRES_EXPORT; an = lambda a: anims is None or a in anims; P = E = F = ""
    for p, a, z, titre, note in OUVRANTS:
        z = [x for x in z if ok(x)]
        if z and z[0] not in APRES_EXPORT and an(a): P += ouvrant(p, a, z, titre, note)
    P += "".join(t for _, t in ECLAIRAGE)
    if ok(ZONE_GPU) and an("TRAPPE_GPU"): P += PARC % ZONE_GPU
    if ok(ZONE_PRISE): P += APPEL % ZONE_PRISE
    if ok(ZONE_OXY) and an("TRAPPE_OXYGENE"): F += OXYGENE % ZONE_OXY
    for bloc in GOUVERNES.split("\t\t<!-- ")[1:]:
        if an(bloc.split("<ANIM_NAME>")[1].split("<")[0]): E += "\t\t<!-- " + bloc
    return dict(TBM960_FUSELAGE=C.REGLAGES + F if F else "", TBM960_EMPENNAGE=E, TBM960_PORTES=C.REGLAGES + P, TBM960_CABINE="")      # CONFIG : reglages communs des clics, la ou il y a des clics


ZONE_GPU, ZONE_OXY, ZONE_PRISE = "GPU_TRAPPE_MESH", "KARMAN_PORTE_OXY_MESH", "PRISE_DE_PARC_MESH"                     # noms definitifs a l'integration
C.MODELES.update(textes())
