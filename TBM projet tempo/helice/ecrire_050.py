# -*- coding: utf-8 -*-
"""Version 0.5.0 : depart, regime et arret de l'helice. Remplace ou s'arrete : chaque texte cherche doit exister une seule fois ; rien n'est ecrit si un seul manque.
python ecrire_050.py <dossier TBM projet tempo> [ecrire]"""
import io, os, re, sys
T = sys.argv[1]; ECRIRE = "ecrire" in sys.argv[2:]
R = os.path.join(T, "avion", "projet", "paquet", "PackageSources", "SimObjects", "Airplanes", "Rays_TBM960_Nez"); INTEG = os.path.join(T, "avion", "projet", "integration")
F = {}


def lit(p):
    if p not in F:
        b = open(p, "rb").read().decode("utf-8"); F[p] = [b, "\r\n" if "\r\n" in b else "\n", b.replace("\r\n", "\n")]
    return F[p]


def remplace(p, a, b, n=1):
    f = lit(p); k = f[2].count(a); assert k == n, "%s : %d fois au lieu de %d : %r" % (os.path.basename(p), k, n, a[:90]); f[2] = f[2].replace(a, b)


def cle(p, nom, valeur, note, garde_note=False):
    """remplace la valeur et le commentaire d'une cle, ecrite une seule fois en debut de ligne"""
    f = lit(p); m = re.findall(r"^%s=.*$" % re.escape(nom), f[2], re.M); assert len(m) == 1, (os.path.basename(p), nom, len(m)); l = "%s=%s" % (nom, valeur)
    f[2] = f[2].replace(m[0], l + (" " * max(1, 41 - len(l)) + "; " + note if note else "")); print("%-22s %-34s -> %s" % (os.path.basename(p), m[0].split(";")[0].strip()[:34], valeur[:70]))


# ================================================================== 1. comportements.py : l'automatisme de l'helice, l'echange des versions, le capot
P = os.path.join(T, "avion", "src", "comportements.py")
remplace(P, '''CALAGE = """		<!-- Calage des pales : image = 90 moins l'angle à la station 30 in. Drapeau 86,1° = image 3,9 ; petit pas 19,5° = 70,5 ; inversion -9,3° = 99,3 -->
''', '''# ------------------------------------------------------------------ depart, regime et arret de l'helice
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
""" % "\\n".join("\\t\\t\\t\\t\\t" + l for l in REGIME)
CALAGE = """		<!-- Calage des pales : image = 90 moins l'angle à la station 30 in. Drapeau 86,1° = image 3,9 ; petit pas 19,5° = 70,5 ; inversion -9,3° = 99,3.
		     Pendant les phases de drapeau, l'angle de l'automatisme HELICE_REGIME l'emporte s'il est plus grand que celui du simulateur -->
''')
remplace(P, "				<ANIM_CODE>90 (A:PROP BETA:1, degrees) - dnor</ANIM_CODE>\n", "				<ANIM_CODE>90 (A:PROP BETA:1, degrees) (L:1:TBM960_BETA, number) 11 &gt; (L:1:TBM960_BETA, number) 100 + * 100 - max - dnor</ANIM_CODE>\n")
remplace(P, '''""" + CALAGE

ARRET = "(A:SIM ON GROUND, Bool) (A:GENERAL ENG COMBUSTION:1, Bool) ! and"       # les portes ne s'ouvrent qu'au sol, moteur arrete
''', '''""" + CALAGE + DEPART

ARRET = "(A:SIM ON GROUND, Bool) (A:GENERAL ENG COMBUSTION:1, Bool) ! and (A:PROP RPM:1, rpm) 10 &lt; and"       # les portes ne s'ouvrent qu'au sol, moteur arrete et helice immobile
''')
remplace(P, "clic sur la porte. Au sol, moteur arrêté%s -->", "clic sur la porte. Au sol, moteur arrêté, hélice immobile%s -->")
remplace(P, '''+ porte("DROIT", "D", "Capot moteur droit")
''', '''+ porte("DROIT", "D", "Capot moteur droit") + """		<!-- Air chaud des deux échappements, dès l'allumage ; aucune fumée, comme sur les films. Nœuds écrits par noeuds_effets.py : axe Y dans le sens des gaz -->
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
''')

