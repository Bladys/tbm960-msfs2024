"""Plan de l'avion « study level » : une page HTML autonome, faite depuis les releves du manuel.
python -X utf8 -B faire_plan_study.py <sortie.html>"""
import json, os, re, sys, collections
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from page_plan import page, tableau, etapes, e, insec
F = os.path.join(ICI, "..", "faits"); SYS = open(os.path.join(F, "faits_systemes.md"), encoding="utf-8").read(); TEC = json.load(open(os.path.join(F, "faits_msfs_technique.json"), encoding="utf-8"))


def lignes(debut, fin):
    t = SYS[SYS.index(debut):]; t = t[:t.index(fin)]
    return [[c.strip() for c in l.strip().strip("|").split("|")] for l in t.split("\n") if l.startswith("| ") and not l.startswith("|---")]


# ---------------------------------------------------------------- les disjoncteurs de l'avion modele, barre par barre
OPTION = {x["gravure"] for x in TEC["disjoncteurs_en_option"]}
BARRES = ["BUS 1", "BUS 2", "BUS 3", "BUS 4", "ESS BUS 1", "ESS BUS 2", "BATT BUS"]
DJ = [(l[0], l[1].replace("†", "").strip()) for l in lignes("## 3. Disjoncteurs par barre", "## 4. Procédures normales")[1:] if l[1] != "aucun"]
DJ = [x for x in DJ if x[1] not in OPTION]; NB = collections.Counter(b for b, _ in DJ)
assert len(DJ) == 83 and len({n for _, n in DJ}) == 83 and set(NB) == set(BARRES), (len(DJ), NB)
QUAND = {  # ce que tu perds en tirant ce disjoncteur
    "AP SERVOS": "Plus de pilote automatique, ni de compensateur électrique de profondeur.", "FLAPS": "Les volets restent où ils sont.", "AIL TRIM": "Le compensateur d'ailerons ne bouge plus.", "RUD TRIM": "Le compensateur de direction ne bouge plus.",
    "AP CTRL": "Plus de pilote automatique.", "PFD 2": "L'écran du copilote s'éteint.", "COM 2": "La radio 2 se tait.", "GPS/NAV 2": "La navigation 2 est perdue.", "ADC 2": "Vitesse et altitude du côté droit perdues.", "XPDR 2": "Le transpondeur 2 s'éteint.",
    "AIRFRAME DE ICE": "Les boudins de dégivrage s'arrêtent.", "INERT DE ICE": "Le séparateur inertiel reste où il est.", "R WS DE ICE": "Le pare-brise droit n'est plus chauffé.", "PITOT L": "La sonde de vitesse gauche n'est plus chauffée.", "TOUCH CTRL 2": "L'écran tactile droit s'éteint.",
    "AHRS 2": "L'horizon du côté droit est perdu, et le pilote automatique avec lui.", "STROBE LIGHT": "Les feux à éclats s'éteignent.", "SHAKER": "Le manche ne vibre plus avant le décrochage.", "HOME SAFE": "L'atterrissage automatique n'est plus disponible.",
    "LDG GEAR": "Le train n'a plus d'énergie : il reste la pompe de secours, jusqu'à 110 coups.", "ICE DETEC": "Le givre n'est plus détecté.", "PROP DE ICE": "L'hélice n'est plus dégivrée.", "ICE LIGHT": "Le phare de givre s'éteint.", "FLAPS SIG": "Le régulateur des volets et des compensateurs s'arrête.",
    "AIR COND": "Plus de ventilation ni de climatisation.", "CPCS PWR2": "La pressurisation continue sur son autre alimentation, CPCS PWR1.", "A/C COMP": "Le compresseur de climatisation s'arrête.", "NAV/RECOG LIGHT": "Les feux de position et de reconnaissance s'éteignent.", "CABIN DOORS": "La porte de cabine n'a plus de moteur.",
    "FADEC CH.B": "Moteur en marche, aucun effet : le calculateur a son propre alternateur.", "MFD": "L'écran central s'éteint ; celui du copilote prend sa place au bout de quelques secondes.", "CABIN": "Les liseuses s'éteignent.", "PANEL LIGHT": "Les instruments ne sont plus éclairés.", "TAS": "Le trafic n'est plus affiché.",
    "WXR": "Le radar météo s'éteint.", "LDG CONT": "Le levier de train n'a plus d'effet.", "OXYGEN PRESS": "La pression d'oxygène n'est plus affichée.", "L WS DE ICE": "Le pare-brise gauche n'est plus chauffé.", "PITOT R & STALL": "La sonde droite et la palette de décrochage ne sont plus chauffées.",
    "AOA": "L'incidence n'est plus affichée.", "RADIO ALTI": "La hauteur radio est perdue.", "FUEL SEL": "Le réservoir ne change plus tout seul : à toi de tourner le sélecteur.", "AUX BP": "Plus de pompe électrique pour aider celle du moteur.", "TAXI LIGHT": "Les phares de roulage s'éteignent.",
    "LH LDG LIGHT": "Le phare gauche s'éteint.", "RH LDG LIGHT": "Le phare droit s'éteint.", "GND FAN": "Le ventilateur de sol s'arrête.", "CKPT FAN": "Le ventilateur du poste s'arrête.", "CAB FAN": "Le ventilateur de la cabine s'arrête.", "COND FAN": "Le ventilateur du condenseur s'arrête.",
    "CABINET": "Le meuble de cabine n'est plus alimenté.", "115 VAC INVERTER": "Plus de courant 115 volts.", "USB": "Les prises USB s'arrêtent.", "SEATS HEATERS": "Les sièges ne chauffent plus.", "DATA HUB": "Le concentrateur de données s'arrête.", "DIM WINDOWS": "Les vitres restent à moitié sombres.",
    "115 VAC PLUG": "La prise 115 volts s'arrête.", "HEATERS CMD": "La commande du chauffage s'arrête.", "ESS BUS 1": "Toute la barre essentielle 1 s'éteint.", "PFD 1": "L'écran du pilote s'éteint.", "COM 1": "La radio 1 se tait.", "GPS/NAV 1": "La navigation 1 est perdue.", "ADC 1": "Vitesse et altitude du côté gauche perdues.",
    "ENGINE AIRFRAME 1": "Huile, couple et régime d'hélice ne sont plus affichés.", "ENGINE AIRFRAME 2": "Ng, débit et ITT ne sont plus affichés.", "FUEL GAGE 1": "La jauge gauche est perdue.", "FUEL GAGE 2": "La jauge droite est perdue.", "FADEC CH.A": "Moteur en marche, aucun effet : le calculateur a son propre alternateur.",
    "ESS BUS 2": "Toute la barre essentielle 2 s'éteint.", "PASS MASKS": "Les masques des passagers ne tombent plus tout seuls.", "STBY INSTR": "L'instrument de secours passe sur sa batterie : une heure.", "AUDIO": "La boîte audio s'arrête.", "TOUCH CTRL 1": "L'écran tactile gauche s'éteint.", "XPDR 1": "Le transpondeur 1 s'éteint.",
    "AHRS 1": "L'horizon du côté gauche est perdu, et le pilote automatique avec lui.", "LDG SIG": "Les voyants du train s'éteignent.", "CPCS PWR1": "La pressurisation continue sur son autre alimentation, CPCS PWR2.", "CAB BLEED": "L'air du moteur n'arrive plus en cabine.", "IGNITION": "Les bougies ne s'allument plus.",
    "EMER LIGHT": "L'éclairage de secours s'éteint.", "GND CLR": "La radio au sol, avant démarrage, ne marche plus.", "ACCESS": "L'éclairage d'accès et le moteur de porte s'arrêtent.", "EPS": "Le coffret électrique n'a plus son alimentation."}
