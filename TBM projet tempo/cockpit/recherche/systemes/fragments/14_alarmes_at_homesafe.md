### 2.13 Alarmes

**Schéma en mots** [D 102, 103, 620-622]
- Les messages viennent de tous les systèmes et s'affichent dans la fenêtre CAS du G3000.
- MASTER WARNING et MASTER CAUTION, devant le pilote, s'allument avec le premier message de leur couleur.
- Les voix et les carillons sortent du haut-parleur de plafond et des casques.

**Règle des couleurs** [D 102, 103, 622]

| Couleur | Action demandée | Voyant | Son |
|---|---|---|---|
| Rouge | tout de suite | MASTER WARNING, rouge clignotant | carillon répété |
| Ambre | dès que possible | MASTER CAUTION, ambre fixe | un carillon |
| Blanc | aucune | — | — |

Un appui sur le voyant l'éteint et l'arme pour la panne suivante. Le message reste tant que la cause dure [D 103]. L'appui sur MASTER CAUTION coupe aussi « Landing gear » [D 727].

**Alarmes sonores**

{{SONS}}

**Voyants du poste**

{{VOYANTS}}

**Bouton TEST** (panneau supérieur, à gauche) [D 618]. Il essaie : rétroéclairage du panneau du pilote automatique, MASTER WARNING et CAUTION, leds DE ICE, ENGINE/FUEL et ECS, DUMP, MICRO/MASK, GND FEATHER, bouton HomeSafe, vibreur de manche, voix de décrochage, DISPLAY BACKUP, LVL, détection de feu si installée. Après MOD70-0800 : aussi SEATS HTRS et CB LIGHT.

**Messages du système d'alarme**

{{CAS:alarmes}}

**Messages d'avionique et de pilote automatique**

{{CAS:avionique}}

**Pannes et gestes**

{{PANNES:avionique}}

**Origine.** Fenêtre CAS et voix : famille G3000, donc 930, 940 et 960 [E]. Liste des messages : celle du 960 seulement. Ne pas reprendre une liste de 930 ou 940 : elle n'a pas les messages FADEC.

{{CLASSE:alarmes}}

### 2.14 Sièges chauffants et hublots obscurcissables

- **Sièges** [D 665-675] : un interrupteur général SEATS HTRS MASTER, puis un interrupteur HI / OFF / LOW par siège, au poste et en cabine. HI vers la droite, LOW vers la gauche. Chaleur sensible après 3 min en HI. Capteurs contre la surchauffe. **Marche seulement sur groupe de parc ou génératrice principale**, pas sur ST-BY.
- **Hublots**, si installés [D 664] : teinte de 0 à 50 %, réglée au bas de chaque hublot. La touche CABIN règle tous les hublots pendant quelques secondes. BUS 4, disjoncteur DIM WINDOWS. **Sans courant, ils sont teintés à 50 %.** Un avion froid a donc des hublots à demi teintés.

**Origine.** Hublots et nouveaux sièges : annoncés avec le 960 [W AOPA 2022].

{{CLASSE:sieges}}

### 2.15 Automanette et protections

**Schéma en mots** [D 748, 766-775]
- Un servomoteur Garmin dans le pupitre pousse la manette par des engrenages. **La manette bouge donc à l'écran.** Le FADEC lit sa position : l'automanette ne parle pas au moteur directement.
- Deux jeux de protections : celles de l'automanette (AT) et celles des commandes (ESP). Une troisième, USP, agit pilote automatique en marche.
- Commandes : touche AT, bouton SPD (MAN / FMS), TO/GA et AT DISC sur la manette, AP/TRIM DISC au volant.

**États et modes** [D 768-775]

