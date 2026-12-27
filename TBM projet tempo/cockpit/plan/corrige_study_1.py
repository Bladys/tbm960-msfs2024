"""Corrections du plan study level apres le premier regard : remplace ou s'arrete."""
import os
ICI = os.path.dirname(os.path.abspath(__file__))


def corrige(nom, R):
    p = os.path.join(ICI, nom); s = open(p, encoding="utf-8", newline="").read(); crlf = "\r\n" in s; s = s.replace("\r\n", "\n")
    for a, b in R:
        assert s.count(a) == 1, (nom, s.count(a), a[:90]); s = s.replace(a, b)
    with open(p + ".neuf", "w", encoding="utf-8", newline="") as f: f.write(s.replace("\n", "\r\n") if crlf else s)
    os.replace(p + ".neuf", p); print(nom, len(R), "remplacements")


# ------------------------------------------------ mise en page commune : espaces insecables dans le texte seulement
corrige("page_plan.py", [
    ('e = html.escape\n', '''e = html.escape
UNITES = "h|min|s|lb|ft|psi|mm|cm|m|kt|KIAS|KTAS|KCAS|USG|NM|pieds|gallons|nœuds|ampères|secondes|minutes|heures|dollars"


def insec(t):
    """Espaces insecables : ponctuation double, guillemets, milliers, unites."""
    t = re.sub(r" (?=[:;?!»])", "\\u00a0", t); t = re.sub(r"(?<=«) ", "\\u00a0", t); t = re.sub(r"(?<=\\d) (?=\\d{3}(?!\\d))", "\\u00a0", t)
    return re.sub(r"(?<=\\d) (?=%|(?:" + UNITES + r")\\b)", "\\u00a0", t)


def insec_html(t):
    """Meme chose dans une page : les balises, les styles et les scripts ne bougent pas."""
    return "".join(x if x.startswith("<") else insec(x) for x in re.split(r"(<(?:style|script)\\b.*?</(?:style|script)>|<[^>]*>)", t, flags=re.S))
'''),
    ('    js = f"<script>', '    tete, corps = insec_html(tete), insec_html(corps)\n    js = f"<script>'),
])