assert set(QUAND) == {n for _, n in DJ}, set(QUAND) ^ {n for _, n in DJ}
NATIF = {x["gravure"]: x["effet_natif"].startswith("oui") for x in TEC["disjoncteurs"]}; N_NATIF = sum(NATIF.get(n, False) for _, n in DJ)
ECRANS = ["PFD 1", "PFD 2", "MFD", "TOUCH CTRL 1", "TOUCH CTRL 2", "STBY INSTR"]; assert not any(NATIF.get(n) for n in ECRANS) and sum(NATIF.get(n, False) or n in ECRANS for b, n in DJ if b != "BUS 4") == 34  # chiffre repris dans le plan du cockpit
ETAPES = [  # titre du bouton, alimentation [barres 1 a 4, essentielles, batterie], messages, titre, texte, ce que demande le manuel
    ("Vol normal", ["génératrice"] * 3, [], "Tout est alimenté", "La génératrice principale nourrit les sept barres et recharge la batterie. Touche un disjoncteur pour le tirer.", ""),
    ("Génératrice principale perdue", ["batterie"] * 3, ["MAIN GEN"], "Rien ne s'éteint, mais la batterie se vide", "Elle nourrit tout l'avion à la place de la génératrice. Sans le message, on ne remarquerait rien.", "Le manuel demande de vérifier l'interrupteur GENERATOR, puis d'appuyer sur RESET. Si rien ne revient, on passe sur la génératrice de secours."),
    ("Génératrice de secours", ["secours"] * 3, ["MAIN GEN"], "Tout marche, sous 100 ampères", "Au-delà, la génératrice de secours est surchargée. Le programme additionnera ce que chaque équipement consomme.", "Le manuel demande de garder le pilote automatique, le dégivrage, les feux, la radio 1, la navigation 1 et l'air de cabine. Le reste peut être coupé."),
    ("Les deux perdues", ["batterie"] * 3, ["MAIN GEN", "LOW VOLTAGE"], "L'avion ne vit plus que sur sa batterie", "Plus rien ne la recharge. Chaque équipement coupé fait gagner du temps.", "Si tu vois dehors et qu'il n'y a pas de givre, le manuel fait passer l'interrupteur ESS BUS TIE sur EMER. Sinon, il fait couper à la main 5 disjoncteurs et 15 commandes."),
    ("L'essentiel seul", ["", "batterie", "batterie"], ["MAIN GEN", "LOW VOLTAGE"], "Trois barres sur sept", "Il reste l'écran du pilote, l'écran tactile gauche, la radio 1, la navigation 1 et l'instrument de secours.", "Le manuel permet de remettre ESS BUS TIE sur NORM un moment, par exemple pour sortir le train."),
    ("Batterie vide", ["", "", ""], [], "Écrans noirs, mais le moteur tourne", "Son calculateur a son propre alternateur. L'instrument de secours tient une heure sur sa batterie.", "")]