| Mode vertical | AT, source MAN | AT, source FMS |
|---|---|---|
| PIT, VS, GS, GP, PATH, ou sans directeur | SPD (vitesse choisie) | SPD |
| ALT, ALTS, ALTV, LVL | SPD | RCR, MXCR ou LRCR |
| FLC en montée | CLIMB | CLIMB |
| FLC en descente | DESC : 18 % de couple en haut, 0 % en bas | DESC |
| TO, GA | TO : couple maximal disponible | TO |
| Protection | PROT, jusqu'à la fin de la cause | PROT |

**Automatismes**
- Décollage : touche AT pour armer, manette au-dessus de 75 % de couple environ, puis AT prend la main [D 768].
- Protections en marche par défaut, coupées sous 400 ft du sol et pendant le démarrage. Elles agissent même AT débrayée [D 766, 768].
- ITT ramenée sous 840 °C en vol [D 766]. Puissance augmentée en sous-vitesse, réduite en survitesse [D 767].
- Séparateur sorti : seule MXCR reste possible [D 771].
- GS ou GP capté en mode FMS : AT se débraye [D 768, 773].
- Index sur le cadran de couple : montée maximale ; MXCR « I » blanc ; RCR « I » vert ; LRCR « T » blanc [D 769-772].

**Débrayage** [D 767, 768]

| Sorte | Gestes | Effet |
|---|---|---|
| Normal | touche AT, AT DISC, AP/TRIM DISC | annonce clignotante 5 s environ, « Autothrottle » |
| Non normal | manette forcée à la main, disjoncteur AP SERVOS, capture GS/GP en FMS | annonce et voix jusqu'à l'acquittement |

**Limites** [D 51, 774] : pas au roulage ; pas sous 1 000 ft si décollage sans AT ; débrayée avant 200 ft en approche ; débrayer si la vitesse n'est pas tenue à ± 5 kt ; approche en MAN. Pilote automatique : jamais au décollage ni à l'atterrissage, 1 000 ft en montée, 200 ft en approche.

**Exemples à retrouver** [D 772, 773]

| Cas | Couple | Vitesse |
|---|---|---|
| FL280, MXCR | 98 % | ≈ 210 KIAS |
| 5 000 ft, LRCR, contrainte 250 kt | 41 % | ≈ 180 KIAS |
| 3 000 ft, contrainte 120 kt | ≈ 28 % | 120 KIAS |

**Messages**

{{CAS:protections}}

**Pannes et gestes**

{{PANNES:automanette et protections}}

**Origine.** L'automanette est arrivée avec le TBM 940 en 2019 [W Daher 2019]. Sur le 960, la manette commande un FADEC : les gains et les index sont propres au 960 [E].

**Inconnu.** Seuils exacts de l'ESP et de l'USP : dans le guide Garmin, pas dans le manuel.

{{CLASSE:at}}

### 2.16 Descente d'urgence (EDM) et HomeSafe

**EDM** [D 155]
1. Altitude cabine au-dessus de 10 000 ft : CABIN ALTITUDE et USE OXYGEN MASK.
2. 45 s plus tard, sans action : virage de 90° à gauche et descente vers 15 000 ft. AT s'engage et réduit.
3. À 15 000 ft : HOMESAFE RQST pendant 15 s, puis HomeSafe.
4. Annulation : AP/TRIM DISC deux fois.

**HomeSafe, mise en marche** [D 882] : bouton sur le dessus du tableau ; mode LVL actif depuis 2 min ; EDM arrivé à 15 000 ft.

**HomeSafe, suite** [D 882] : HOMESAFE RQST 15 s (LVL si le pilote automatique était coupé) → vidéos pour les passagers sur le MFD → transpondeur 7700 → messages au contrôle → choix du terrain et de la route → approche RNAV → volets et train → atterrissage et arrêt → coupure du moteur.