# ================================================================== 2. engines.cfg du paquet et son extrait
for p in (os.path.join(R, "common", "config", "engines.cfg"), os.path.join(INTEG, "engines_helice.cfg")):
    cle(p, "propeller_moi", "13", "slug.ft2 [E] : 6 pour les pales seules, le reste pour le moyeu, le reducteur et la turbine libre ; regle sur la montee au demarreur et l'arret en 40 s des films")
    cle(p, "beta_max", "65", "[E] limite haute de la regulation. Calage calcule en croisiere a 330 kt : environ 51 degres. La butee reelle est le drapeau, impose par TBM960_HELICE.xml")
    cle(p, "minimum_on_ground_beta", "8", "[E] petit pas au sol, moteur au ralenti : vise 1 117 tr/min et 3 % de couple. Au moins 3 degres sous les 11 de HELICE_REGIME, pour rendre la main sans a-coup")
    cle(p, "beta_forced_prop_pitch_rate", "0", "[D] l'angle impose est pris tout de suite, sans etre borne par beta_max : le drapeau est a 86,1. Les vitesses relevees sur les films sont dans HELICE_REGIME")
    cle(p, "prop_auto_feathering_available", "0", "le drapeau automatique demanderait un circuit CIRCUIT_AUTO_FEATHER et n'a qu'une vitesse ; HELICE_REGIME en a deux [D] [E]")
    cle(p, "prop_mod_aspect_ratio", "3.6", "quatre pales simulees avec la surface de cinq : 4.5 mesure sur le modele, x 4 / 5 [E]")
    remplace(p, "; Si l'helice s'emballe en inversion, ajouter ces trois lignes puis regler avec l'outil Propeller RPM Limiter Analysis [E] :\n", "; Si l'helice s'emballe en inversion, ajouter ces trois lignes puis regler avec l'outil Propeller RPM Limiter Analysis [E].\n"
             "; Position -0.02 et non 0 : a 0, le limiteur agirait aussi en descente au ralenti, helice regulee a 1 925, et couperait le carburant [E] :\n")
    remplace(p, "; prop_rpm_limiter_ff_governor_active_below_throttle_pos=0\n", "; prop_rpm_limiter_ff_governor_active_below_throttle_pos=-0.02\n")

p = os.path.join(R, "common", "config", "engines.cfg")
remplace(p, "; Demarrage : 8 % allumage, 20 % demarreur seul, 45 % coupure du demarreur, 50 % seuil de ralenti, 58,5 % ralenti\n",
         "; Demarrage, releve sur les films : 7 % a 3 s, 12,5 % a 6 s, 14,8 % a 10 s au demarreur seul ; allumage ; 46,5 % a 32 s, coupure du demarreur ; 58 % a 37 s, ralenti\n")