SUITES = [  # suites d'une perte : equipements, vrai s'il faut les perdre tous, phrase
    (["AP SERVOS", "AP CTRL", "AHRS 1", "AHRS 2"], False, "Plus de pilote automatique : tu voles à la main."),
    (["LDG GEAR", "LDG CONT"], False, "Le train ne sort plus avec son levier. Il reste la pompe de secours, jusqu'à 110 coups."),
    (["FLAPS"], False, "Les volets restent où ils sont."),
    (["PITOT L", "PITOT R & STALL"], False, "Une sonde de vitesse au moins n'est plus chauffée : dans le givre, elle peut mentir."),
    (["AIRFRAME DE ICE", "PROP DE ICE", "L WS DE ICE"], False, "Le dégivrage est incomplet : il faut sortir du givre."),
    (["FUEL SEL"], False, "Le réservoir ne change plus tout seul : à toi de tourner le sélecteur."),
    (["AUX BP"], False, "Si la pompe du moteur faiblit, plus rien ne l'aide."),
    (["CPCS PWR1", "CPCS PWR2"], True, "La pression de la cabine n'est plus réglée."),
    (["PFD 1", "PFD 2", "MFD"], True, "Les trois grands écrans sont noirs.")]
assert all(n in QUAND for l, _, _ in SUITES for n in l)


def propre(x):
    """Espaces insecables dans toutes les phrases envoyees au script."""
    return insec(x) if isinstance(x, str) else {k: propre(v) for k, v in x.items()} if isinstance(x, dict) else [propre(v) for v in x] if isinstance(x, (list, tuple)) else x


boutons = "".join(f'<li><button data-e="{i}" aria-pressed="{"true" if not i else "false"}"><span>{i + 1}</span>{x[0]}</button></li>' for i, x in enumerate(ETAPES))
barres = "".join(f'<div class="barre" data-b="{b}"><h4>{b}<span>génératrice</span></h4>' + "".join(f'<button class="dj" aria-pressed="false">{e(n)}</button>' for c, n in DJ if c == b) + "</div>" for b in BARRES)
DEMO = f"""<div class="demo">
<ol class="pas">{boutons}</ol>
<div class="corps">
<div class="effet"><div aria-live="polite"><p class="cas" id="d-cas"></p><h3 id="d-titre">{ETAPES[0][3]}</h3><p id="d-texte">{ETAPES[0][4]}</p><ul id="d-liste"></ul><p id="d-manuel"></p></div><p id="d-tires" hidden><span></span> <button id="d-remet">Tout renfoncer</button></p></div>
<div class="panneau">{barres}<p id="d-fiche" aria-live="polite">Touche un disjoncteur : tu verras ce que l'avion perd.</p></div>
</div></div>"""

