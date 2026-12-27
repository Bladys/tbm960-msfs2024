# -*- coding: utf-8 -*-
# Corrections issues de la relecture : remplace ou s'arrete. A passer APRES corriger1.py. usage : corriger2.py <dossier paquet>
import sys, os, re, json
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(sys.argv[1], "PackageSources", "SimObjects", "Airplanes", "Rays_TBM960_Nez"); assert os.path.isdir(R), R


def remplace(f, L):
    p = os.path.join(R, f); b = open(p, "rb").read().decode("utf-8"); crlf = "\r\n" in b; b = b.replace("\r\n", "\n")
    for a, c in L:
        assert b.count(a) == 1, (f, b.count(a), a[:90]); b = b.replace(a, c)
    b = b.replace("\n", "\r\n") if crlf else b; open(p, "wb").write(b.encode("utf-8")); print("corrige", f, len(L))


t = open(os.path.join(ICI, "relecture3.txt"), encoding="utf-8").read(); d = json.loads(t[t.index("{"):])["defauts"]
bloc = d[0]["correction"]; bloc = bloc[bloc.index("lift_coef_pitch_rate = -25"):].strip(); L = [l for l in bloc.split("\n") if re.match(r"\w+ = ", l)]; assert len(L) == 69 and len({l.split(" = ")[0] for l in L}) == 69, len(L)
bloc = """
; 69 cles de l'ancien modele de vol, sans effet voulu dans le modele moderne, mais a laisser ecrites :
;   sans elles, selon la version : plantage au chargement, gouvernes sans effet ou section [AERODYNAMICS] ignoree
;   (forum officiel des developpeurs, fils 18329, 3772 et 3432). Valeurs neutres ou usuelles [E]
""" + "\n".join(L) + "\n"
tab = d[5]["correction"]; T = [l for l in tab.split("\n") if re.match(r"(corrected_airflow_table|n1_and_mach_on_thrust_table|mach_0_corrected_commanded_ne_table|mach_hi_corrected_commanded_ne_table)=", l)]; assert len(T) == 4

remplace("common/config/flight_model.cfg", [
 (";   masse 0 : le simulateur la remplit avec navigation_graph.cfg, qui doit citer le meme nom [D]\n",
  ";   pilote : 187 lb (85 kg [D]) ecrits ici, car le paquet n'a pas de navigation_graph_pilot.cfg [E]\n;     si ce fichier est ajoute un jour avec une MassSection dont stationLoadName = Pilote, remettre 0 [D]\n;   autres places a 0 : vides, a remplir dans la page masse et centrage de la tablette [E]\n"),
 ("station_load.0 = 0, -14.875,", "station_load.0 = 187, -14.875,"),
 ("Tank.1 = Name:ReservoirGauche #Capacity:150.5 #UnusableCapacity:4.5 #Position",
  "; courbe de pression : 15 psi des que le reservoir n'est pas vide, pour qu'un depart moteur en marche ne coupe pas le moteur, pompes a l'arret [E]\nCurve.1 = 0:0, 0.02:15, 1:15\nTank.1 = Name:ReservoirGauche #Capacity:150.5 #UnusableCapacity:4.5 #PressureCurve:1 #Position"),
 ("Tank.2 = Name:ReservoirDroit #Capacity:150.5 #UnusableCapacity:4.5 #Position", "Tank.2 = Name:ReservoirDroit #Capacity:150.5 #UnusableCapacity:4.5 #PressureCurve:1 #Position"),
 ("; options : 1 gauche, 2 les deux, 3 droit, meme ordre que l'exemple du C172 [D]\n", "; options : 1 les deux, 2 gauche, 3 droit ; l'option 1 est celle d'un depart sans fichier FLT [D]\n"),
 ("#Option:GaucheVersSelecteur, SelecteurVersCoupure #Option:GaucheVersSelecteur, DroitVersSelecteur, SelecteurVersCoupure #Option:DroitVersSelecteur, SelecteurVersCoupure",
  "#Option:GaucheVersSelecteur, DroitVersSelecteur, SelecteurVersCoupure #Option:GaucheVersSelecteur, SelecteurVersCoupure #Option:DroitVersSelecteur, SelecteurVersCoupure"),
 ("SetJunction.Selecteur.2,", "SetJunction.Selecteur.1,"),
 ("; facteurs de charge [O TCDS 6] ; volets sortis la limite negative officielle est 0, ecrite 1.5 [D defaut] :\n;   0 detruirait l'avion au premier trou d'air\n",
  "; facteurs de charge [O TCDS 6] ; les limites negatives portent le signe moins : la page du SDK se trompe (forum officiel, fil 6762) [D]\n;   volets sortis la limite negative officielle est 0, ecrite -1.5 : 0 detruirait l'avion au premier trou d'air [E]\n"),
 ("negative_g_limit_flaps_up = 1.5\nnegative_g_limit_flaps_down = 1.5\n", "negative_g_limit_flaps_up = -1.5\nnegative_g_limit_flaps_down = -1.5\n"),
 ("rudder_scaling_table = -0.785:1, 0:1, 0.785:1\n", "rudder_scaling_table = -0.785:1, 0:1, 0.785:1\n" + bloc)])