cle(p, "starter_N1_max_pct", "16", "demarreur seul : 15 a 17 % sur les films")
cle(p, "starter_N1_rate", "0.27", "[E] cale sur les trois points releves ; defaut 0.3")
cle(p, "min_n1_for_combustion", "8", "Ng qui entretient la flamme sans demarreur [D] ; l'allumage est donne a 9,5 s par HELICE_REGIME, au-dessus de 8 % [O1 4.4.26]")
cle(p, "min_n1_for_starter_cutoff", "46.5", "46 a 47 % sur les films ; 45 dans le manuel [O1 4.4.27]")
cle(p, "n1_start_combustion_max_rate", "1.5", "[E] 14,8 a 46,5 % en 22 s ; defaut 2")
cle(p, "itt_tc", "0.4", "[E] 350 a 420 C trois secondes apres l'allumage ; le defaut 0 laisserait l'indication immobile")
cle(p, "itt_maxcorrection", "350", "Rankine/s : montee relevee jusqu'a 180 C par seconde ; defaut 50")
cle(p, "high_fuel_flow", "632", "a 100 % de Ng [E] ; donne les 593 livres/h officielles (88,5 gallons/h) a 96,7 %, plein couple au niveau de la mer [O1 5.11.6]")
cle(p, "N1_to_oil_pressure_table", "0:0, 0.08:0.01, 0.13:0.2, 0.145:0.31, 0.17:0.41, 0.19:0.49, 0.21:0.585, 0.24:0.68, 0.275:0.77, 0.304:0.84, 0.37:0.886, 0.453:0.92, 0.579:0.96, 0.955:0.99, 1:1", "")
remplace(p, "; Ng (0 a 1) : part de la pression maximale [D]\n", "; Ng (0 a 1) : part de la pression maximale, relevee sur deux films (montee et arret) : 48 psi a 17,7 %, 103 a 30,4, 113 a 45, 118 au ralenti, 122 a pleine puissance\n")
cle(p, "RPM_on_TP_torque_table", "370:56.5, 475:43.1, 615:34.3, 780:19.2, 1010:10.2, 1200:4.36, 1480:2.45, 1800:1.15, 1925:1, 2100:0.92", "")
remplace(p, "; Regime de l'helice : facteur sur le couple, neutre [D]\n", "; Regime de l'helice : facteur sur le couple, ajuste sur 84 releves d'un film a 1 % pres ; vaut 1 au regime nominal. Une turbine libre donne plus de couple quand l'helice est freinee\n")
cle(p, "n1_to_shaft_torque_table", "0:0, 42:0.0012, 58.6:0.0041, 71:0.019, 80.6:0.08, 84.9:0.183, 88.9:0.39, 91.9:0.595, 94.4:0.805, 96.8:1.01", "")
remplace(p, "; Ng corrige : part du couple maximal, exemple de la documentation [D] ; donne 91 % a 96,8 %, contre 92 % dans l'exemple officiel [O1 7.6.14]\n",
         "; Ng corrige : part du couple maximal, a 1 925 tr/min, ajustee sur 84 releves d'un film. Dix points, le maximum permis. Va avec corrected_commanded_Ne_table : ne pas changer l'une sans l'autre\n")
X = [(-25, 87), (-0.25, 87), (0, 58.6), (0.08, 80.6), (0.16, 83.9), (0.24, 86), (0.4, 89), (0.6, 92), (0.8, 94.3), (1.02, 96.9), (1.05, 61), (8, 80.6), (16, 83.9), (24, 86), (40, 89), (60, 92), (80, 94.3), (102, 96.9), (120, 96.9)]
nb = lambda v: ("%g" % v); ligne = ", ".join(nb(y) for _, y in X)
remplace(p, "use_commanded_Ne_table=0                 ; loi lineaire entre ralenti et 100 % [D]\n", """use_commanded_Ne_table=0                 ; sans effet sur un turbopropulseur, d'apres le message d'Asobo du 8 juillet 2026 (forum officiel, fil 18165)
; Loi de la manette, simulateur 1.8.7 ou plus recent : Ng corrige demande selon l'altitude (ft), le nombre de Mach et la position de la manette. Le couple suit la manette
;   comme sur le film : manette 45 = couple 45, 61 = 67, 100 = 100 (en pour cent). Ralenti 58,6 ; inversion pleine 87 [E].
; Format [D] : altitudes : Mach : manette :: une ligne de Ng par couple altitude-Mach. Les bornes depassent largement le possible : a la limite exacte d'une table, le moteur
;   retomberait au ralenti (defaut signale par un developpeur dans le meme fil). Deux fois la meme loi sur l'axe de la manette, de -0,25 a 1,02 puis de 8 a 102 : la documentation
;   ne dit pas si la position s'ecrit de 0 a 1 ou de 0 a 100. Si le simulateur est plus ancien, la table est ignoree et la loi lineaire ci-dessus s'applique.
corrected_commanded_Ne_table=-20000, 100000 : -1, 5 : %s :: %s
""" % (", ".join(nb(x) for x, _ in X), " : ".join([ligne] * 4)))
s = lit(p); assert s[2].endswith("\n") or True
s[2] = s[2].rstrip("\n") + """

[DISABLED_CONTROLS]
DisablePropellerControls=1               ; le TBM 960 n'a pas de levier d'helice : sans cette ligne, un axe d'helice du joueur mettrait les pales en drapeau [D]
; DisableMixtureControls reste absent : a 1, le simulateur passerait au levier de condition, coupe au chargement, et le moteur ne s'allumerait plus sans une commande de plus [D]
"""