# ---------------------------------------------------------------- les 19 systemes
SY = [("Électricité", "Circuits, batterie qui se vide, génératrices, disjoncteurs", "Coffret de protection, RESET, délestage, message de panne", "moyen", 1),
      ("Éclairage", "Feux et variateurs", "Lampe d'accès coupée après 3 minutes, phares qui alternent", "petit", 1),
      ("Carburant", "Réservoirs, pompes, jauges", "Changement automatique de réservoir, filtre qui se bouche", "moyen", 1),
      ("Moteur et calculateur", "Turbine, démarreur, tables de puissance", "Démarrage surveillé, deux voies de calcul, protections, modes dégradés", "gros", 2),
      ("Hélice", "Régime constant, drapeau, inversion", "Départ, drapeau et arrêt sont déjà faits. Reste le ralenti de vol et le secours à 2 000 tr/min", "moyen", 2),
      ("Train", "Vérins, verrous, positions", "Voyants, pompe de secours, contrôle du verrouillage", "moyen", 2),
      ("Freins et direction", "Freins, frein de parc, usure", "Frein de parc qui demande les pédales", "petit", 2),
      ("Volets", "Positions et moteur", "Côté qui reste en arrière, blocage", "petit", 2),
      ("Commandes de vol et décrochage", "Gouvernes, compensateurs, vibreur", "Compensateur qui s'emballe, lien entre direction et ailerons", "moyen", 2),
      ("Air et pressurisation", "Prélèvement, zones, fuites", "Altitude de cabine du vrai avion, mode de secours, climatisation à deux zones", "gros", 3),
      ("Oxygène", "Rien", "Bouteille, masques, autonomie", "moyen", 3),
      ("Dégivrage", "Givre, boudins, chauffages", "Détecteur, mode automatique, cycles, pannes", "moyen", 3),
      ("Sondes et instrument de secours", "Sondes et sondes bouchées", "Deux circuits séparés, écarts signalés, batterie d'une heure", "moyen", 3),
      ("Alarmes", "Alarme générale et sons simples", "86 messages, voix, bouton TEST", "gros", 4),
      ("Automanette et protections", "Automanette simple", "Modes du TBM, limites, manette qui bouge toute seule", "gros", 5),
      ("Pannes, usure et mémoire", "Usure en 19 catégories", "Tableau de pannes, état gardé d'un vol à l'autre, page de maintenance", "gros", 6),
      ("Listes et visite avant vol", "Listes, zones d'inspection", "Textes du TBM, liens avec l'usure", "moyen", 6),
      ("Sièges chauffants et vitres teintées", "Rien", "Chauffage, teinte réglable", "petit", 6),
      ("Descente d'urgence et HomeSafe", "Rien", "Descente puis atterrissage sans pilote", "gros", 7)]
K = collections.Counter(x[3] for x in SY); assert dict(K) == {"petit": 4, "moyen": 9, "gros": 6} and len(SY) == 19
SYST = tableau(("Système", "Déjà dans le simulateur", "Ce que j'écris", "Travail", "Livraison"), [(a, b, c, d.capitalize(), str(n)) for a, b, c, d, n in SY], "pile")

# ---------------------------------------------------------------- les 46 chiffres du manuel
OU = {"2": 4, "4": 5, "5": 6, "6": 7}; net = lambda t: re.sub(r"\s*\[[EDMW][^\]]*\]", "", t)
PTS = [l for l in lignes("## 9. Points de performance", "**Tolérances générales**") if re.fullmatch(r"[A-Z]\d+", l[0])]; COMPTE = collections.Counter(OU[l[1]] for l in PTS)
assert len(PTS) == 46 and dict(COMPTE) == {4: 21, 5: 19, 6: 4, 7: 2}, (len(PTS), COMPTE)
POINTS = tableau(("Vol", "Conditions", "Valeur du manuel", "Marge admise", "Étape"), [(e(net(l[2])), e(net(l[3])), e(net(l[4])), e(net(l[5])), str(OU[l[1]])) for l in PTS], "", (4,))