remplace("common/config/engines.cfg", [
 ("; Noeuds que le simulateur fait tourner. L'arbre visible derriere le cone reste dans le modele du moteur, immobile : on ne le voit pas.\n",
  "; Noeuds que le simulateur fait tourner : ceux qui portent un maillage et le materiau Propeller, pas leurs parents vides [D].\n; L'arbre visible derriere le cone reste dans le modele du moteur, immobile : on ne le voit pas.\n"),
 ("; Si le cone detaille restait fixe pendant les tout premiers tours, ajouter CONE_HELICE a la liste.\n", "; Ne jamais citer un parent et son enfant ensemble : la rotation pourrait etre comptee deux fois [E].\n; Si rien ne tourne au premier essai, revenir aux deux parents : PROP_DETAIL, PROP_ROTATION [E]\n"),
 ("\nprop_node.0=SimAttachmentAlias:TBM960_HELICE # Nodes:PROP_DETAIL, PROP_ROTATION\n", "\nprop_node.0=SimAttachmentAlias:TBM960_HELICE # Nodes:PROP_DETAIL_MESH, CONE_HELICE, PROP_ROTATION_MESH\n"),
 ("; prop_node.0=Nodes:PROP_DETAIL, PROP_ROTATION, ARBRE_HELICE\n", "; prop_node.0=Nodes:PROP_DETAIL_MESH, CONE_HELICE, PROP_ROTATION_MESH, ARBRE_HELICE_MESH\n"),
 ("min_gov_rpm=1925                         ; regime unique en exploitation [O1 1.3.1] ; 2 000 tr/min = 100 % du certificat moteur [O3]",
  "min_gov_rpm=28721                        ; tr/min de turbine, avant le reducteur : 1 925 tr/min d'helice x 14.92 ; regime unique en exploitation [O1 1.3.1]"),
 ("; Densite de l'air (slug/ft3) : facteur sur la consommation affichee, neutre [D]", "; Densite de l'air (slug/ft3) : facteur sur la consommation finale, neutre ; a regler apres mesure a 28 000 ft, valeur officielle 435 lb/h [O1 5.11.6]"),
 ("exigee [D]\n", "exigee [D]\n; Tables de reacteur, sans effet ici (inlet_area et static_thrust valent 0) : ecrites par precaution, comme dans les turbopropulseurs publics [D] [E]\n" + "\n".join(T) + "\n")])

