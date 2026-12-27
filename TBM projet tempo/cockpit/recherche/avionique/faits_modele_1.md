# Faits : l'avionique du TBM 960 (Garmin G3000) et ce que MSFS 2024 permet

Relevé fait le 23/12/2026. Ce fichier sert à écrire les plans. Il ne contient pas de code.

## 0. Comment lire ce fichier

| Repère | Sens |
|---|---|
| [D] | Document officiel. « p831 » = page 831 du fichier PDF du manuel du TBM 960 (PIM, P/N DMMPIPYEE0EN, édition 0, révision 04, février 2023). « WT » = documentation ou code officiel du G3000 de Working Title, publié par Microsoft. « SDK » = documentation du kit de développement de MSFS 2024. « G930 » = guide Garmin officiel du TBM 930 (190-02047-02, juin 2020) : valable pour le 930, pas garanti pour le 960. |
| [M] | Mesuré ou compté sur une photo, un dessin ou du code. La précision est donnée. |
| [E] | Estimé, ou source non officielle : « annonce » = annonce de vendeur, « presse » = article. |

Tailles de travail [E], calées sur des greffons publiés que j'ai comptés (paragraphe 3.9) :

| Mot | Sens |
|---|---|
| Réglage | Fichiers de configuration seulement, aucun code |
| Petit | moins de 300 lignes de code |
| Moyen | 300 à 1 500 lignes |
| Gros | 1 500 à 6 000 lignes |
| Très gros | plus de 6 000 lignes |

Fichier compagnon : `faits_avionique_cas.json` (les 86 messages CAS, prêts à être lus par un script).
Images et relevés : `H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/avionique/pages/`.

## 1. L'essentiel

