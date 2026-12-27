# Variables partagées : systèmes du TBM 960 et tablette Raystudio

Version 3, 24/12/2026 au soir (ajouts en fin de fichier). Une seule liste pour trois morceaux : le code des systèmes (XML du modèle), la tablette 3D, l'écran de la tablette.
Préfixe commun : `L:1:TBM960_` (variables propres à cet avion, format MSFS 2024). Dans l'écran, le préfixe est une constante unique, `PRE`, à changer à un seul endroit si le jeu refuse `L:1:` depuis une page.
Unité : `number` partout. P = gardée d'un vol à l'autre (`[LocalVars_EX1]` de systems.cfg).

Règle : **une variable n'a qu'un seul auteur**. SYS = code des systèmes, TAB = écran de la tablette, MOD = clics sur le modèle 3D.

## A. Tablette
| Nom | Auteur | Sens |
|---|---|---|
| `TAB_VISIBLE` P | TAB, MOD | demande : 1 = sur la vitre, 0 = rangée dans le logement de la planche. Défaut 1 |
| `TAB_POS` | MOD | mouvement, 0 = rangée à 100 = sur la vitre |
| `TAB_ALLUMEE` P | TAB, MOD | 1 = écran allumé. Défaut 1 |
| `TAB_LUM` P | TAB | luminosité, 10 à 100. Défaut 70 |
| `TAB_PAGE` | TAB | numéro de la page affichée |

## B. FADEC (EPECS)
| Nom | Auteur | Sens |
|---|---|---|
| `FADEC_ETAT` | SYS | 0 hors tension · 1 autotest · 2 prêt, moteur arrêté · 3 démarrage · 4 moteur en marche · 5 démarrage interrompu, ventilation sèche · 6 arrêt · 7 ventilation manuelle |
| `FADEC_VOIE` P | SYS | voie aux commandes : 1 = A, 2 = B (change à chaque démarrage) |
| `FADEC_CAUSE` | SYS | dernière interruption : 0 aucune · 1 pas d'allumage en 13 s · 2 Ng n'augmente plus · 3 ITT au-dessus de 945 °C · 4 arrêt demandé par le pilote · 5 démarreur au-delà de 80 s |
| `DEM_T` | SYS | secondes depuis le début de la séquence de démarrage |
| `DEM_NB` | SYS | séquences de démarrage faites de suite (0 à 4) |
| `DEM_ATTENTE` | SYS | secondes à attendre avant la prochaine : 60 après la 1re, 300 après la 2e, 1800 après la 3e |
| `VENTIL_T` | SYS | secondes de ventilation sèche restantes (30 après une interruption) |
| `PROT_NG` `PROT_TRQ` `PROT_NP` `PROT_PAS` | SYS | 1 = cette protection agit en ce moment |
| `ITT_C` `NG_PCT` `TRQ_PCT` `NP_TR` | SYS | valeurs du FADEC, usure comprise : °C, %, %, tr/min. **Les écrans affichent celles-ci** |
| `DEBIT_GPH` | SYS | débit de carburant du vrai avion, gal/h : 147 lb/h au ralenti au sol, droites du manuel ailleurs. **Les écrans affichent celui-ci** ; la différence avec le jeu est prise dans les réservoirs |
| `HUILE_PSI` `HUILE_C` | SYS | pression et température d'huile, usure et niveau compris |
| `ITT_T850` `ITT_T900` `NG_T104` `TRQ_T103` `NP_T2030` | SYS | secondes passées d'affilée au-dessus de la limite |

## C. Messages (0 = éteint, 1 = blanc, 2 = ambre, 3 = rouge)
`CAS_ITT` `CAS_NG` `CAS_PROP` `CAS_HUILE_P` `CAS_HUILE_T` `CAS_EXCEED` `CAS_ENGPROT` `CAS_ABORT` `CAS_FEATHER_MISM` `CAS_FEATHER_SEC` `CAS_NP2000` `CAS_FADEC` `CAS_CHIP` `CAS_FILTRE` : auteur SYS.

## D. Dépassements enregistrés (P, auteur SYS)
`DEP_NB`, puis valeur la plus forte et secondes cumulées : `DEP_TRQ_MAX` `DEP_TRQ_S` `DEP_NG_MAX` `DEP_NG_S` `DEP_ITT_MAX` `DEP_ITT_S` `DEP_NP_MAX` `DEP_NP_S` `DEP_VMO_MAX` `DEP_VMO_S`.
Seulement au-delà de ce que le manuel tolère : une pointe courte et permise (couple jusqu'à 118 % pendant 20 s, ITT de démarrage jusqu'à 1 000 °C pendant 5 s…) n'est pas notée. Les secondes comptées sont celles passées au-delà de la tolérance.