# ---------------------------------------------------------------- etapes
LIV = [
    ("Livraison 1 : l'électricité et le carburant", "Tout le reste en dépend.", [
        (1, "Programme et enregistreur", (1, 2), "Le programme qui portera tous les systèmes, d'abord vide, pour prouver que le simulateur l'accepte. Et un enregistreur : une fois par seconde, il note les valeurs du vol dans un fichier. <b>Fini quand</b> un tour de piste est enregistré."),
        (2, "Électricité et feux", (2, 3), "Le schéma ci-dessus, dans l'avion : génératrices, batterie, coffret de protection, 83 disjoncteurs. <b>Fini quand</b> les six situations de la démonstration se reproduisent en vol."),
        (3, "Carburant", (1, 2), "Changement de réservoir toutes les 5 minutes, sélecteur qui tourne tout seul, pompe de secours. <b>Fini quand</b> une heure de vol se passe sans que les réservoirs s'écartent de plus de 15 gallons.")]),
    ("Livraison 2 : le moteur et le vol", "L'avion vole aux chiffres du manuel.", [
        (4, "Moteur et hélice", (4, 6), f"Démarrage surveillé et arrêté tout seul s'il se passe mal, rallumage en vol, protections. Couple, consommation et température selon l'altitude et la météo. <b>Fini quand</b> {COMPTE[4]} chiffres du manuel sont tenus."),
        (5, "Vol, train, volets, freins", (4, 6), f"Décrochage, montée, plané et longueurs de piste. Train hydraulique, avec sa sortie de secours à la pompe. <b>Fini quand</b> {COMPTE[5]} autres chiffres sont tenus.")]),
    ("Livraison 3 : l'air et le givre", "Les vols en altitude et par mauvais temps.", [
        (6, "Pressurisation, climatisation, oxygène", (3, 4), "Altitude de cabine, perte de pression, masques, autonomie. <b>Fini quand</b> la cabine est à 9 800 pieds pour un avion à 31 000, comme sur le vrai."),
        (7, "Givre, sondes, instrument de secours", (2, 4), "Détecteur, dégivrage automatique, pare-brise, séparateur, sondes bouchées. <b>Fini quand</b> l'avion traverse seul une couche givrante.")]),
    ("Livraison 4 : les alarmes et les écrans du TBM", "Ce que l'avion te dit.", [
        (8, "Alarmes", (2, 3), "86 messages, les voix, les voyants, le bouton TEST. <b>Fini quand</b> chaque message a été provoqué une fois, pour sa vraie cause."),
        (9, "Pages propres au TBM", (6, 9), "Schémas de l'électricité, du carburant et de l'avion, menu des systèmes, listes de vérification, performances au décollage et en croisière, écran de secours. <b>Fini quand</b> un vol se prépare et se fait sans quitter les écrans.")]),
    ("Livraison 5 : l'automanette", "La manette bouge toute seule, comme sur l'avion.", [
        (10, "Automanette et protections", (3, 4), "Vitesse ou puissance tenue du décollage à la finale, aide au pilote quand l'avion s'incline trop ou ralentit trop. <b>Fini quand</b> les trois exemples du manuel sont tenus, dont 98 % de couple et 210 nœuds à 28 000 pieds.")]),
    ("Livraison 6 : les pannes et la mémoire", "L'avion vieillit, et s'en souvient.", [
        (11, "Pannes, usure, visite avant vol", (3, 5), "50 pannes au moins, au choix ou par surprise. Carburant, batterie, disjoncteurs et usure retrouvés au vol suivant. <b>Fini quand</b> cinq pannes tirées au sort se traitent avec le manuel seul.")]),
    ("Livraison 7 : HomeSafe", "Le pilote ne répond plus : l'avion se pose.", [
        (12, "Descente d'urgence et atterrissage automatique", (4, 5), "<b>Fini quand</b> une perte de pression à 31 000 pieds, sans réaction du pilote, donne un virage à gauche et une descente à 15 000 pieds, puis quand HomeSafe va jusqu'à l'arrêt complet sur la piste.")]),
    ("Livraison 8 : les sons et le guide", "Cette livraison peut passer avant les autres.", [
        (13, "Sons", (3, 4), "Démarreur, turbine, hélice selon le pas, vent, train, volets et alarmes, au poste et dehors."),
        (14, "Guide et contrôle final", (2, 3), "Un guide en français, les 46 chiffres refaits en vol, et la liste de tout ce qui a été estimé.")]),
]
ET, BAS, HAUT = etapes(LIV); assert (BAS, HAUT) == (40, 60), (BAS, HAUT)

TETE = f"""<h1>Plan du TBM 960 « study level »</h1>
<p class="chapeau">« Study level » veut dire qu'on peut suivre le manuel du vrai avion, pannes comprises, et qu'il répond comme lui. L'extérieur donne la forme, le cockpit donne les boutons. Ce plan donne ce qui se passe derrière.</p>
<p class="chapeau">Je prévois {BAS} à {HAUT} heures de travail après le cockpit, en huit livraisons. Tu peux t'arrêter à chacune : l'avion reste utilisable.</p>
<div class="frise" role="img" aria-label="Durées de travail : extérieur 45 heures, fait ; cockpit 38 à 50 heures ; study level {BAS} à {HAUT} heures"><div class="fait" style="flex:45"><b>Extérieur</b><span>45 h, fait</span></div><div style="flex:43"><b>Cockpit</b><span>38 à 50 h</span></div><div class="ici" style="flex:50"><b>Study level</b><span>{BAS} à {HAUT} h</span></div></div>"""