1. Le TBM 960 a un Garmin G3000 : 2 écrans pilotes (PFD), 1 écran central (MFD), 2 contrôleurs tactiles (GTC) sous l'écran central [D p619, p631].
2. MSFS 2024 livre un G3000 complet (Working Title, version 2). Il est prévu pour servir tel quel. On l'adapte avec un fichier `panel.xml` et des greffons (plugins), sans copier son code [D WT].
3. Ce G3000 donne tout ce qui est commun aux avions : horizon, bandes, HSI, cartes, radios, plan de vol, procédures, approches, pilote automatique, trafic, terrain, cartes d'aéroport, checklists [D WT].
4. Il ne donne rien de propre au TBM. Il faut écrire : la bande moteur de l'écran central, les 86 messages CAS, les synoptiques, les pages « Aircraft Systems » du GTC, les lois de l'automanette, EDM, USP, HomeSafe, l'affichage de secours et les comparateurs [M, lecture de tout le code publié : 1 282 fichiers, 234 193 lignes].
5. Ordre de grandeur : 10 000 à 21 000 lignes de code sans HomeSafe ni SurfaceWatch [E] (paragraphe 6). Repère : le greffon publié du SR22T fait 20 200 lignes, celui du CJ4 6 300 [M].
6. DISPLAY BACKUP (moteur et CAS sur l'écran gauche) est une étape normale du démarrage [D p334]. Il faut donc une version simple de ce mode très tôt.
7. La liste CAS du 960 s'affiche en bas à gauche de l'écran central, dans la bande moteur, pas sur l'écran pilote [M, photos p632 et p644].
8. L'automanette bouge vraiment la manette des gaz [D p766]. L'animation de la manette doit suivre aussi l'automanette.
9. 28 messages CAS sur 86 apparaissent en usage normal, 17 par dépassement ou erreur, 7 par un automatisme, 34 seulement sur panne [M, mon classement].
10. Il n'existe ni page de pression des pneus ni capteur de pneus dans le manuel du 960 [M, recherche dans les 945 pages].
11. Licence du code publié : MIT, avec une clause en plus : usage dans Microsoft Flight Simulator uniquement [D].
12. Hors de portée : copie exacte du logiciel Garmin, cartes Jeppesen, services par abonnement (météo Connext réelle, SiriusXM, téléphone satellite) (paragraphe 4.9).
13. Le guide Garmin du TBM 960 (190-02923-00) n'est pas public. Le dessin exact de plusieurs pages reste donc inconnu. Le guide du TBM 930 et les photos du manuel servent de modèle.
14. Les photos du manuel sont écrasées en largeur (rapport 0,83 à 0,87) [M]. Ne jamais y mesurer un écran sans correction.
15. À l'écran, le 960 se distingue du 930 par le cadran moteur unique, les messages FADEC, le démarrage automatique, la détection de givre et HomeSafe : 31 messages CAS sur 86 sont absents du guide du 930 [M] (paragraphe 2.20).
16. État du paquet actuel : `panel.cfg` vide, pilote automatique coupé, une seule barre électrique, pas de son, pas de modèle intérieur [M]. Tout est à créer.

## 2. Le vrai système

### 2.1 Deux versions de planche

| Point | Avant MOD70-0800-00 (jusqu'au n° 1463) | Après MOD70-0800-00 (à partir du n° 1465) | Source |
|---|---|---|---|
| Bouton BARO pilote | À gauche du panneau AFCS | Panneau de gauche, sous DISPLAY BACKUP | [D p619-620, p627, p639] |
| Bouton LVL | Au-dessus du panneau AFCS | À gauche du panneau AFCS, à la place de BARO | [D p631, p643], [M photos] |
| SEATS HTRS MASTER | Interrupteur | Poussoir avec voyant | [D p618, p627, p639] |
| Éclairage des disjoncteurs | Interrupteur | Poussoir avec voyant | [D p627, p639] |
| Volant | Touche « stormscope clear » | Touche de validation des checklists | [D p627, p639, p647] |

Numéros de série : le manuel sépare « jusqu'au n° 1463 » et « à partir du n° 1465 » pour l'interrupteur et le poussoir SEATS HTRS [D p286, p293, p328, p342, p375]. Le lien avec MOD70-0800-00 est une déduction [E].
Une autre modification, MOD70-0753-00C, change les jauges, quelques seuils CAS et ajoute le message FEATHER SECURED [D p69-80, p753-754, p339].
Il faut choisir UNE version pour l'avion. La version récente (après les deux modifications) est la mieux décrite par le manuel [E].

### 2.2 Matériel

| Élément | Référence | Nombre | Source |
|---|---|---|---|
| Écrans | GDU 1250W, 12 pouces, 1280 × 800 pixels | 3 | nombre [D p619] ; modèle [E annonce] ; pixels [D WT] |
| Contrôleurs tactiles | GTC 580, 5,8 pouces, 1280 × 768, infrarouge | 2 | nombre [D p631] ; modèle [E annonce] ; écran [D communiqué Garmin]. Une annonce de 2025 cite GTC 585 |
| Panneau du pilote automatique | GMC 711 AT | 1 | [E annonce] |
| Pilote automatique | GFC 700 | 1 | [D p51] |
| Calculateurs intégrés (GPS, NAV, COM) | GIA 64W ou 64E | 2 | nombre [D p52, p63] ; modèle [E annonces, contradictoires] |
| Calculateurs moteur/cellule | GEA 71B | 2 | [E annonce] ; deux disjoncteurs ENGINE AIRFRAME [D p799-800] |
| Centrales anémométriques | GDC 72B | 2 | nombre [D p63] ; modèle [E] |
| Centrales d'attitude | GRS 79 + GMU 44 | 2 | nombre [D p63] ; modèle [E] |
| Audio | GMA 36B | 1 | GMA [D p621] ; modèle [E] |
| Transpondeurs | GTX 345 + GTX 335, ou 2 × GTX 345 | 1 ou 2 | nombre [D p63, p875] ; modèle [E] |
| Servomoteurs | 4 × GSA 81, GSA 87 (automanette), GTA 82 (compensateur) | 6 | [E annonce] |
| Radar météo | GWX 8000 ou GWX 70 | 1 | GWX [D p270] ; modèle [E annonces, contradictoires] |
| Trafic actif | GTS 820 | 1 | TAS en option [D p884] ; modèle [E] |
| Liaison tablette | GDL 60 | 1 | [D p875] |
| Radioaltimètre | GRA 55 | 1 | option [D p884] ; modèle [E] |
| Foudre | WX 500 | 1 | option [D p884] ; modèle [E] |
| Satellite | GSR 56 | 1 | option SATCOM [D p802] ; modèle [E] |
| Instrument de secours | Mid-Continent MD302 + magnétomètre MD32 (aile gauche) | 1 | [D p861] |
| Enregistreur | LDR 1000 (micro sur la planche) | 1 | [D p874] |
| Collecte de données moteur | DCTU | 1 | [D p875] |
| Balise de détresse | ELT ARTEX 1000 | 1 | [D p873] |

Surfaces actives calculées [E] : écran 12 pouces 16:10 = 258 × 162 mm (10,18 × 6,36 po) ; GTC 5,8 pouces = 126 × 76 mm (4,97 × 2,98 po). Aucune cote officielle du cadre n'a été trouvée.

### 2.3 Pièces mobiles liées à l'avionique (à animer) : 97

| Où | Pièces | Nombre | Mouvement |
|---|---|---|---|
| Cadres des 3 écrans | 12 touches sous chaque écran | 36 | poussoir |
| GTC (chacun) | 3 touches | 6 | poussoir |
| GTC (chacun) | bouton haut double : grande bague, petit bouton | 4 | rotation ; petit bouton poussoir, appui long 2 s |
| GTC (chacun) | bouton bas | 2 | rotation et poussoir |
| Panneau AFCS | touches HDG, APR, NAV, BC, FD, BANK, AP, YD, AT, XFR, ALT, VS, VNV, FLC | 14 | poussoir |
| Panneau AFCS | boutons HDG, CRS1, ALT SEL, SPD, CRS2 | 5 | rotation et poussoir |
| Panneau AFCS | bague FMS / MAN autour de SPD | 1 | 2 positions |
| Panneau AFCS | molette DN / UP | 1 | rotation |
| Planche | BARO pilote et droite (« PUSH STD ») | 2 | rotation et poussoir |
| Planche | LVL | 1 | poussoir lumineux |
| Casquette | HomeSafe (rond, orange, « PRESS AND HOLD ») | 1 | poussoir lumineux |
| Planche | DISPLAY BACKUP gauche et droite (rouge) | 2 | poussoir lumineux |
| Planche, devant le pilote | MASTER WARNING rouge, MASTER CAUTION ambre | 2 | poussoirs lumineux |
| Planche | bouton du MD302 | 1 | rotation et poussoir |
| Planche | bouton DISPLAY de l'horamètre | 1 | poussoir lumineux |
| Volants (chacun) | AP/TRIM DISC, CWS, PTT, compensateur tangage-lacet, COM 2, IDENT, chronomètre, checklist (ou stormscope) | 16 | poussoirs, inverseur 4 directions |
| Manette | AT DISC, TO/GA | 2 | poussoirs |

Comptage [M] sur les listes p627, p631, p635, p639, p643, p647 et les photos. Il n'y a pas de MASTER WARNING côté droit : le manuel dit « devant le pilote » [D p620].
Fixes : 2 fentes de carte SD sur le bord droit de chaque écran (6), logo GARMIN en haut du cadre [M photo].
Le micro du LDR et la plaque d'immatriculation sont aussi au-dessus du panneau AFCS [D p631, p643].

Bouton TEST du panneau supérieur [D p618]. Un appui allume ou essaie :
panneau AFCS, MASTER WARNING/CAUTION, voyants DE ICE, ENGINE/FUEL, ECS, DUMP, MICRO/MASK, GND FEATHER, HomeSafe, LVL, DISPLAY BACKUP, vibreur de volant, voix « stall », détection incendie si posée ; en version récente aussi SEATS HTRS MASTER et CB LIGHT.

### 2.4 Écran pilote (PFD)

| Élément | Détail | Source |
|---|---|---|
| Bande de vitesse | Vitesse choisie en cyan au-dessus ; couleurs au 2.7 | [M photos p628, p640], [D p68] |
| Incidence | Petit cadran à arc, en bas à gauche de la bande de vitesse | [M photo] |
| Bande d'altitude et vario | Calage affiché dessous (hPa ou inHg) | [M photo] |
| Radioaltimètre | Boîte « RA » | [M photo] |
| HSI | Aiguille magenta (GPS), DTK, distance, relèvement | [M photo] |
| Barre du bas | TAS, GS, OAT, ISA, TMR, UTC | [M photo] |
| COM 1 | Boîte en haut | [M photo] |
| Mode partagé | Instruments sur une moitié, carte ou autre page sur l'autre | [M photo p636], [D p267] |

Touches du cadre des PFD, de gauche à droite [M, photos p636 et p648, lisibles] :
1 Map Range −, 2 Map Range +, 3 PFD Map Settings, 4 Traffic Map, 5 PFD Settings, 6 OBS, 7 Active NAV, 8 Sensors, 9 WX Radar Controls, 10 à 12 vides.
La page de base de Working Title met aussi Sensors en 8e position [M code].

### 2.5 Écran central (MFD) : disposition

| Zone | Contenu | Largeur | Source |
|---|---|---|---|
| Bande gauche | Radios, moteur, cabine, carburant, électricité, CAS, compensateurs, volets | 280 pixels sur 1280 (mesuré 21,8 %) | [M p632] = [D WT 280 × 800] |
| Barre du haut | FLT, DTK, TRK, ETE, BRG, DIS, MSA, ETA | reste | [M p632] |
| Milieu | Carte, avec encart « Active Flight Plan » | demi-page 495 × 748 | [M], [D WT] |
| Droite | Synoptique « Fuel and Powerplant » | demi-page 495 × 748 | [M], [D WT] |

Plan mesuré de la bande gauche. Repère : 280 × 800 pixels, zéro en haut à gauche. Précision ± 6 pixels [M, photo p632 redressée] :

| Bloc | x | y | Contenu |
|---|---|---|---|
| Radios | 0-280 | 0-55 | COM1 et COM2, active en vert, STBY en blanc |
| Onglets | 0-63, 63-131, 131-196 | 55-106 | TRQ %, NG %, ITT °C ; le paramètre prioritaire n'a que son nom, en grand |
| Hélice | 196-280 | 55-106 | PROP RPM, chiffres |
| Cadran unique | 0-196 | 106-280 | Arc, aiguille blanche, grande valeur, cartouche « ENGINE OFF » en vidéo inverse |
| Huile | 196-280 | 106-280 | Deux barres verticales : PSI et °C |
| Cabine | 0-140 | 280-494 | CABIN PRESS : ALT FT (0-15), RATE FPM (−2 à +2, ×1000), DIFF PSI, LFE FT : magenta = prise dans le plan de vol, cyan = saisie à la main, tirets magenta = pas encore de valeur, tirets ambres = donnée absente [G930 p37] ; c'est cohérent avec les photos (magenta) et la figure p831 (cyan) |
| Carburant | 140-280 | 280-494 | FUEL QTY USG, deux barres 0-150, valeurs, flèche cyan du réservoir choisi, GPH |
| Oxygène | 0-155 | 494-524 | OXY PSI (1780 sur la photo) |
| CAS | 0-157 | 524-800 | Titre CAS, rouges en haut, trait, ambres ; environ 17 pixels par ligne, soit environ 14 lignes [E] |
| Électricité | 157-280 | 494-635 | AMPS : batterie et génératrice (−15 et 0 sur la photo) ; VOLTS : batterie et barre essentielle (27,6 et 27,2) [D p339] |
| Compensateurs | 157-280 | 635-745 | ELEV (DN/UP), RUD, AIL, curseurs cyan |
| Volets | 157-280 | 745-800 | Aile en cyan, repères UP, TO, LDG |

La figure p831 montre le bloc cabine en grand : ALT 0-15 (rouge à 10), RATE, DIFF PSI 0-7 (rouge), LFE [D].
Image agrandie : `zoom_eis_632.png`. Au repos, moteur arrêté, la photo montre FUEL PRESS et PRESSU OFF (rouges), VACUUM LOW (ambre).

### 2.6 Indicateur moteur unique (SEI)

| Règle | Détail | Source |
|---|---|---|
| Principe | Un seul cadran à arc. TRQ, NG ou ITT est prioritaire. Les deux autres restent en chiffres | [D p750] |
| Priorité ITT | Moteur arrêté, démarrage, arrêt en cours | [D p750] |
| Priorité TRQ | Moteur en marche | [D p751] |
| Priorité NG ou ITT | Dès que l'un passe en ambre ou en rouge | [D p751] |
| Priorité NG | Brassage à la main (dry motoring) | [D p751] |
| Titre ambre | Noir sur cartouche jaune | [M p751-752] |
| Titre rouge | Blanc sur cartouche rouge, pointe en bas | [M p751-752] |
| Cartouches | « ENGINE OFF », « STARTING » ; minuterie du démarreur « 00:30 » | [D p752] |
| Prélèvement d'air | « P2.5 HI » si plus de 7 lb/min ; « P3 » si la prise P3 est ouverte (blanc) | [D p828] |
| Repères de couple | « I » blanc = croisière maximale, « I » vert = croisière recommandée, « T » blanc = longue distance, plus un repère de montée maximale | [D p769-772] |
| Arc vert du couple | Son bord haut suit le couple maximal envoyé par le FADEC (il rétrécit avec le séparateur) | [D p69, p771] |
| Forme | Rapport 1,302 (environ 280 × 215 pixels) | [M, dessin vectoriel p751] |
| Couleurs exactes | vert #32CD32, jaune #FFFF00, rouge #FF0000 | [M, dessin vectoriel] |

### 2.7 Limites et couleurs des jauges

| Paramètre | Vert | Jaune / ambre | Rouge | Échelle | Source |
|---|---|---|---|---|---|
| Couple TRQ % | 0 à maximum FADEC, < 103 | 103-118, moins de 20 s | > 118, ou > 103 depuis 20 s | 0-120 | [D p73-74] |
| Ng % | 90-104 | 104-104,3, moins de 20 s | > 104,3, ou > 104 depuis 20 s | 90-110 | [D p74-75] |
| ITT démarrage °C | ≤ 850 | 850-900 < 20 s ; 900-1 000 < 5 s | > 1 000, ou > 900 depuis 5 s, ou > 850 depuis 20 s | 200-1 200 | [D p72, p75-76] |
| ITT en marche °C | ≤ 850 | 850-900, moins de 20 s | > 900, ou > 850 depuis 20 s | 200-1 000 | [D p76-77] |
| Np tr/min (chiffres) | 1 905-1 955 ; blanc ailleurs | 2 030-2 100, moins de 20 s | ≥ 2 100, ou > 2 030 depuis 20 s | chiffres | [D p77] |
| Huile psi, en marche | 100-135 | 40-60 < 20 s ; 60-100 ; 135-175 < 20 s | < 40, > 175, ou durée dépassée | 0-180 | [D p78-79] |
| Huile °C | 15-104 | −40 à 15 ; 104-110 < 10 min | < −40, > 110, ou 10 min | −40 à 160 | [D p79-80] |
| Pression différentielle | | | 6,2 psi (trait rouge) | 0-7 | [D p68, p831] |

Ces valeurs sont celles d'après MOD70-0753-00C. Avant la modification : huile rouge à 60 psi, jaune 60-100, et couple encore vert 5 s au-dessus de 103 % [D p69-72].

Bande de vitesse [D p68] : rouge sous 65 kt ; trait blanc épais 65-81 ; blanc fin et vert fin 81-122 ; vert épais 122-266 ; rayures rouge/blanc au-dessus de 266 kt (VMO).
Vitesses [D p38] : VA 158, VFE 122 (LDG) et 178 (TO), VLO 178 sortie, 150 rentrée, VLE 178. Altitude maximale 31 000 ft [D p63].

### 2.8 Synoptiques

Page réelle vue sur les photos du 960 : **« Fuel and Powerplant »** [M p632, p644].

| Zone | Dessin | Données |
|---|---|---|
| Haut | Hélice et moteur vus de dessus, contour blanc | cartouches STARTER et IGNITION |
| Haut gauche | Cadre « Air intake » | vanne INERT SEP |
| Haut droite | Cadre « Bleed system » | vannes P3 et PRESSU |
| Bas | Cadre « Fuel system », deux réservoirs verts | AUX BP, FUEL SEL (cyan), quantités en USG |
| Bandeau bas | Tableau | Fuel Flow, Fuel Used, GW, Fuel REM |

Autres synoptiques :

| Page | Ce qu'on sait | Source |
|---|---|---|
| Électricité | Existe sur le 960 (page commerciale : « cellule, électricité, carburant »). Dessin connu seulement sur le 930 : génératrices STBY et MAIN, GPU, batterie, contacteurs, barres BUS 1-4, ESS BUS, BAT BUS avec voltmètres. Vert = relié, gris = coupé, étiquette rouge = barre morte, croix rouge = donnée invalide | [D commercial tbm.aero], [G930 p38-46] |
| Avion (portes, sondes, dégivrage) | Le manuel du 960 parle de la « page synoptique de l'avion » pour trouver une porte ouverte. Dessin connu sur le 930 (« General ») : vue de dessus, portes rouges si ouvertes, pitots, sonde de décrochage, hélice, pare-brise ; blanc = coupé, cyan = choisi, vert = en marche, ambre = panne | [D p158], [G930] |
| Pressurisation | Pas de synoptique propre trouvé : valeurs dans la bande gauche et réglage de la LFE sur le GTC | [D p830-831] |
| Dégivrage | Pas de page propre trouvée : état sur le panneau DE ICE et sur la page avion | [D p862-866], [G930] |
| Pneus | N'existe pas | [M] |

Accès sur le vrai avion : GTC, MFD Home > Aircraft Systems [D p830] ; sur le 930, 7 boutons : Fuel, Electrical Power, General, Landing Field Elev, Maintenance, Weight & Fuel, Lighting Config [G930].

### 2.9 Contrôleurs tactiles (GTC)

| Élément | Détail | Source |
|---|---|---|
| Forme | Écran à l'horizontale ; à droite, bouton double en haut, 3 touches, bouton simple en bas | [M photos p632, p644] |
| Bande d'étiquettes | Bord droit de l'écran : rôle de chaque bouton, et modes PFD, MFD, NAV/COM avec un triangle vert sur le mode actif | [M] |
| Usage courant sur la photo | GTC gauche en NAV/COM, GTC droit en MFD | [M] |
| Accueil MFD | Map Selection, Traffic, Weather, TAWS ; Flight Plan Information, Flight Plan, PROC, Charts ; Aircraft Systems, Checklist, Services, Utilities ; PERF, Waypoint Info, Nearest | [M] |
| Barre latérale MFD | MFD, Full/Half, Presets, choix du volet | [M] |
| Accueil NAV/COM | XPDR IDENT, STBY et code, Pilot Isolate, Pilot Mute 1, Audio & Radios, Intercom, COM1, MIC, MON, COM2, clavier, Find, BKSP, Play, XFER | [M] |
| Boutons en mode MFD | haut : choix du volet (appui = Pane Control) ; bas : échelle (appui = Pan) | [M] |
| Boutons en mode NAV/COM | haut : fréquence COM1 (appui = 1-2, appui long = échange) ; bas : volume (appui = squelch) | [M] |

Pages et fonctions citées par le manuel du 960 :

| Page | Rôle | Source |
|---|---|---|
| Aircraft Systems > Engine Crank | Brassage du moteur | [D p337, p758] |
| Aircraft Systems > Pressu, mode LFE Manual | Altitude du terrain à la main | [D p830] ; autre chemin p345 |
| Réglages avionique, bouton Stability & Protection | Coupe ESP et les protections de l'automanette | [D p766] |
| Fenêtre des messages | « EPS – Service required » par exemple | [D p792] |
| GPS STATUS | État des deux GPS | [D p55] |
| Radar : SCALE, TILT, BEARING, SECTOR SCAN, GAIN, STAB | Commandes du radar | [D p872] |
| Masse, plein, plan de vol, LFE | Saisies avant le vol | [D p345] |
| Langue de HomeSafe | Réglage avant le vol | [D p327] |
| Checklists électroniques | Validation par la touche du volant (version récente) | [D p639, p647] |

### 2.10 Pilote automatique et automanette

Pilote automatique GFC 700, limites [D p51] :

| Règle | Valeur |
|---|---|
| AP et YD | coupés au décollage et à l'atterrissage |
| Hauteur minimale d'engagement | 1 000 ft en montée et croisière ; 200 ft en approche |
| Descente sous 2 000 ft sol | pas plus de 2 000 ft/min avec l'AP |

Automanette, règles [D p51, p766-775] :

| Sujet | Règle |
|---|---|
| Interdits | roulage, atterrissage, poser-décoller ; pas sous 1 000 ft si décollage sans AT ; pas avec XFR à droite |
| Approche | SPD sur MAN ; débrayer avant 200 ft |
| Protection moteur | ITT gardée ≤ 840 °C en vol ; coupée pendant le démarrage |
| Protection de vitesse | ajoute ou réduit la puissance ; seuils selon volets et train (valeurs non publiées) |
| Active même débrayée | l'AT s'engage seule en mode PROT ; inhibée sous 400 ft |
| Décollage | AT pressée sur la piste = TO armé (blanc) ; couple à la main au-dessus d'environ 75 % = TO actif (vert), couple maximal |
| Dépassement bref | le couple peut passer 100 % quelques secondes |
| Coupure normale | touche AT, AT DISC, ou AP/TRIM DISC : clignote environ 5 s et voix « Autothrottle » |
| Coupure anormale | effort sur la manette, disjoncteur AP SERVOS, capture du plan de descente en mode FMS : clignote et parle jusqu'à acquittement |
| Séparateur sorti | croisière forcée sur MXCR, arc vert réduit |
| Remise de gaz | TO/GA : AT passe en TO et le directeur en GA ; AT débrayée = seulement GA |

Correspondance des modes [D p775] :

| Mode vertical | AT en MAN | AT en FMS |
|---|---|---|
| PIT, VS, GS, GP, PATH, directeur coupé | SPD xxxkt | SPD xxxkt |
| ALT, ALTS, ALTV, LVL | SPD xxxkt | RCR, MXCR ou LRCR |
| FLC en montée | CLIMB | CLIMB |
| FLC en descente | DESC (environ 18 % en altitude, 0 % en bas) | DESC |
| TO, GA | TO | TO |

Libellés du bandeau d'état [G930 p155-158, à confirmer sur le 960] : latéral ROL, HDG, FMS, VOR, LOC, VAPP, BC, TO, GA, LVL ; vertical PIT, ALT, ALTS, ALTV, VS, FLC, V PATH, GP, GS. BANK n'affiche rien dans le bandeau : la plage permise passe en vert sur l'échelle de roulis.
Alertes d'état du pilote automatique [G930 p200-201] : AIL, ELE, RUD avec une flèche (effort continu d'un servo), PTRM et YTRM (compensateur en panne), YAW, ROLL, PTCH, AFCS (pannes), PFT (essai avant vol, puis son de fin).

Exemples du manuel [D p772] : FL280, MXCR, 98 %, environ 210 kt ; 5 000 ft, LRCR, contrainte 250 kt, 41 %, environ 180 kt ; 3 000 ft, contrainte 120 kt, environ 28 %.

### 2.11 e-copilot : ESP, USP, LVL, EDM

| Fonction | Ce que dit le manuel du 960 | Ce qui manque |
|---|---|---|
| ESP (protection, AP coupé) | Tangage, roulis, grande vitesse, incidence. Coupable par le GTC (ESP OFF blanc). Pannes : ESP FAIL, ESP DEGRADED IAS, ESP DEGRADED AOA [D p252-254, p766] | Seuils. Presse sur le 930 : roulis 45°, tangage +20 / −22°, et passage en mode LVL après 10 s d'action sur 20 s [E presse 2016] |
| USP (basse vitesse, AP engagé) | USP ACTIVE : ne pas débrayer l'AP ; l'alarme de décrochage peut sonner [D p164] | Seuils. Presse sur le 930 : environ 88 kt lisse, 74 kt volets LDG [E] |
| LVL | Poussoir dédié. Le mode peut aussi s'engager seul ; après 2 min, il lance HomeSafe [D p882] | |
| EDM | 45 s après CABIN ALTITUDE et USE OXYGEN MASK : changement de cap de 90° à gauche, descente vers 15 000 ft, l'AT s'engage seule et réduit ; deux appuis sur AP/TRIM DISC pour annuler ; à 15 000 ft, HOMESAFE RQST [D p155] | Vitesse de descente. Sur le 930 [G930 p185] : AP engagé, altitude-pression > 15 000 ft et cabine trop haute ; FLC à 255 KIAS, HDG 90° à gauche, cible 15 000 ft, manette réduite à la main ; sortie par la touche AP |

### 2.12 HomeSafe (Autoland)

| Étape | Détail | Source |
|---|---|---|
| Déclenchement | Bouton orange ; LVL actif depuis 2 min ; EDM arrivé à 15 000 ft | [D p882] |
| Délai | 15 s avec HOMESAFE RQST ; LVL si l'AP était coupé | [D p882] |
| Appui sur le bouton | 2 s maintenus (TBM 940) | [E presse] |
| Actions | Films d'information sur le MFD, transpondeur 7700, message radio, choix du terrain et du chemin, approche RNAV, volets et train, atterrissage, arrêt, moteur coupé | [D p882] |
| Écrans | Moteur et CAS cachés | [D p883] |
| Arrêt par le pilote | Deux appuis sur AP/TRIM DISC, ou touche AP | [D p883] |
| Après arrêt | Plan de vol perdu ; MFD revient en 1 min au plus ; ACFT CONF MISM si volets ou train ne suivent pas les leviers | [D p169, p883-884] |
| Radio | Message sur la dernière fréquence et 121,5, puis sur la tour à moins de 12 NM ; après l'atterrissage toutes les 90 s | [D FAA NOTC1667, général Garmin] |
| Profil vu sur 940 | Virages d'attente, 180 kt, volets et train à 120 kt, 95 kt en courte finale, réduction à 35 ft radioaltimètre, freinage automatique | [E presse] |
| Disjoncteur | HOME SAFE sur BUS 1 | [D p801] |

### 2.13 Alarmes sonores

| Condition | Voix ou son | Source |
|---|---|---|
| Train rentré, ralenti ou volets sortis, plus de 800 ft sol | « Landing gear » deux fois ; MASTER CAUTION la coupe | [D p621-622] |
| Même cas, moins de 800 ft sol | « Check gear » deux fois | [D p621] |
| Décrochage | « Stall » deux fois et vibreur ; au plus tard 5 kt avant le décrochage | [D p621, p868] |
| Décrochage et train rentré | « Stall / Landing gear » | [D p621] |
| IAS > 269 ± 3 kt | « Overspeed » deux fois | [D p621] |
| AP coupé | carillon AP | [D p621] |
| AT débrayée | « Autothrottle » | [D p621, p768] |
| Altitude cabine > 10 000 ft | « Use oxygen mask » deux fois, répété trois fois | [D p154, p840] |
| Message rouge | carillon répété | [D p622] |
| Message ambre | un carillon | [D p622] |
| Terrain, trafic, minimums, altitude | voix Garmin communes | [D p622 renvoie au guide Garmin] |

Voix en plus sur le 930 [G930 p205-206] : « Airspeed » (vitesse trop basse, peut s'entendre à l'arrondi), « Engaging Autopilot » (l'ESP engage l'AP), « Vertical track » (1 min avant la descente), « Minimums, minimums », « Traffic, Traffic » avec position, hauteur et distance, « TAS System Test OK / Failed », « ATC Message », « Incoming Call ».
Le PIM du 960 ne cite pas de voix pour l'ESP ou l'USP. Le train a aussi deux signaux de contrôle : CHECK DOWN (voyants verts à 16 Hz) et LIGHT TEST (tous les voyants à 1 Hz) [D p723].