S = {"PILOTE_IFR": ("5.0, 0.0, 0.0", "-5.0, 0.0, 0.0"), "PILOTE_ATTERRISSAGE": ("5.0, 0.0, 0.0", "-5.0, 0.0, 0.0"), "REGARD_HAUT": ("-30.0, 0.0, 0.0", "30.0, 0.0, 0.0"), "NEZ_TROIS_QUARTS": ("9.5, 0.0, 140.8", "-9.5, 0.0, 140.8"),
     "HELICE_FACE": ("3.6, 0.0, -165.7", "-3.6, 0.0, -165.7"), "PRISE_AIR": ("-17.5, 0.0, -175.2", "17.5, 0.0, -175.2"), "ECHAPPEMENT_GAUCHE": ("7.0, 0.0, 48.6", "-7.0, 0.0, 48.6"), "MOTEUR_PORTE_GAUCHE": ("10.9, 0.0, 90.0", "-10.9, 0.0, 90.0"),
     "COTE_DROIT": ("3.2, 0.0, -90.0", "-3.2, 0.0, -90.0"), "DESSUS_ARRIERE": ("29.9, 0.0, 24.0", "-29.9, 0.0, 24.0"), "NEZ_TROIS_QUARTS_TEMOIN": ("9.5, 0.0, 140.8", "-9.5, 0.0, 140.8")}
Q = {"REGARD_GAUCHE_ARRIERE": (1, 5), "REGARD_GAUCHE": (2, 4), "REGARD_GAUCHE_AVANT": (3, 6), "REGARD_DROITE_ARRIERE": (4, 8), "REGARD_DROITE": (5, 3), "REGARD_DROITE_AVANT": (6, 7), "REGARD_HAUT": (7, 1), "REGARD_ARRIERE": (8, 2)}
p = os.path.join(R, "common/config/cameras.cfg"); b = open(p, "rb").read().decode("utf-8"); crlf = "\r\n" in b; b = b.replace("\r\n", "\n"); P = re.split(r"(?m)^(?=\[CAMERADEFINITION\.\d+\])", b); vus = set()
for k in range(1, len(P)):
    n = re.search(r'(?m)^Title = "(\w+)"', P[k]).group(1)
    if n in S: a, c = S[n]; assert P[k].count("\nInitialPbh = %s\n" % a) == 1, n; P[k] = P[k].replace("\nInitialPbh = %s\n" % a, "\nInitialPbh = %s\n" % c); vus.add(n)
    else: assert re.search(r"(?m)^InitialPbh = 0\.0, ", P[k]), n
    if n in Q: a, c = Q[n]; assert P[k].count('"QuickView%d"' % a) == 1, n; P[k] = P[k].replace('"QuickView%d"' % a, '"QuickView%d"' % c)
assert vus == set(S), set(S) - vus; b = "".join(P)
for a, c in [("; InitialPbh : tangage (vers le bas +), roulis, cap (vers la droite +), en degres [D]", "; InitialPbh : tangage (vers le haut +), roulis, cap (vers la droite +), en degres ; la page cameras.cfg dit l'inverse pour le tangage, les avions publics montrent le contraire [E]"),
             ("; ---------- Regards rapides du pilote : angles conseilles et ordre de la page Implementing Cameras [D] ----------", "; ---------- Regards rapides du pilote : angles de la page Implementing Cameras [D] ; numeros releves dans trois avions publics : 1 haut, 2 arriere, 3 droite, 4 gauche, 5 gauche arriere, 6 gauche avant, 7 droite avant, 8 droite arriere [E] ----------")]:
    assert b.count(a) == 1, a; b = b.replace(a, c)
m = re.search(r"(?m)^\[CAMERADEFINITION\.10\]\n(;[^\n]*)\n", b); assert m, "commentaire de REGARD_HAUT"; print("  ancien :", m.group(1)); b = b[:m.start(1)] + "; Tangage positif : +30 regarde vers le haut (page Implementing Cameras) [D]" + b[m.end(1):]
open(p, "wb").write((b.replace("\n", "\r\n") if crlf else b).encode("utf-8")); print("corrige cameras.cfg", len(S), len(Q))