**À savoir pour le poste** [D 169, 170, 883, 884]
- Le train et les volets sortent, **les leviers ne bougent pas**. Si on annule après, ACFT CONF MISM : remettre les leviers en accord.
- Paramètres moteur et messages CAS absents des écrans pendant HomeSafe. Retour du MFD : une minute au plus ; DISPLAY BACKUP en attendant.
- Plan de vol perdu.
- Freinage par un servomoteur : HS ABN BRAKES [D 733].
- Annulation : AP/TRIM DISC deux fois, ou touche AP une fois la prise de contrôle faite.
- Disjoncteur HOME SAFE sur BUS 1. Visite de maintenance obligatoire après un atterrissage HomeSafe [D 52].

{{TEMPS:homesafe}}

**Messages**

{{CAS:HomeSafe}}

**Pannes et gestes**

{{PANNES:HomeSafe}}

**Origine.** HomeSafe est de série sur le TBM 940 en 2020, avec 27 avions de 2019 équipables [W AOPA 2020]. Il demande le G3000. Le 910 (G1000 NXi) ne l'a pas. Pour l'EDM, la presse donne 11 500 ft de cabine sur le 940 de 2019 [W AOPA octobre 2019] : ne pas le reprendre, le manuel du 960 dit 45 s après 10 000 ft.

**Inconnu.** Rien ne dit que le G3000 de MSFS 2024 sait le faire. Recherche faite dans la documentation SDK enregistrée : aucune mention.

{{CLASSE:homesafe}}

### 2.17 Feu et fumée

Pas de détection de feu de série : le manuel dit « si installée » [D 618]. Le pilote voit ou sent. Un extincteur est sur la paroi droite du poste [D 869].

{{PANNES:feu et fumée}}

**La révision temporaire TR30 de juillet 2023** [D 940-944] donne une autre version de « feu ou fumée en vol ». Elle est plus récente que les pages 133-134 :
1. Masques et lunettes, 100 %, EMERGENCY. PASSENGER OXYGEN DEPLOY.
2. BLEED OFF/RST, FAN OFF, MAYDAY, 7700, descente à vitesse maximale.
3. Sous 0,5 psi : DUMP, EMERGENCY RAM AIR tiré. Si la fumée augmente : RAM AIR repoussé, extincteur.
4. Si elle dure : GENERATOR OFF, DISPLAY BACKUP gauche, ESS BUS TIE EMER.
5. Si elle dure encore : levier de coupure baissé, vol au MD302.

La page 942 donne la liste de ce qui ne marche plus en EMER. **C'est un excellent essai pour notre réseau électrique** : seul le PFD 1 reste ; pilote automatique, automanette, détection et dégivrage, commandes de train et de volets, séquenceur de réservoir et pompe électrique sont coupés.

### 2.18 Portes, balise, enregistreurs

- **Porte de cabine** : ouverture vers le haut, deux vérins à gaz, moteur pour descendre. Escalier à deux ressorts. DOOR tant que les verrous ne sont pas en place [D 655, 656]. Moteur sur BATT BUS [D 806].
- **Porte pilote**, si installée ; soute avant (CARGO DOOR) ; trappe de prise de parc (GPU DOOR) [D 658, 659, 798].
- **Balise ARTEX 1000** : ON, ou ARM/OFF avec départ automatique au choc. Rouge pendant l'émission. Remise à zéro : ON 1 s, puis ARM/OFF [D 873, 874].
- **Enregistreur LDR** : démarre au levier de coupure levé, garde le son 10 min après qu'il est baissé [D 874].
- **DCTU** : enregistre le moteur, envoie les données après l'arrêt. Coupé après 60 min [D 875, 876].

{{CAS:portes}}

{{PANNES:portes}}

### 2.19 Fonctions propres au simulateur

Pas dans le manuel : ce sont elles qui font la différence entre un bel avion et un avion « study level ».

- **Pannes, usure, état gardé.** Chapitres 5.4, 5.5 et 6.3.
- **Listes de vérification et visite avant vol.** Textes : chapitre 4 et sections 3, 3A et 4 du manuel.

{{CLASSE:pannes}}

{{CLASSE:listes}}
