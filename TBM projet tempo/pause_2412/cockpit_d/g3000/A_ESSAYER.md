# À essayer à la souris : écrans du TBM 960

Avion sur la piste, moteur tournant. Les codes entre parenthèses sont ceux des pièces dans `comportements/commandes.json`. Mon enregistreur (`essai/suivi_jeu.mjs`) note seul les pages ouvertes, les alarmes et les erreurs, avec l'heure : il suffit de faire les gestes dans l'ordre.

## Déjà vu dans la copie n° 2, le 24/12

Gestes faits par le coordinateur entre 23 h 23 et 23 h 36, sans aucune erreur sur les écrans.

| Ce qui est prouvé | Quand |
|---|---|
| Les cinq écrans, l'instrument de secours et la page du compteur d'heures sont chargés ; la bande moteur donne des valeurs justes | 23 h 18 |
| Écran tactile gauche : MFW Home, Aircraft Systems, Display Status | 23 h 24 |
| Les quatre synoptiques, dont celui du moteur, affiché dès le départ | 23 h 18 à 23 h 24 |
| Liste de contrôle ouverte depuis l'écran tactile droit | 23 h 24 |
| PARK BRAKE, AUX BP ON, AUTO SEL et MAIN GEN s'allument et s'éteignent avec les commandes ; le carillon rouge s'arrête en pressant WARNING | 23 h 22 à 23 h 30 |
| Disjoncteur MFD (DIS_059) tiré : écran central éteint, l'écran droit se partage. Renfoncé : l'écran central revient avec ses deux pages d'avant | 23 h 36 à 23 h 39 |

## Reste à faire dans la copie n° 3

| N° | Geste | Où | Ce qu'on doit voir |
|---|---|---|---|
| 1 | Rien, regarder dès « Ready to fly » | Écrans pilote | Pas d'« AP » en haut. Une note de débrayage peut sonner une fois. L'aiguille de route suit **FMS** (magenta) |
| 2 | Attendre 30 s, moteur tournant | Bande moteur, sous CAS | Aucune alarme pendant 25 s, puis seulement celles qui sont vraies. Pas de **LOW VOLTAGE** ; tension **B** à 28,0 |
| 3 | **GENERATOR** (SUP_013) sur OFF, puis sur MAIN | Plafond | MAIN GEN, puis LOW VOLTAGE et tension B sous 26 V. Tout revient sur MAIN |
| 4 | Touche **AP** (CEN_012), deux fois | Panneau du pilote automatique | « AP » vert, puis jaune clignotant cinq secondes, avec la note de débrayage |
| 5 | Touche **BANK** (CEN_019) | Même panneau | Le voyant s'allume ; l'arc d'inclinaison réduite paraît sur l'écran pilote |
| 6 | Touche en face de **MFD**, à droite de l'écran, puis **Checklist** ; cocher deux lignes | Écran tactile **droit** | Les lignes cochées passent au vert et le curseur avance |
| 7 | Poussoir **DISPLAY** (GAU_014) | Compteur d'heures, planche gauche | Six chiffres à sept segments pendant dix secondes, puis l'afficheur redevient gris |
| 8 | Poussoir **DISPLAY BACKUP** (GAU_001), deux fois | Près de l'écran pilote gauche | La bande moteur et les messages passent au bord gauche de l'écran pilote, puis tout revient comme avant |
| 9 | **Frein de parc** par son bouton (GAU_033), serré puis desserré | Planche gauche | Message rouge PARK BRAKE et carillon répété ; WARNING (GAU_005) arrête le carillon ; desserré, le message part |
| 10 | Molette de l'instrument de secours (GAU_008) | Sous l'instrument | Un cran = 1 hPa ou 0,01 pouce |

**Pour finir** : MFD, Aircraft Systems, **Display Status**. Les six lignes doivent être vertes, avec la même version et zéro défaut.

## Si quelque chose manque

| Ce qu'on voit | Ce que ça veut dire |
|---|---|
| Pas de bande moteur, écran tactile gauche noir | Le jeu lit encore un ancien `panel.xml` : il ne le relit qu'à son lancement |
| Messages sans carillon | Les 47 sons manquent dans le `sound.xml` du préréglage |
| Croix rouge sur une mesure | Normal si le disjoncteur correspondant est tiré |

## Pas dans cette séance

Protections de vol, vitesses V, annonces d'altitude et TAWS : il faut être en l'air.