# ================================================================== 3. pieces accrochees : l'automatisme tourne meme quand l'helice n'est pas affichee
a = 'attachment_file="model/TBM960_HELICE.xml"\nattach_to_model="exterior"\nattach_to_model_minsize=0\n'; b = a + "; l'automatisme HELICE_REGIME (drapeau, depart, arret) doit tourner meme quand l'helice n'est pas affichee [D]\nalways_execute_model_behavior=1\n"
for q in (os.path.join(R, "presets", "Rays", "TBM960_Nez", "config", "attached_objects.cfg"), os.path.join(INTEG, "attached_objects_avion.cfg")):
    remplace(q, a, b)

# ================================================================== 4. modele commun : poussiere, neige et eau soulevees en inversion
q = os.path.join(R, "common", "model", "exterior.xml"); fx = ""
for nom, plus, note in (("DUST", "", "terre, sable, gravier"), ("SNOW", " (A:SURFACE CONDITION, enum) 1 != and", "neige"), ("TARMAC_WET", " (A:SURFACE CONDITION, enum) 1 == and", "piste mouillée")):
    fx += """			<UseTemplate Name="ASOBO_ET_FX_LANDING_REVERSEENGINE_%s">
				<FX_CONTACT_POINT_ID>'RoueAvant'_n</FX_CONTACT_POINT_ID>
				<FX_CODE>(A:SIM ON GROUND, Bool) (A:PROP BETA:1, degrees) 0 &lt; and (A:PROP RPM:1, rpm) 1200 &gt; and%s</FX_CODE>
				<FX_GRAPH_PARAM_0>engineIndex, 1</FX_GRAPH_PARAM_0>
			</UseTemplate>
""" % (nom, plus)
remplace(q, "	</CompileBehaviors>\n", "		<!-- Hélice en inversion au sol : poussière, neige ou eau soulevées autour de la roue avant, selon le sol -->\n		<Component ID=\"INVERSION_SOL\">\n" + fx + "		</Component>\n	</CompileBehaviors>\n")

# ================================================================== 5. version
q = os.path.join(T, "avion", "projet", "paquet", "PackageDefinitions", "rays-aircraft-tbm960-nez.xml")
remplace(q, '<AssetPackage Version="0.4.0">', '<AssetPackage Version="0.5.0">'); remplace(q, "[E] Version 0.4.0 : ", "[E] Version 0.5.0 : hélice animée du démarrage à l'arrêt ; 0.4.0 : ")

# ================================================================== 6. controles : la piece de l'helice, les tables, les nouveaux calculs
q = os.path.join(T, "avion", "src", "paquet.py")
remplace(q, '''                if a["alias"].startswith("TBM960_CALES"): dit(''', '''                if a["alias"] == "TBM960_HELICE": dit(a.get("always_execute_model_behavior") == "1", "TBM960_HELICE : automatisme actif meme helice cachee")
                if a["alias"].startswith("TBM960_CALES"): dit(''')