CORPS = f"""
<h2>Une panne, vue par tout l'avion</h2>
<p>Voilà la différence. Quand une génératrice lâche, un avion simple éteint un voyant. Le vrai perd ses équipements dans un ordre précis, et chaque perte a une suite. Avance dans la panne, ou tire toi-même un disjoncteur.</p>
<p>Une barre nourrit un groupe d'équipements, et chaque disjoncteur en protège un.</p>
{DEMO}
<p>Ces barres, ces disjoncteurs et ces gestes viennent du manuel du TBM 960. Au poste, tu en auras 71 sous la main ; les 12 de BUS 4 sont ailleurs dans l'avion. Le simulateur sait éteindre {N_NATIF} de ces 83 équipements, et le cockpit y ajoutera les {len(ECRANS)} écrans. Le reste, et presque toutes les suites, sont à programmer.</p>

<h2>Ce que tu pourras faire à la fin</h2>
<ul>
<li>Suivre les procédures du vrai manuel, de la mise en route à l'arrêt, pannes comprises.</li>
<li>Préparer un vol avec ses tableaux. Je vise 2 % d'écart au plus sur la vitesse, 3 % sur la consommation, 10 % sur les longueurs de piste.</li>
<li>Rater un démarrage : le calculateur l'arrête, et s'il a trop chauffé, l'avion s'en souvient.</li>
<li>Traiter une panne qui en entraîne d'autres, choisie ou surprise, avec les vraies procédures.</li>
<li>Retrouver l'avion comme tu l'as laissé : carburant, batterie, oxygène, usure, disjoncteurs.</li>
<li>Couper ce qui te gêne : l'usure, les pannes, ou les dégâts après un dépassement.</li>
</ul>

<h2>Les étapes</h2>
<p>Les durées sont mes heures de travail, contrôles compris. Repère mesuré : l'automatisme de l'hélice, calé sur les films et contrôlé par le calcul, m'a pris une heure. Ce que tes essais révéleront peut les allonger, car rien n'a encore volé dans le simulateur.</p>
<p>Chaque étape finit par un essai qui passe ou ne passe pas.</p>
{ET}

<h2>Les 19 systèmes</h2>
<p>Quatre demandent peu de travail, neuf un travail moyen, six beaucoup.</p>
{SYST}

<h2>Les chiffres à tenir</h2>
<p>46 valeurs du manuel servent de juge : décrochage, montée, croisière, plané, longueurs de piste, pressurisation, oxygène. J'essaie d'abord chaque système hors du simulateur, contre le manuel. Ensuite, en vol, l'enregistreur note les valeurs pour toi.</p>
<details><summary><b>Voir les 46 valeurs</b></summary>
<p class="aide">ISA : atmosphère standard. KIAS : vitesse lue, en nœuds. KTAS : vitesse vraie. FL280 : 28 000 pieds. TRQ : couple. En croisière, dans l'ordre : couple, consommation en gallons par heure, KIAS, KTAS.</p>
{POINTS}</details>

<h2>Ce que j'ai choisi, et que tu peux changer</h2>
{tableau(("Sujet", "Mon choix", "Autre possibilité"), [
    ("Ordre", "L'électricité d'abord, puis le moteur et le vol : les autres systèmes s'en servent", "Les sons juste après le cockpit. C'est ce qu'on remarque en premier"),
    ("Pannes", "50 pour commencer, coupées au départ. Repère : le TBM 850 de Black Square en annonce plus de 95", "Des pannes surprises dès le premier vol"),
    ("HomeSafe", "Une version simplifiée : la piste proche la plus simple, avec une approche GPS", "Ne pas la faire : 4 à 5 heures de moins"),
    ("Usure du moteur", "La nôtre. Celle du simulateur a déjà cassé la turbine d'un autre TBM à 102 % de couple, alors que le manuel permet 118 % pendant 20 secondes", "Celle du simulateur, avec un seuil relevé"),
], "pile")}

<h2>Ce qu'il me faudra de toi</h2>
<ul>
<li>Des vols d'essai : une dizaine d'heures en tout, réparties sur les huit livraisons. Je ne peux pas les remplacer par du calcul, et ce sont eux qui fixeront la date de fin.</li>
<li>Ton accord pour installer trois outils gratuits : le complément du simulateur pour Visual Studio, les bibliothèques des écrans, et Wwise pour les sons.</li>
<li>Un compte Audiokinetic, à créer toi-même, pour Wwise. La licence est gratuite pour un projet de moins de 250 000 dollars.</li>
<li>Des enregistrements de sons libres de droits. Je les chercherai avec toi : ceux des films ne peuvent pas être repris.</li>
<li>Si tu connais un pilote de TBM, son avis. Il vaudra plus que mes calculs.</li>
</ul>
<p>Il n'y a rien d'obligatoire à acheter.</p>

<h2>Ce qui restera imparfait</h2>
<ul>
<li>« Study level » n'a pas de définition officielle. Je pourrai dire quels chiffres du manuel l'avion tient, pas qu'il est validé par des pilotes.</li>
<li>Certaines valeurs ne sont pas publiques : la capacité de la batterie, ce que consomme chaque équipement, les seuils des protections. Je les estimerai, et le guide les listera.</li>
<li>Le logiciel de Garmin est fermé. Les pages du TBM seront redessinées d'après le manuel et les photos.</li>
<li>Les cartes Jeppesen, la météo par satellite et le téléphone resteront hors de portée.</li>
<li>L'avion servira à apprendre, pas à remplacer un entraînement agréé.</li>
</ul>

<h2>Sources</h2>
<ul class="sources">
<li>Manuel du TBM 960 (Daher) : <a href="https://www.tbm.aero/medias_front/documents/153549PIM-TBM-960.pdf">tbm.aero</a></li>
<li>Certificat du moteur (EASA) : <a href="https://www.easa.europa.eu/en/downloads/7787/en">easa.europa.eu</a></li>
<li>Essai en vol du TBM 960 : <a href="https://www.aopa.org/news-and-media/all-news/2022/june/pilot/tbm-960-takes-off">AOPA</a></li>
<li>Sens de « study level » : <a href="https://msfsaddons.com/msfs-2024-faq/study-level/">msfsaddons.com</a></li>
<li>Avions de référence : <a href="https://www.justflight.com/product/black-square-tbm-850">TBM 850 de Black Square</a>, <a href="https://msfsaddons.com/fenix-a320/">Fenix A320</a></li>
<li>Turbine cassée par l'usure du simulateur : <a href="https://community.justflight.com/topic/10241/fs-2024-vanilla-turbine-failure-with-no-blacksquare-failure/28">forum Just Flight</a></li>
<li>Documentation du simulateur : <a href="https://docs.flightsimulator.com/msfs2024/">docs.flightsimulator.com</a></li>
<li>Licence de Wwise : <a href="https://www.audiokinetic.com/en/blog/free-wwise-indie-license">audiokinetic.com</a></li>
</ul>
"""