## E. Usure et entretien (P, auteur SYS)
| Nom | Sens |
|---|---|
| `U_ACTIF` (auteur TAB) | 1 = usure active. Défaut 1 |
| `U_VITESSE` (auteur TAB) | 1 = vraie durée, 5, 20 ou 100 = accélérée. Défaut 1 |
| `U_H_CELL` `U_H_MOT` `U_DEPARTS` `U_ATTER` `U_DURS` | heures de vol, heures moteur, démarrages, atterrissages, atterrissages durs |
| `U_HUILE` | quarts d'huile manquants sous MAX HOT : 0 = plein, 6 = plus rien d'utilisable |
| `U_PNEU_N` `U_PNEU_G` `U_PNEU_D` | usure des pneus, 0 à 100 % |
| `U_FREIN_G` `U_FREIN_D` | usure des garnitures, 0 à 100 % |
| `U_BATT` `U_DEMAR` `U_BOUGIES` `U_FILTRE` `U_HYDRAU` | batterie, démarreur-génératrice, bougies, filtre à carburant, circuit hydraulique : 0 à 100 % |
| `U_COMPR` `U_CHAUD` `U_HELICE` | encrassement du compresseur, partie chaude, bord d'attaque des pales : 0 à 100 % |
| `FREIN_G_C` `FREIN_D_C` | température des freins, °C (pas gardée) |
| `ENTRETIEN_ORDRE` (auteur TAB) | travail demandé, voir la liste ; SYS le remet à 0 quand il l'a traité |
| `ENTRETIEN_REPONSE` | n = travail n fait ; -1 refusé : avion en vol ou en mouvement ; -2 refusé : moteur en marche. TAB la remet à 0 après l'avoir affichée |

Travaux : 1 plein d'huile · 2 pneus · 3 garnitures de frein · 4 batterie · 5 démarreur-génératrice · 6 bougies · 7 filtre à carburant · 8 circuit hydraulique (visite des 100 h) · 9 lavage du compresseur · 10 visite de la partie chaude · 11 bords d'attaque des pales · 12 effacer les dépassements après visite · 13 avion remis à neuf (tout, sauf les heures et les cycles) · 99 tout remettre à zéro, heures comprises.

## F. Vibrations (auteur SYS)
| Nom | Sens |
|---|---|
| `VIB_NIV` | niveau total ressenti dans le poste, 0 à 100 |
| `VIB_HELICE` | part à une fois le régime de l'hélice (balourd, usure, givre), 0 à 100 |
| `VIB_PALES` | part à cinq fois le régime (passage des pales) |
| `VIB_RESON` | part de la résonance, quand le régime traverse la fréquence propre du montage moteur |
| `VIB_DECRO` | tremblement de décrochage |
| `VIB_SOL` | roulage |
| `VIB_HZ` | fréquence principale, Hz |

## G. Efforts aux commandes (auteur SYS), en livres au volant ou au palonnier
`EFFORT_PROF` `EFFORT_GAUCH` `EFFORT_DIR`.

## H. Déjà dans l'avion, à réutiliser tel quel
Portes, coffre, issue : points interactifs 0 à 4 de flight_model.cfg. Cales, groupe de parc, capot : voir les fichiers `avion/projet/model/TBM960_CALES_ZONES.xml`, `TBM960_GROUPE_PARC.xml`, `TBM960_CAPOT.xml`. Écrans du poste : `avion/projet/paquet/PackageSources/Copys/rays-aircraft-tbm960-nez/Ecran/TBM960_Ecran.js`.

## I. Ajouts de la version 2
| Nom | Auteur | Sens |
|---|---|---|
| `TRQ_DISPO` | SYS | couple disponible dans l'air du moment, % : haut de l'arc vert de la jauge, limite tenue par le FADEC |
| `ABANDON_DEMANDE` | MOD, TAB | 1 = interrompre le démarrage en cours ; SYS le remet à 0 |
| `VENTIL_MANUELLE` | MOD, TAB | 1 = ventilation manuelle de 30 s (ENGINE MODE sur OFF, puis STARTER) ; SYS le remet à 0 |
| `VIB_X` `VIB_Y` | SYS | mouvement de la planche de bord, en millimètres |
| `TAB_UNITES` P | TAB | somme de 1 = kg, 2 = litres, 4 = mètres ; 0 = unités du manuel |
| `SIMBRIEF_ID` P | TAB | identifiant SimBrief de l'utilisateur, 0 = aucun |
| `SYS_*` | SYS | variables internes, à ne pas lire. `SYS_T1` > 0 = les systèmes tournent |

`CAS_NP2000` et `CAS_FADEC` : réservés, aucun code ne les écrit encore (toujours 0).

## J. Ajouts de la version 3 (relecture de la 0.7.0)
| Nom | Auteur | Sens |
|---|---|---|
| `CAS_FILTRE` | SYS | filtre à carburant : 2 = ambre dès 85 % d'usure, 3 = rouge à 100 %, le carburant passe alors par la dérivation ; la puissance n'est plus limitée |
| `ALARME_TRAIN` | MOD | 1 = train non sorti alors que la manette est réduite ou les volets sortis : voyant WARNING et trois notes dans la cabine |
| `FUEL_H` `TRAIN_H` | MOD | horloges internes du poste, en temps simulé ; à ne pas lire |