remplace(q, '''    # feux des pieces rattachees : effet present''', '''    # loi de la manette et tables de couple : format, croissance, bornes au-dela du possible, dix points au plus
    v = E.get(("TURBINEENGINEDATA", "corrected_commanded_ne_table"))
    if dit(v, "loi de la manette presente"):
        arg, val = [[[float(x) for x in b.split(",")] for b in m_.split(" : ")] for m_ in v.split(" :: ")]; dit(len(arg) == 3 and len(val) == len(arg[0]) * len(arg[1]) and all(len(l) == len(arg[2]) for l in val), "loi de la manette : %d altitudes x %d Mach x %d positions" % tuple(len(x) for x in arg))
        dit(all(x < y for a_ in arg for x, y in zip(a_, a_[1:])) and arg[0][0] < -2000 and arg[0][-1] > 60000 and arg[1][0] < 0 and arg[1][-1] > 1 and arg[2][0] < -.25 and arg[2][-1] > 100, "loi de la manette : arguments croissants, bornes au-dela du possible")
    for t_ in ("rpm_on_tp_torque_table", "n1_to_shaft_torque_table", "n1_to_oil_pressure_table", "density_on_torque_table"):
        v = [w for (s_, k_), w in E.items() if k_ == t_]; c = [[float(y) for y in x.split(":")] for x in v[0].split(",")] if v else []; dit(len(v) == 1 and 2 <= len(c) <= (47 if "oil" in t_ else 10) and all(x[0] < y[0] for x, y in zip(c, c[1:])), "%s : %d points croissants" % (t_, len(c)))
    dit(E.get(("PROPELLER", "beta_forced_prop_pitch_rate")) == "0" and float(E.get(("PROPELLER", "minimum_on_ground_beta"), 99)) <= 10, "angle impose sans retard, petit pas au sol sous les 11 degres de HELICE_REGIME")
    # feux des pieces rattachees : effet present''')
q = os.path.join(T, "avion", "src", "verifier_integration.py")
remplace(q, 'NOEUD = ("IN_BASE_NAME", "NODE_ID", "NODE_VISIBLE_AT_HIGH_RPM", "NODE_VISIBLE_AT_LOW_RPM"); par_id = {}', 'NOEUD = ("IN_BASE_NAME", "NODE_ID", "NODE_VISIBLE_AT_HIGH_RPM", "NODE_VISIBLE_AT_LOW_RPM", "FX_NODE"); par_id = {}')
remplace(q, 'dit(0 in ou and (t != "NODE_ID" and not t.startswith("NODE_V") or len(ou) == len(c) or loin)', 'dit(0 in ou and (t not in ("NODE_ID", "FX_NODE") and not t.startswith("NODE_V") or len(ou) == len(c) or loin)')
remplace(q, 'inconnus = [t for t in p if t not in connus]', 'inconnus = [t for t in p if t not in connus and not re.fullmatch(r"FX_GRAPH_PARAM_\\d+", t)]')
remplace(q, '''e = Etat().clic(G).attend(4); e.v["A:GENERAL ENG COMBUSTION:1"] = 1;''', '''dit(Etat(**{"A:PROP RPM:1": 60}).clic(D).attend(4).position(D) == 0, "helice encore en mouvement : portes bloquees")
e = Etat().clic(G).attend(4); e.v["A:GENERAL ENG COMBUSTION:1"] = 1;''')
remplace(q, '''dit([round(x, 1) for x in calc] == [3.9, 51.6, 70.5, 99.3],''', '''dit([round(rpn(code, {"A:PROP BETA:1": b, "L:1:TBM960_BETA": f}), 1) for b, f in ((65, 86.1), (86.1, 40), (30, 11), (-9.3, 11))] == [3.9, 3.9, 60.0, 99.3], "image du calage : l'angle impose l'emporte en phase de drapeau, le simulateur ensuite")
dit([round(x, 1) for x in calc] == [3.9, 51.6, 70.5, 99.3],''')

for p, (avant, nl, apres) in F.items():
    assert avant.replace("\r\n", "\n") != apres, p; print("%-9s %s" % ("ecrit" if ECRIRE else "a ecrire", os.path.relpath(p, T)))
    if ECRIRE:
        with open(p + ".neuf", "wb") as f: f.write(apres.replace("\n", nl).encode("utf-8"))
        os.replace(p + ".neuf", p)