STYLE = """
.frise{display:flex;gap:3px;margin-top:30px;font-size:15px;line-height:1.3}
.frise div{background:var(--creux);padding:12px 14px;border-radius:3px;min-width:0}
.frise b{display:block;font-weight:600;font-size:17px}
.frise .fait{background:var(--encre);color:var(--fond)}.frise .ici{background:var(--rouge);color:var(--fond)}
.demo{margin:22px 0 20px;scroll-margin-top:12px}
.pas{list-style:none;padding:0;display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:3px}
.pas li{margin:0;max-width:none}
.pas button{width:100%;height:100%;min-height:64px;display:flex;flex-direction:column;gap:2px;padding:9px 11px;border:0;border-radius:3px;background:var(--creux);color:var(--encre);font:500 15px/1.25 inherit;font-family:inherit;text-align:left;cursor:pointer}
.pas span{font-size:14px;color:var(--second)}
.pas button:hover{background:var(--trait)}
.pas button[aria-pressed=true],.pas button[aria-pressed=true] span{color:var(--fond)}.pas button[aria-pressed=true]{background:var(--rouge)}
.corps{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,2fr);gap:28px;margin-top:22px;align-items:start}
.effet{position:sticky;top:16px}
.effet h3{font-size:23px;line-height:1.2}
.effet p{margin-top:10px}.effet ul{margin-top:12px;font-size:16px}
.cas{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 10px!important}
.cas:empty{display:none}
.cas b{background:#17191b;color:#ffc247;font-weight:600;font-size:15px;padding:2px 9px;border:1px solid #6b6872;border-radius:2px}
#d-manuel:empty,#d-liste:empty{display:none}
#d-manuel{border-top:1px solid var(--trait);padding-top:10px}
#d-tires{font-size:15px;color:var(--second)}
#d-remet{font:inherit;font-weight:600;color:var(--lien);background:none;border:0;padding:4px 0;text-decoration:underline;text-underline-offset:3px;cursor:pointer}
.panneau{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:22px 16px;background:var(--plaque);color:var(--grave);border-radius:6px;padding:18px 18px 0;align-items:start}
.barre h4{font-size:16px;font-weight:600;line-height:1.25;padding-bottom:7px;margin-bottom:5px;border-bottom:1px solid #55525c}
.barre h4 span{display:block;font-weight:400;font-size:14px;color:#5fd3b8}
.barre.batterie h4 span{color:#ffc247}.barre.eteinte h4 span{color:#a5a2ac}
.dj{display:flex;align-items:center;gap:9px;width:100%;min-height:28px;padding:3px 0;background:none;border:0;color:#f1efea;font:400 14px/1.15 inherit;font-family:inherit;text-align:left;cursor:pointer}
.dj::before{content:"";flex:none;width:13px;height:13px;border-radius:50%;background:#0b0c0f;border:2px solid #5fd3b8}
.batterie .dj::before{border-color:#ffc247}
.dj:hover{color:#fff;text-decoration:underline;text-underline-offset:3px}
.eteinte .dj,.dj[aria-pressed=true]{color:#a09da7}
.eteinte .dj::before{border-color:#66636d}
.dj[aria-pressed=true]::before{background:#f1efea;border-color:#f1efea;box-shadow:0 0 0 2px var(--plaque),0 0 0 4px #d8646c}
#d-fiche{grid-column:1/-1;position:sticky;bottom:0;margin:0 -18px;padding:12px 18px 14px;background:#0b0c0f;color:#f1efea;border-radius:0 0 6px 6px;max-width:none;font-size:16px}
.aide{font-size:15px;color:var(--second);margin:2px 0 6px}
details .defile{margin-bottom:6px}
@media (max-width:900px){.corps{grid-template-columns:minmax(0,1fr)}.effet{position:static}.pas{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:640px){.pas{grid-template-columns:repeat(2,minmax(0,1fr))}.panneau{grid-template-columns:repeat(2,minmax(0,1fr));padding:14px 14px 0;gap:20px 12px}#d-fiche{margin:0 -14px;padding:12px 14px 14px}.dj{min-height:36px}.frise{flex-direction:column}.frise div{flex:none!important;display:flex;justify-content:space-between;gap:12px;align-items:baseline}}
"""