# ------------------------------------------------ le plan
corrige("faire_plan_study.py", [
    ("from page_plan import page, tableau, etapes, e\n", "from page_plan import page, tableau, etapes, e, insec\n"),
    # phrases completes, sans tete commune
    ('"Vérifier l\'interrupteur GENERATOR, appuyer sur RESET. Sinon, passer sur la génératrice de secours."', '"Le manuel demande de vérifier l\'interrupteur GENERATOR, puis d\'appuyer sur RESET. Si rien ne revient, on passe sur la génératrice de secours."'),
    ('"Garder le pilote automatique, le dégivrage, les feux, la radio 1, la navigation 1 et l\'air de cabine. Couper le reste."', '"Le manuel demande de garder le pilote automatique, le dégivrage, les feux, la radio 1, la navigation 1 et l\'air de cabine. Le reste peut être coupé."'),
    ('"Si tu vois dehors et qu\'il n\'y a pas de givre : ESS BUS TIE sur EMER. Sinon, couper à la main 5 disjoncteurs et 15 commandes."', '"Si tu vois dehors et qu\'il n\'y a pas de givre, le manuel fait passer l\'interrupteur ESS BUS TIE sur EMER. Sinon, il fait couper à la main 5 disjoncteurs et 15 commandes."'),
    ('"On peut revenir un moment sur NORM, par exemple pour sortir le train."', '"Le manuel permet de remettre ESS BUS TIE sur NORM un moment, par exemple pour sortir le train."'),
    ('"Voler avec l\'instrument de secours."', '""'),
    ('NOTE = {"BUS 1": "", "BUS 4": "", "BATT BUS": ""}\n', '''SUITES = [  # suites d'une perte : equipements, vrai s'il faut les perdre tous, phrase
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


'''),
    # durees : rythme mesure sur l'helice
    ('"Programme et enregistreur", (2, 3)', '"Programme et enregistreur", (1, 2)'), ('"Électricité et feux", (3, 4)', '"Électricité et feux", (2, 3)'), ('"Carburant", (2, 3)', '"Carburant", (1, 2)'),
    ('"Moteur et hélice", (7, 10)', '"Moteur et hélice", (4, 6)'), ('"Vol, train, volets, freins", (7, 10)', '"Vol, train, volets, freins", (4, 6)'),
    ('"Pressurisation, climatisation, oxygène", (5, 7)', '"Pressurisation, climatisation, oxygène", (3, 4)'), ('"Givre, sondes, instrument de secours", (4, 6)', '"Givre, sondes, instrument de secours", (2, 4)'),
    ('"Alarmes", (4, 5)', '"Alarmes", (2, 3)'), ('"Pages propres au TBM", (10, 14)', '"Pages propres au TBM", (6, 9)'), ('"Automanette et protections", (5, 8)', '"Automanette et protections", (3, 4)'),
    ('"Pannes, usure, visite avant vol", (6, 9)', '"Pannes, usure, visite avant vol", (3, 5)'), ('"Descente d\'urgence et atterrissage automatique", (7, 9)', '"Descente d\'urgence et atterrissage automatique", (4, 5)'),
    ('(13, "Sons", (5, 7)', '(13, "Sons", (3, 4)'), ('"Guide et contrôle final", (3, 5)', '"Guide et contrôle final", (2, 3)'),
    ("assert (BAS, HAUT) == (70, 100), (BAS, HAUT)", "assert (BAS, HAUT) == (40, 60), (BAS, HAUT)"),
    ("Ne pas la faire : 7 à 9 heures de moins", "Ne pas la faire : 4 à 5 heures de moins"),
    ('style="flex:85"', 'style="flex:50"'),
    ("<p>Les durées sont mes heures de travail. Elles s'appuient sur ce que j'ai déjà fait : l'automatisme de l'hélice, calé sur les films et contrôlé, a pris une heure. Chaque étape finit par un essai qui passe ou ne passe pas.</p>",
     "<p>Les durées sont mes heures de travail, contrôles compris. Repère mesuré : l'automatisme de l'hélice, calé sur les films et contrôlé par le calcul, m'a pris une heure. Ce que tes essais révéleront peut les allonger, car rien n'a encore volé dans le simulateur.</p>\n<p>Chaque étape finit par un essai qui passe ou ne passe pas.</p>"),
    ("Avance dans la panne, ou tire toi-même un disjoncteur.</p>", "Avance dans la panne, ou tire toi-même un disjoncteur.</p>\n<p>Une barre nourrit un groupe d'équipements. Chaque disjoncteur en coupe un seul.</p>"),
    ("<p>Ces barres, ces disjoncteurs et ces gestes viennent du manuel du TBM 960. ", "<p>Ces barres, ces disjoncteurs et ces gestes viennent du manuel du TBM 960. Au poste, tu en auras 71 sous la main ; les 12 de BUS 4 sont ailleurs dans l'avion. "),
    # contrastes et etiquettes
    (".frise .ici{background:var(--rouge);color:#fff}", ".frise .ici{background:var(--rouge);color:var(--fond)}"),
    (".pas button[aria-pressed=true]{background:var(--rouge);color:#fff}.pas button[aria-pressed=true] span{color:#fff}", ".pas button[aria-pressed=true],.pas button[aria-pressed=true] span{color:var(--fond)}.pas button[aria-pressed=true]{background:var(--rouge)}"),
    ("padding:3px 9px;border-radius:2px}", "padding:2px 9px;border:1px solid #6b6872;border-radius:2px}"),
    # script : tout vient des listes ci-dessus
    ('const E = %s, Q = %s, G = {', 'const E = %s, Q = %s, SUITES = %s, G = {'),
    ('''/* suites d'une perte : [equipements, true s'il faut les perdre tous, phrase] */
const SUITES = [
  [["AP SERVOS","AP CTRL","AHRS 1","AHRS 2"], false, "Plus de pilote automatique : tu voles à la main."],
  [["LDG GEAR","LDG CONT"], false, "Le train ne sort plus avec son levier. Il reste la pompe de secours, jusqu'à 110 coups."],
  [["FLAPS"], false, "Les volets restent où ils sont."],
  [["PITOT L","PITOT R & STALL"], false, "Une sonde de vitesse n'est plus chauffée : dans le givre, elle peut mentir."],
  [["AIRFRAME DE ICE","PROP DE ICE","L WS DE ICE"], false, "Le dégivrage est incomplet : il faut sortir du givre."],
  [["FUEL SEL"], false, "Le réservoir ne change plus tout seul : à toi de tourner le sélecteur."],
  [["AUX BP"], false, "Si la pompe du moteur faiblit, plus rien ne l'aide."],
  [["CPCS PWR1","CPCS PWR2"], true, "La pression de la cabine n'est plus réglée."],
  [["PFD 1","PFD 2","MFD"], true, "Les trois grands écrans sont noirs."]];
''', ""),
    ('$("#d-manuel").textContent = x[5] ? "Le manuel demande : " + x[5].charAt(0).toLowerCase() + x[5].slice(1) : "";', '$("#d-manuel").textContent = x[5];'),
    ('"Disjoncteurs tirés : " + ', '"Disjoncteurs tirés\\u00a0: " + '), ('"Disjoncteur tiré : " + ', '"Disjoncteur tiré\\u00a0: " + '),
    ('% (json.dumps(ETAPES, ensure_ascii=False), json.dumps(QUAND, ensure_ascii=False))', '% tuple(json.dumps(propre(x), ensure_ascii=False) for x in (ETAPES, QUAND, SUITES))'),
])