remplace("attachments/Rays/TBM960_Moteur/config/attached_objects.cfg", [
 ("; attach_to_model_minsize = 60 : seul le LOD0 du moteur (seuil 70) contient le noeud d'accroche, le LOD1 est a 36 [E]\n", "; attach_to_model_minsize = 10 : LOD0 (70), LOD1 (36) et LOD2 (12) du moteur, les trois qui contiennent BOUCHON_HUILE [D]\n;   ATTACH_POINT_Oil_Dipstick, son enfant sans decalage, n'existe que dans le LOD0 : la jauge est donc accrochee au bouchon lui-meme\n"),
 ("attach_to_model_minsize=60", "attach_to_model_minsize=10"), ('attach_to_node="ATTACH_POINT_Oil_Dipstick"', 'attach_to_node="BOUCHON_HUILE"')])

# etat de depart : dans le modele commun, car ces deux elements appartiennent a l'avion et non a l'helice
remplace("common/model/exterior.xml", [
 ("<!-- Noeud vide auquel s'accrochent les pieces. Meme contenu que interior.xml [D] page SimObject Model XML and CFG Setup -->",
  "<!-- Noeud vide auquel s'accrochent les pieces [D] page SimObject Model XML and CFG Setup. interior.xml : meme modele, sans comportements -->"),
 ("\t</LODS>\n</ModelInfo>", """\t</LODS>
\t<CompileBehaviors version="2">
\t\t<Include ModelBehaviorFile="Asobo_EX1\\Index.xml"/>
\t\t<Include ModelBehaviorFile="Asobo_EX1\\DefaultConfig.xml"/>
\t\t<Include ModelBehaviorFile="ASOBO_EX1\\ExteriorDefs.xml"/>
\t\t<!-- Ni protection ni poste de pilotage dans cet avion : si l'etat de depart pose des protections (0 cales, 1 cache moteur, 2 pitot, 3 statique, 5 antennes, 6 et 7 autres),
\t\t     elles sont retirees ici. Un cache moteur laisse en place empecherait le demarrage [D] page Preflight, forum officiel fils 11258, 18315 et 18620 -->
\t\t<Component ID="DEPART_PROTECTIONS">
\t\t\t<UseTemplate Name="ASOBO_Update_Template">
\t\t\t\t<UPDATE_FREQUENCY>1</UPDATE_FREQUENCY>
\t\t\t\t<UPDATE_CODE>
\t\t\t\t\t(A:COVER ON:0, Bool) if{ 0 (&gt;A:COVER ON:0, Bool) }
\t\t\t\t\t(A:COVER ON:1, Bool) if{ 0 (&gt;A:COVER ON:1, Bool) }
\t\t\t\t\t(A:COVER ON:2, Bool) if{ 0 (&gt;A:COVER ON:2, Bool) }
\t\t\t\t\t(A:COVER ON:3, Bool) if{ 0 (&gt;A:COVER ON:3, Bool) }
\t\t\t\t\t(A:COVER ON:5, Bool) if{ 0 (&gt;A:COVER ON:5, Bool) }
\t\t\t\t\t(A:COVER ON:6, Bool) if{ 0 (&gt;A:COVER ON:6, Bool) }
\t\t\t\t\t(A:COVER ON:7, Bool) if{ 0 (&gt;A:COVER ON:7, Bool) }
\t\t\t\t</UPDATE_CODE>
\t\t\t</UseTemplate>
\t\t</Component>
\t\t<!-- Demarreur commande alors que la batterie est coupee : la batterie est mise en marche. Le reste du temps, le joueur en garde la maitrise -->
\t\t<Component ID="DEPART_BATTERIE">
\t\t\t<UseTemplate Name="ASOBO_Update_Template">
\t\t\t\t<UPDATE_FREQUENCY>2</UPDATE_FREQUENCY>
\t\t\t\t<UPDATE_CODE>(A:GENERAL ENG STARTER:1, Bool) (A:ELECTRICAL MASTER BATTERY:1, Bool) ! and if{ 1 (&gt;K:MASTER_BATTERY_ON) }</UPDATE_CODE>
\t\t\t</UseTemplate>
\t\t</Component>
\t</CompileBehaviors>
</ModelInfo>""")])
