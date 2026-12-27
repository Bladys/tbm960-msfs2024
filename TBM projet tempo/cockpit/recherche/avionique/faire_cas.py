# Fabrique faits_avionique_cas.json : liste des messages CAS du TBM 960, puis controle chaque message
# (texte + couleur) contre les couleurs de texte du manuel officiel, page par page.
import json, re, sys, collections
import pymupdf as fitz

PDF = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim960/pim960.pdf'
SORTIE = 'H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/faits_avionique_cas.json'

N, D, A, P = 'usage normal', 'depassement ou erreur', 'automatisme', 'panne'
M753 = 'MOD70-0753-00C'

# texte, variantes affichees, systeme, cas d'emploi, condition d'allumage, restriction, version, premiere action, pages pdf, donnee a simuler
ROUGE = [
 ('ABORT APR', [], 'navigation', P, "Perte de la navigation GPS pendant une approche : l'approche est abandonnée, le niveau de service disparaît du HSI", 'approche', '', 'Remise de gaz', [167, 879], 'intégrité GPS (panne GPS)'),
 ('AURAL WRN 1 CHL', [], 'alarmes sonores', P, "Un des deux canaux d'alarme sonore est perdu ; le système passe seul sur l'autre canal", '', '', 'Aucune', [166], 'panne audio'),
 ('AURAL WRN FAIL', [], 'alarmes sonores', P, "Plus aucune alarme sonore (décrochage, survitesse, train)", '', '', 'Tenir les vitesses : volets UP 105-266 kt, TO 100-178 kt, LDG 85-122 kt', [165], 'panne audio'),
 ('CABIN ALTITUDE', [], 'pressurisation', D, "Altitude cabine supérieure à 10 000 ft ; suivi de USE OXYGEN MASK et de la voix répétée trois fois", '', '', 'Masques à oxygène', [154, 831], 'altitude cabine'),
 ('CABIN DIFF PRESS', [], 'pressurisation', D, "Pression différentielle cabine supérieure à 6,4 psi (± 0,2 psi ; 441 mb)", '', '', 'Contrôler, puis BLEED sur OFF/RST', [156, 831], 'pression différentielle'),
 ('DOOR', [], 'portes', N, "Porte cabine ou porte pilote (si posée) non verrouillée", '', '', "Au sol : trouver la porte sur la page synoptique de l'avion (MFD), verrouiller", [158, 655, 658], 'état des portes'),
 ('EDM', [], 'e-copilot', A, "Mode de descente d'urgence en marche ; peut s'engager 45 s après CABIN ALTITUDE et USE OXYGEN MASK", 'en vol', '', "Masques ; deux appuis sur AP/TRIM DISC pour l'annuler", [155], 'altitude cabine, altitude, pilote automatique'),
 ('FADEC FAIL', [], 'moteur', P, "Le FADEC ne peut plus moduler ni commander la puissance : débit carburant figé ou moteur arrêté", '', '', 'Selon le cas : panne moteur en vol ou régulation dégradée', [111, 115, 744], 'panne FADEC'),
 ('FEATHER', [], 'hélice', P, "Hélice en drapeau et moteur au ralenti après une panne d'un composant du système FADEC", '', '', 'THROTTLE au ralenti, 120 kt, atterrissage forcé', [125, 744], 'panne FADEC / hélice'),
 ('FLAPS ASYM', [], 'volets', P, "Dissymétrie de braquage : le moteur des volets s'arrête et reste bloqué", '', '', 'Tirer le disjoncteur FLAPS', [143], 'panne de volets'),
 ('FUEL CLOGGING', [], 'carburant', P, "Filtre carburant moteur colmaté, le carburant n'est plus filtré", '', '', 'Atterrir dès que possible ; au sol, ne pas décoller', [147, 785], 'panne filtre'),
 ('FUEL OFF', [], 'carburant', N, "Le sélecteur FUEL TANK SELECTOR est sur OFF", '', '', 'Ouvrir le robinet', [781, 785], 'position du sélecteur'),
 ('FUEL PRESS', [], 'carburant', N, "Pression à la sortie de la pompe mécanique inférieure à 10 psi (± 2 psi)", '', '', "Contrôler le carburant, changer de réservoir, AUX BP", [144, 785], 'pression carburant'),
 ('GEAR UNSAFE', [], 'train', N, "Train non verrouillé dans la position demandée (allumé avec le voyant rouge du panneau LANDING GEAR)", '', '', 'Contrôle CHECK DOWN, procédure train', [209, 723], 'position des trois jambes'),
 ('HOMESAFE RQST', [], 'e-copilot', A, "HomeSafe prend la main et déclare une urgence dans 15 s", '', '', "Deux appuis sur AP/TRIM DISC pour l'annuler", [168, 882], 'bouton HomeSafe, LVL depuis 2 min, fin de EDM'),
 ('HS CONFIG MODE', [], 'e-copilot', P, "HomeSafe resté en mode de configuration après une opération de maintenance", "à la mise en route de l'avionique", '', 'Ne pas démarrer le moteur', [171, 884], 'état de maintenance'),
 ('ITT', [], 'moteur', D, "Moteur tournant : ITT > 900 °C, ou > 850 °C pendant plus de 20 s. Démarrage : ITT > 1 000 °C, ou > 900 °C plus de 5 s, ou > 850 °C plus de 20 s", '', '', 'Réduire ; au démarrage, abandonner', [120, 752], 'ITT, phase moteur'),
 ('NG', [], 'moteur', D, "Ng > 104,3 %, ou > 104 % pendant plus de 20 s", '', '', 'AT débrayé, réduire sous 104 %', [122, 752], 'Ng'),
 ('NO DISPATCH', [], 'moteur', P, "Panne d'un composant du système FADEC : décollage interdit", 'au sol seulement', '', 'Ne pas décoller', [181, 745], 'panne FADEC, avion au sol'),
 ('O2 CYL CLOSED', [], 'oxygène', N, "Robinet d'isolement de la bouteille d'oxygène fermé (microcontact)", '', '', "Ouvrir la bouteille ; vol interdit sinon", [157, 840], 'robinet de bouteille'),
 ('OIL PRESS', [], 'moteur', D, "Haute : > 175 psi, ou > 135 psi plus de 20 s. Basse : < 40 psi, ou < 60 psi plus de 20 s, ou < 100 psi plus de 20 s avec Ng > 72 %", 'inhibé pendant le démarrage', '', '120 kt en palier au minimum de puissance, atterrir', [113, 753], "pression d'huile, Ng"),
 ('OIL TEMP', [], 'moteur', D, "Haute : > 110 °C, ou > 104 °C plus de 10 min. Basse : < -40 °C", '', '', 'Puissance minimale, atterrir', [123, 754], "température d'huile"),
 ('PARK BRAKE', [], 'freins', N, "Bouton du frein de parc sur ON", '', '', 'Desserrer avec appui sur les pédales', [346, 348, 733], 'bouton du frein de parc'),
 ('PRESSU OFF', [], 'pressurisation', N, "Interrupteur BLEED sur OFF/RST, ou arrêt du prélèvement d'air (EBAS) par défaut", '', '', 'Masques au-dessus de 10 000 ft, réarmer BLEED', [152, 831], 'interrupteur BLEED'),
 ('PROP', [], 'hélice', D, "Np ≥ 2 100 tr/min, ou > 2 030 tr/min plus de 20 s", '', '', 'Réduire puissance et vitesse', [119, 753], 'Np'),
 ('THROTTLE FAIL', [], 'moteur', P, "Le FADEC ne reçoit plus la position de la manette et garde la dernière position valable", '', '', 'AT débrayé', [115, 744], 'panne FADEC'),
 ('USP ACTIVE', [], 'e-copilot', A, "Protection contre les basses vitesses en action, pilote automatique engagé", 'AP engagé', '', "Ne pas débrayer l'AP", [164], 'vitesse, incidence, volets, AP'),
]
AMBRE = [
 ('ACFT CONF MISM', [], 'e-copilot', A, "Position des volets ou du train différente de celle des leviers, après reprise en main de HomeSafe", '', '', 'Mettre les leviers en accord', [219, 884], 'positions et leviers'),
 ('AFRM DEICE FAIL', [], 'givrage', P, "Panne d'une des deux impulsions pneumatiques de dégivrage des bords d'attaque (voyant rouge)", '', '', 'Quitter le givrage', [242, 864], 'panne dégivrage'),
 ('AP ON YD OFF', [], 'pilote automatique', N, "Pilote automatique engagé, amortisseur de lacet coupé", '', '', "Remettre l'YD", [256], 'états AP et YD'),
 ('APR DWNGRADE', [], 'navigation', P, "Approche GPS ramenée à un niveau de service inférieur (perte d'intégrité SBAS)", 'approche', '', 'Changer les minimums', [260, 879], 'intégrité SBAS'),
 ('AUTO SEL', [], 'carburant', N, "Séquenceur de réservoirs inactif ou en panne ; aussi si l'ordre n'est pas exécuté en 12 s", '', '', 'FUEL SEL sur AUTO', [223, 784, 786], 'FUEL SEL, sélecteur'),
 ('AUX BP ON', [], 'carburant', N, "Pompe électrique de carburant en marche (manuel ou automatique)", '', '', "Normal si l'interrupteur est sur ON", [222, 785], 'pompe électrique'),
 ('BAT AMP', [], 'électricité', N, "Courant de batterie supérieur à 50 A au sol ; normal juste après le démarrage", 'au sol', '', 'Attendre moins de 50 A pour décoller', [228], 'courant de batterie'),
 ('BAT OFF', [], 'électricité', N, "Batterie non reliée à la barre principale : sélecteur SOURCE sur OFF ou prise de batterie débranchée", '', '', 'SOURCE sur OFF puis BATT', [229, 797, 807], 'sélecteur SOURCE, barres'),
 ('CARGO DOOR', [], 'portes', N, "Porte de la soute avant non verrouillée", '', '', 'Fermer ; en vol, réduire la vitesse', [274, 659], 'état de la porte'),
 ('CHIP', [], 'moteur', P, "Limaille détectée dans l'huile (réducteur ou boîtier d'accessoires)", '', '', 'Réduire, atterrir ; au sol, ne pas décoller', [191, 755], 'panne moteur'),
 ('ECS DEGRADED', [], 'pressurisation', P, "Pressurisation dégradée sans perte totale, ou chauffage dégradé", '', '', 'Abréger le vol', [236, 831], 'panne ECS'),
 ('ENG OP DEGRADED', [], 'moteur', P, "FADEC en mode dégradé avec effet sur la marche du moteur", '', '', 'Manette 2 s au ralenti, puis doucement', [195, 744], 'panne FADEC'),
 ('ENG PROT ACTIVE', [], 'moteur', A, "Protection moteur du FADEC en action sur le couple ou le Ng : puissance limitée", '', '', 'Réduire si le dépassement dure plus de 10 s', [192, 743], 'logique FADEC'),
 ('ESP DEGRADED AOA', [], 'e-copilot', P, "Protection d'incidence à basse vitesse hors service", '', '', 'Rester au-dessus de 1,3 Vs', [254], 'panne incidence'),
 ('ESP DEGRADED IAS', [], 'e-copilot', P, "Protection de haute vitesse hors service ; AT peut-être aussi", '', '', 'Rester sous 266 kt', [253], 'panne anémométrique'),
 ('ESP FAIL', [], 'e-copilot', P, "Protections de tangage, roulis, haute vitesse et incidence hors service ; AT peut-être aussi", '', '', "Rester dans l'enveloppe", [252], 'panne ESP'),
 ('EXCEEDANCE', [], 'moteur', D, "Dépassement d'un paramètre moteur ou de VMO enregistré pendant le vol", 'au sol, moteur arrêté', '', 'Prévenir la maintenance', [273, 755], 'mémoire des dépassements'),
 ('FADEC COM 1 CHL', [], 'moteur', P, "Liaison perdue entre un canal du FADEC et l'avionique", '', '', 'Au sol, ne pas décoller', [197, 744], 'panne FADEC'),
 ('FADEC FAULT', [], 'moteur', P, "Défaut d'un composant du FADEC sans effet sur la marche du moteur", '', '', 'Atterrir dès que raisonnable', [196, 743], 'panne FADEC'),
 ('FEATHER MISMATCH', [], 'hélice', N, "Hélice pas en drapeau après une demande par l'interrupteur GND FEATHER (normal moteur arrêté ou manette hors ralenti)", '', '', 'GND FEATHER sur OFF', [193, 764], 'GND FEATHER, pas'),
 ('FUEL CLOGGING', [], 'carburant', P, "Colmatage imminent du filtre carburant moteur", '', '', 'Au sol, ne pas décoller', [226, 785], 'panne filtre'),
 ('FUEL IMBALANCE', [], 'carburant', D, "Écart entre réservoirs supérieur à 15 USG (57 l) pendant plus de 30 s", '', '', 'Prendre le réservoir le plus plein', [224, 786], 'quantités gauche et droite'),
 ('FUEL LOW', ['FUEL LOW L', 'FUEL LOW R', 'FUEL LOW L-R'], 'carburant', N, "Carburant utilisable ≤ 9 USG (34 l) dans le réservoir nommé", '', '', "Vérifier le passage automatique sur l'autre réservoir", [146, 783, 786], 'quantités gauche et droite'),
 ('GPU DOOR', [], 'portes', N, "Trappe de la prise de parc non fermée", '', '', 'Fermer', [275, 798, 807], 'état de la trappe'),
 ('GWX FAIL', [], 'radar', P, "Radar météo hors service", '', '', 'Vérifier le disjoncteur WXR', [270], 'panne radar'),
 ('HS ABN BRAKES', [], 'e-copilot', P, "Le servomoteur de frein de HomeSafe fonctionne", '', '', 'Deux appuis sur AP/TRIM DISC avant 200 ft en finale', [220, 733], 'servomoteur de frein'),
 ('ICE DETECTED', [], 'givrage', A, "Givre détecté en mode AUTO : tous les dégivrages se sont mis en marche", 'mode AUTO', '', 'Passer en MAN et vérifier', [250, 863], 'givrage, mode du panneau'),
 ('ICE DETECTION FAIL', [], 'givrage', P, "Panne du détecteur de givre ou de la carte du panneau DE ICE SYSTEM", '', '', 'Passer en MAN', [251, 863], 'panne détecteur'),
 ('IGNITION', [], 'moteur', N, "Allumeurs alimentés", '', '', 'Normal au démarrage ou sur ON', [276, 756], "état de l'allumage"),
 ('INERT SEP FAIL', [], 'givrage', P, "Volets du séparateur pas à fond 50 s après la mise en marche, ou pas rentrés 50 s après l'arrêt", '', '', 'Quitter le givrage', [244, 760], 'panne séparateur'),
 ('ITT HI', [], 'moteur', D, "Moteur tournant : ITT > 850 °C depuis moins de 20 s. Démarrage : > 900 °C depuis moins de 5 s", '', "avec " + M753 + " : aussi ≥ 850 °C depuis moins de 20 s au démarrage", 'AT débrayé, réduire', [190, 753], 'ITT, phase moteur'),
 ('LDG GEAR UP', [], 'train', D, "Train non verrouillé bas avec la manette près du ralenti ou les volets près de LDG", '', '', 'Sortir le train', [206, 727], 'train, manette, volets'),
 ('LMTD DISPATCH', [], 'moteur', P, "Défaut mineur du FADEC : vols permis pendant 50 heures de vol", 'au sol seulement', '', 'Compter les 50 heures', [277, 745], 'panne FADEC, avion au sol'),
 ('LOW LVL FAIL', ['LOW LVL FAIL L', 'LOW LVL FAIL R', 'LOW LVL FAIL L-R'], 'carburant', P, "Panne du capteur de niveau bas du réservoir nommé", '', '', 'Surveiller les jauges', [225, 786], 'panne capteur'),
 ('LOW VOLTAGE', [], 'électricité', D, "Tension de batterie sous la valeur minimale (la procédure parle de moins de 26 V)", '', '', 'Surveiller, GENERATOR sur ST-BY', [231, 807], 'tension de batterie'),
 ('MAIN GEN', [], 'électricité', N, "Génératrice principale non reliée à la barre principale", '', '', 'GENERATOR sur MAIN, RESET', [230, 797, 807], 'génératrice, sélecteur'),
 ('NP 2000 MAX', [], 'hélice', P, "Le FADEC commande Np à 2 000 tr/min ; couple disponible réduit à environ 96 %", '', '', 'Ne pas engager AT', [198, 745], 'panne avionique, surcouple ou FCU'),
 ('OIL PRESS', [], 'moteur', D, "Haute : > 135 psi depuis moins de 20 s. Basse, moteur tournant : < 60 psi depuis moins de 20 s", 'inhibé pendant le démarrage', "sans " + M753 + " : < 100 psi plus de 5 s avec Ng > 72 %. Avec " + M753 + " : < 100 psi moins de 20 s avec Ng > 72 %, ou < 100 psi avec Ng ≤ 72 %", 'Voir OIL PRESS rouge', [113, 754], "pression d'huile, Ng"),
 ('OIL TEMP', [], 'moteur', D, "Haute : > 104 °C depuis moins de 10 min. Basse : < 15 °C", '', "sans " + M753 + " : < 15 °C seulement moteur tournant avec Ng > 72 %", 'Voir OIL TEMP rouge', [123, 754], "température d'huile, Ng"),
 ('PITOT HT ON', ['PITOT HT ON L', 'PITOT HT ON R', 'PITOT HT ON L-R'], 'givrage', N, "Chauffage de pitot en marche (contrôlé au sol pendant la visite avant vol ; condition exacte dans le guide Garmin)", '', '', 'Couper après essai', [316, 866], 'interrupteur PITOT, avion au sol'),
 ('PITOT NO HT', ['PITOT NO HT L', 'PITOT NO HT R', 'PITOT NO HT L-R'], 'givrage', N, "Chauffage du pitot nommé en panne, ou interrupteur PITOT coupé moteur tournant", '', '', 'Interrupteur sur ON, éviter le givrage', [248, 866], 'interrupteur PITOT, moteur'),
 ('PRESSU BACKUP', [], 'pressurisation', P, "Altitude cabine réglée sur la valeur de secours de 9 800 ft au lieu de la LFE", '', '', 'Adapter la descente sous 9 800 ft', [237, 831], 'panne ECS'),
 ('PROP DEICE FAIL', [], 'givrage', P, "Panne du dégivrage électrique de l'hélice (voyant rouge)", '', '', 'Faire varier le régime, quitter le givrage', [243, 865], 'panne dégivrage'),
 ('PROP DEICE ON', [], 'givrage', D, "Moteur arrêté avec l'interrupteur PROP DE ICE encore sur ON", 'moteur arrêté', '', 'Couper (10 s au plus moteur arrêté)', [865], 'interrupteur, moteur'),
 ('SET PWR TO IDLE', [], 'moteur', D, "Manette hors du ralenti alors que le moteur est prêt pour le démarrage", 'avant démarrage', '', 'Manette au ralenti', [194, 334], 'manette, ENGINE MODE'),
 ('STALL HEAT ON', [], 'givrage', N, "Chauffage de la sonde de décrochage en marche (contrôlé au sol pendant la visite avant vol ; condition exacte dans le guide Garmin)", '', '', 'Couper après essai', [316, 866], 'interrupteur PITOT, avion au sol'),
 ('STALL NO HEAT', [], 'givrage', N, "Chauffage de la sonde de décrochage en panne, ou interrupteur PITOT coupé moteur tournant", '', '', 'Surveiller la vitesse', [249, 866], 'interrupteur PITOT, moteur'),
 ('TCAS FAIL', [], 'trafic', P, "Système de trafic hors service", '', '', 'Veille extérieure', [271], 'panne trafic'),
 ('TRAFFIC FAIL', [], 'trafic', P, "Système de trafic hors service (le trafic ADS-B IN peut rester affiché)", '', '', 'Veille extérieure', [272], 'panne trafic'),
 ('USE OXYGEN MASK', [], 'oxygène', D, "Altitude cabine supérieure à 10 000 ft, avec la voix « Use oxygen mask »", '', '', 'Masques à oxygène', [154, 840], 'altitude cabine'),
 ('VACUUM LOW', [], 'givrage', N, "Dépression insuffisante pour les boudins de dégivrage (pressostat) ; allumé moteur arrêté", '', '', 'Surveiller le dégivrage', [239, 858], "air du moteur"),
 ('XPDR ADS-B FAIL', ['XPDR1 ADS-B FAIL', 'XPDR2 ADS-B FAIL'], 'transpondeur', P, "Fonction ADS-B OUT du transpondeur nommé hors service", '', '', "Passer sur l'autre transpondeur", [269, 875], 'panne transpondeur'),
 ('XPDR FAIL', ['XPDR1 FAIL', 'XPDR2 FAIL'], 'transpondeur', P, "Transpondeur nommé hors service", '', '', "Passer sur l'autre transpondeur", [268], 'panne transpondeur'),
]
BLANC = [
 ('ABORTING START', [], 'moteur', A, "Arrêt du moteur en cours après un démarrage abandonné (par le FADEC ou le pilote)", '', '', '', [335, 757], 'séquence FADEC'),
 ('ESP OFF', [], 'e-copilot', N, "Protections ESP et protection moteur de l'AT coupées par le bouton Stability & Protection du GTC", '', '', 'Remettre en marche après exercice', [766], 'réglage du GTC'),
 ('FEATHER SECURED', [], 'hélice', N, "Servomoteur d'AT embrayé pour tenir la manette au ralenti après une demande GND FEATHER", '', "seulement avec " + M753, '', [339, 764], 'GND FEATHER, AT'),
 ('INERT SEP ON', [], 'givrage', N, "Volets du séparateur à fond de course (environ 40 s) et interrupteur sur ON", '', '', '', [760], 'séparateur'),
 ('NO ICE DETECTED', [], 'givrage', N, "Plus de givre depuis 60 s : retour en AUTO possible", '', '', '', [250, 863], 'givrage'),
 ('STARTER', [], 'moteur', N, "Démarreur-génératrice en marche en démarreur (démarrage ou brassage)", '', '', '', [335, 757, 758], 'démarreur'),
]
COUL = {'rouge': 0xFF0000, 'ambre': 0xFFD600, 'blanc': 0xFFFFFF}