SCRIPT = """
const E = %s, Q = %s, SUITES = %s, G = {"BUS 1":0,"BUS 2":0,"BUS 3":0,"BUS 4":0,"ESS BUS 1":1,"ESS BUS 2":1,"BATT BUS":2};
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)], tires = new Set(); let pas = 0;
function montre() {
  const x = E[pas], perdu = new Set();
  $$(".barre").forEach(b => {
    const s = x[1][G[b.dataset.b]], barre = b.dataset.b.startsWith("ESS") && tires.has(b.dataset.b), mort = !s || barre;
    b.className = "barre" + (mort ? " eteinte" : s === "batterie" ? " batterie" : ""); b.querySelector("span").textContent = mort ? "hors tension" : s;
    b.querySelectorAll(".dj").forEach(d => { const n = d.textContent; d.setAttribute("aria-pressed", tires.has(n)); if (mort || tires.has(n)) perdu.add(n) });
  });
  $$(".pas button").forEach((b, i) => b.setAttribute("aria-pressed", i === pas));
  $("#d-cas").innerHTML = x[2].map(m => "<b>" + m + "</b>").join(""); $("#d-titre").textContent = x[3]; $("#d-texte").textContent = x[4]; $("#d-manuel").textContent = x[5];
  $("#d-liste").innerHTML = pas === 5 ? "" : SUITES.filter(([l, tous]) => tous ? l.every(n => perdu.has(n)) : l.some(n => perdu.has(n))).map(s => "<li>" + s[2] + "</li>").join("");
  $("#d-tires").hidden = !tires.size; $("#d-tires span").textContent = tires.size > 1 ? "Disjoncteurs tirés\u00a0: " + [...tires].join(", ") + "." : "Disjoncteur tiré\u00a0: " + [...tires].join("") + ".";
}
$$(".pas button").forEach((b, i) => b.addEventListener("click", () => { pas = i; montre() }));
$$(".dj").forEach(d => d.addEventListener("click", () => { const n = d.textContent, eteint = d.parentNode.classList.contains("eteinte") && !tires.has(n); if (tires.has(n)) tires.delete(n); else tires.add(n); $("#d-fiche").textContent = n + (tires.has(n) ? (eteint ? " tiré. Sa barre est déjà hors tension." : " tiré. " + Q[n]) : " renfoncé."); montre() }));
$("#d-remet").addEventListener("click", () => { tires.clear(); $("#d-fiche").textContent = "Tous les disjoncteurs sont renfoncés."; montre() });
montre();
""" % tuple(json.dumps(propre(x), ensure_ascii=False) for x in (ETAPES, QUAND, SUITES))

s = page("TBM 960 : plan de l'avion « study level »", TETE, CORPS, STYLE, SCRIPT)
visible = re.sub(r"<(style|script)>.*?</\1>", "", s, flags=re.S); assert "—" not in visible, "tiret long"
with open(sys.argv[1] + ".neuf", "w", encoding="utf-8", newline="\n") as f: f.write(s)
os.replace(sys.argv[1] + ".neuf", sys.argv[1]); print("ecrit :", len(s), "caracteres ;", N_NATIF, "coupures natives ;", BAS, "a", HAUT, "h")