def repere(doc):
    r = {}
    for p in (94, 95, 96):
        for l in doc[p - 1].get_text().split('\n'):
            m = re.match(r'(.+?) \.{5,} ?(\S+)', l)
            if m:
                r.setdefault(m.group(1).strip(), []).append(m.group(2))
    return r

def spans(doc, p):
    o = []
    for b in doc[p - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if s['text'].strip():
                    o.append((re.sub(r'\s+', ' ', s['text'].strip()), s['color']))
    return o

def main():
    doc = fitz.open(PDF)
    idx = repere(doc)
    sortie, soucis = [], []
    for coul, liste in (('rouge', ROUGE), ('ambre', AMBRE), ('blanc', BLANC)):
        for i, (t, var, sys_, emploi, cond, restr, ver, act, pages, don) in enumerate(liste):
            vus = []
            for p in pages:
                txt = ' | '.join(s for s, c in spans(doc, p) if c == COUL[coul])
                cles = [t] + var
                if t == 'XPDR ADS-B FAIL': cles = ['XPDR1']
                if t == 'XPDR FAIL': cles = ['XPDR1 FAIL', 'XPDR2 FAIL']
                ok = any(re.search(r'(^|\| | )' + re.escape(k) + r'( |$|\|)', txt) for k in cles)
                if ok: vus.append(p)
            if not vus: soucis.append((coul, t, pages))
            rep = idx.get(t) or idx.get(t + ' L-R') or []
            if t == 'FUEL CLOGGING': rep = ['3.8.4'] if coul == 'rouge' else ['3A.8.5']
            if t == 'USE OXYGEN MASK' or t == 'CABIN ALTITUDE': rep = ['3.10.3']
            if t in ('THROTTLE FAIL', 'FADEC FAIL'): rep = ['3.3.8']
            if t == 'XPDR FAIL': rep = ['3A.12.17']
            if t == 'XPDR ADS-B FAIL': rep = ['3A.12.18']
            sortie.append(dict(ordre=len(sortie) + 1, texte=t, couleur=coul, affichages=var or [t], systeme=sys_,
                emploi=emploi, condition=cond, restriction=restr, version=ver, premiere_action=act,
                donnee_a_simuler=don, pages_pdf=pages, page_manuel=rep, couleur_verifiee_pages=vus, marque='[D]'))
    cpt = collections.Counter(m['couleur'] for m in sortie)
    aff = collections.Counter()
    emp = collections.Counter()
    for m in sortie:
        aff[m['couleur']] += len(m['affichages']); emp[(m['couleur'], m['emploi'])] += 1
    j = dict(
        titre='Messages CAS du TBM 960 (Garmin G3000)',
        source='Pilot\'s Information Manual TBM 960, P/N DMMPIPYEE0EN, édition 0, révision 04 (février 2023) ; numéros de page = pages du fichier PDF',
        marques='[D] texte et condition du manuel ; couleur contrôlée sur la couleur du texte dans le PDF ; emploi et donnee_a_simuler = classement [E]',
        reserve='Le manuel renvoie au guide Garmin 190-02923-00 pour la liste de tous les messages possibles (p620) : cette liste n\'est pas complète.',
        code_couleur=dict(rouge='action immédiate, MASTER WARNING rouge clignotant, carillon répété', ambre='action dès que possible, MASTER CAUTION ambre fixe, un carillon', blanc='état d\'un système, pas d\'action'),
        comptes=dict(familles=dict(cpt), affichages=dict(aff), total_familles=len(sortie), total_affichages=sum(aff.values()),
                     emploi={c: {e: n for (cc, e), n in emp.items() if cc == c} for c in cpt}),
        messages=sortie)
    json.dump(j, open(SORTIE, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print(j['comptes'])
    print('sans couleur retrouvée :', soucis)
    print('sans repère du manuel :', [m['texte'] + '/' + m['couleur'] for m in sortie if not m['page_manuel']])
    for m in sortie:
        if set(m['couleur_verifiee_pages']) != set(m['pages_pdf']):
            print('  pages sans la couleur :', m['texte'], m['couleur'], sorted(set(m['pages_pdf']) - set(m['couleur_verifiee_pages'])))
    # index du manuel non couvert
    noms = {m['texte'] for m in sortie} | {a for m in sortie for a in m['affichages']}
    print('index non couvert :', [k for k in idx if k not in noms and k.replace(' L-R', '') not in noms])

if __name__ == '__main__':
    main()
