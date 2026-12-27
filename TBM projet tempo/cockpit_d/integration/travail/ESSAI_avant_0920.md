# Essai en jeu de la copie 4 : une seule feuille, dans l'ordre

Préparée le 25/12 à 9 h 10, **avant** la pose de la copie 4 : les places des pièces viennent de la copie 3 bis. Si la coque déplace une pièce, je corrige les poses avec la copie. Sources : `comportements/LISEZMOI.md` ch. 5, `comportements/eclairage.md` ch. 6, `g3000/A_ESSAYER.md`.

**Caméra** : écrire la ligne dans `enregistreur/camera.txt`, suivie par `Camera.exe suit camera.txt`. `vue …` prend une vue de l'avion, `pose …` place l'œil et le point visé en mètres (x vers la gauche). Cadrage des pièces à toucher vérifié par calcul ; je n'ai pas vérifié qu'aucune pièce ne passe devant. Pour cliquer : `jeu/vise_cockpit.py`.
**Volant qui gêne** : clic sur la colonne, il s'efface. Il s'efface aussi tout seul si la vue est choisie par le jeu : `choix 2 0` (écran pilote) et `choix 2 3` (train).
**À lancer avant les gestes** : `clics.sh NOM durée` (variables) et `node g3000/essai/suivi_jeu.mjs` (écrans).
**S'arrêter** si une ligne marquée ■ échoue : la suite en dépend.

## A. Avant (jeu fermé)
| N° | Geste | Attendu |
|---|---|---|
| 1 ■ | Compiler : `compiler.ps1 -Tout`, puis `PY controle.py compile` | aucune erreur ; « paquet conforme » |
| 2 ■ | Installer, **puis** lancer le jeu | il ne lit `panel.xml` et les réglages qu'à son lancement |

## B. De jour, au parking, moteur arrêté : regarder
Livrée N530VX, midi, ciel clair.

| N° | Geste | Caméra | Attendu |
|---|---|---|---|
| 3 ■ | Fenêtre « Behaviors » du mode développeur | libre | `TBM960_COCKPIT` chargé, aucune erreur, aucun nœud absent |
| 4 | Vue générale | `vue PILOTE_VFR` | coque et plafond en vraies matières, plus de couleurs unies ; pas de voile gris sur les noirs |
| 5 | Coin de casquette gauche | `pose 0.25 0.62 -4.60 0.62 0.20 -4.05 60` | aucun jour, aucune tôle nue ; la toile noire va jusqu'à la vitre |
| 6 | Seuil et garniture de la porte pilote | `pose 0.20 0.55 -4.75 0.64 -0.10 -4.35 60` | **plus** de fines lignes blanches sur le seuil, plus de pièces laiton qui percent la garniture |
| 7 | Pied de la colonne gauche | `pose 0.32 0.35 -4.70 0.32 -0.15 -4.15 60` | **plus** de triangles noirs en dents de scie |
| 8 | Plafond, plaque oxygène et micro | `pose 0.05 0.45 -4.95 -0.06 0.84 -4.61 55` | **plus** de triangle blanc pointillé ; lettres nettes |
| 9 | Disjoncteurs | `vue INSTRUMENT_DISJONCTEURS` | lettres lisibles, aucun jour entre les rangs |
| 10 | Sièges et raccord avec la cabine arrière | `pose 0.00 0.55 -4.15 0.00 0.20 -4.80 75`, puis `pose 0.00 0.45 -4.50 0.00 0.20 -6.00 70` | cuir et coutures nets ; raccord sans marche ni trou |
| 11 | Volants (leur couleur est passée en 2048) | `pose 0.32 0.45 -4.55 0.32 0.21 -4.15 45` | aucune différence visible avec la copie 3 bis |
| 12 | Du dehors, à 3 m de la vitre gauche | à pied, ou `pose 3.50 0.70 -4.20 0.30 0.30 -4.20 40` | poste crédible derrière les vitres, aucune pièce qui dépasse |

## C. Gestes sans courant
| N° | Geste | Caméra | Attendu |
|---|---|---|---|
| 13 ■ | Survoler STARTER, un disjoncteur, ALT SEL | `vue PILOTE_VFR` | une bulle en français, avec la valeur |
| 14 | Bouche d'air pilote (`GAU_034`), l'orienter | `pose 0.35 0.40 -4.60 0.568 0.141 -4.118 40` | la boule tourne dans sa bague, sans jour |
| 15 | Porte pilote : l'ouvrir d'un clic, la fermer | `vue REGARD_GAUCHE` | elle s'ouvre avec son cadre ; la bouche d'air suit ; aucun jour une fois fermée |
| 16 | Masque du plafond : clic sur le bord de la coupelle, puis dessous le masque | `pose -0.10 0.55 -4.50 -0.481 0.69 -4.932 45` | il se décroche, puis se range |
| 17 | Trappe du plancher : verrou, trappe, tirette, pompe | `pose 0.15 0.40 -4.70 0.00 -0.42 -4.07 45` | la trappe se lève, recule et se pose à plat ; tirette et levier répondent |
| 18 | Volant : tirer le manche ; palonnier gauche | `vue PILOTE_VFR` | la colonne vient vers le pilote ; les pédales gauches avancent, les droites reculent |

## D. Courant et départ
| N° | Geste | Caméra | Attendu |
|---|---|---|---|
| 19 ■ | Barre de coupure levée, SOURCE sur BATT | `vue INSTRUMENT_PLAFOND_MOTEUR` | les écrans démarrent, trois voyants verts du train |
| 20 | TEST tenu | `vue INSTRUMENT_PLAFOND_FEUX` | tous les voyants s'allument, le volant tremble |
| 21 | Disjoncteur CABIN (`DIS_060`) tiré, puis renfoncé ; CABIN allumé avant | `vue INSTRUMENT_DISJONCTEURS` | il sort, la bulle change, les plafonniers s'éteignent puis se rallument |
| 22 ■ | Départ d'après la liste du manuel | `vue INSTRUMENT_PLAFOND_MOTEUR` | allumage vers 17 % de Ng, démarreur coupé vers 47 %, ralenti en une demi-minute |
| 23 | Cache rouge levé (son bord), ENGINE MODE sur OFF, puis refaire le départ | la même | le cache ne bloque plus le sélecteur ; le moteur s'arrête |
| 24 | GENERATOR sur OFF, puis MAIN | la même | MAIN GEN, puis LOW VOLTAGE, tension B sous 26 V ; tout revient |
| 25 | TO/GA, AT DISC, puis glisser la manette, les volets et le volant de profondeur | `vue INSTRUMENT_PYLONE` | chaque pièce suit la souris ; aucune n'en couvre une autre |
| 26 | Frein de parc serré, puis desserré ; WARNING | `vue INSTRUMENT_TRAIN`, puis `vue PILOTE_VFR` | message rouge et carillon ; WARNING l'arrête ; desserré, le message part |

## E. G3000, moteur tournant
Les trois défauts du 24/12 d'abord.

| N° | Geste | Caméra | Attendu |
|---|---|---|---|
| 27 | Rien, dès « Ready to fly » | `vue PILOTE_VFR` | pas d'« AP » en haut ; route sur **FMS**, magenta ; aucune fausse alarme pendant 25 s |
| 28 | BARO, trois crans vers le haut, puis un appui | `pose 0.30 0.50 -4.62 0.50 0.33 -3.98 45` | calage +0,03 pouce, puis STD. Sinon : écran tactile, Display Status, ligne « Last key » |
| 29 | Disjoncteur MFD (`DIS_059`) tiré 5 s, renfoncé, puis ne rien toucher 20 s | `vue INSTRUMENT_DISJONCTEURS`, puis `vue INSTRUMENT_ECRAN_CENTRAL` | logo GARMIN, puis page d'accueil jusqu'à l'appui sur la douzième touche (`CEN_030_12`) ; les pages d'avant reviennent |
| 30 | AP deux fois, BANK, HDG, ALT SEL d'un cran | `vue INSTRUMENT_PILOTE_AUTOMATIQUE` | AP vert, puis jaune clignotant cinq secondes ; arc d'inclinaison ; cent pieds par cran |
| 31 | Écran tactile droit : MFD, Checklist, cocher deux lignes | `vue INSTRUMENT_ECRANS_TACTILES` | les lignes passent au vert |
| 32 | HOURMETER (`GAU_014`), puis DISPLAY BACKUP deux fois | `pose 0.30 0.50 -4.62 0.50 0.33 -3.98 45` | six chiffres pendant dix secondes ; la bande moteur passe à gauche, puis revient |
| 33 | Molette de l'instrument de secours (`GAU_008`) | `vue PILOTE_VFR` | un cran = 1 hPa ou 0,01 pouce |
| 34 | Tablette sur la vitre, puis dans son logement ; sa vue rapprochée | `vue INSTRUMENT_TABLETTE` | elle ne traverse rien ; son bouton ouvre toujours sa vue |
| 35 | Display Status | `vue INSTRUMENT_ECRANS_TACTILES` | six lignes vertes, zéro défaut |

## F. De nuit, au parking
Heure 23 h, lieu sans éclairage. Commencer **tout éteint** : c'est le point le plus attendu.

| N° | Geste | Caméra | Attendu |
|---|---|---|---|
| 36 ■ | Toutes les lampes du poste à zéro | `vue REGARD_HAUT`, puis `vue PILOTE_VFR` | **aucun faisceau blanc** ne tombe du plafond. S'il y en a un, lire tout de suite `LIGHT CABIN:3`, `LIGHT POTENTIOMETER:5`, `LIGHT GLARESHIELD:1`, `LIGHT POTENTIOMETER:7` : la cause n'est pas connue |
| 37 | PANEL de zéro à fond | `vue PILOTE_VFR` | inscriptions lisibles, sans éblouir. Calcul : 4 à 6 cd/m² la nuit. **Si elles sont trop faibles**, monter le plancher d'`AMBIANCE` (comportements), pas la matière. À fond vers la gauche : tout s'éteint, sauf les écrans |
| 38 | Plafonnier pilote (CABIN), puis CB LIGHT | `vue PILOTE_VFR`, puis `vue INSTRUMENT_DISJONCTEURS` | volant et genoux éclairés, appuie-tête pas blanc ; puis les disjoncteurs seuls |
| 39 | Éclairage de secours (`SUP_027`), tourner la tête d'un projecteur (`SUP_024`) | `pose 0.05 0.30 -4.60 0.00 0.84 -4.95 60` | la planche s'éclaire, la tache suit la tête |
| 40 | Tablette, Brightness à 70 % | `vue PILOTE_VFR` | un peu moins claire que l'écran pilote |
| 41 | Barre de coupure baissée | `vue PILOTE_VFR` | tout s'éteint ; ACCESS reste trois minutes |

## G. Vol court, de jour
| N° | Geste | Caméra | Attendu |
|---|---|---|---|
| 42 | Montée, HDG, NAV, ALT, VS, FLC, LVL | `vue PILOTE_VFR` | chaque mode s'engage ; AP/TRIMS sur OFF le refuse |
| 43 | Disjoncteur LDG GEAR (`DIS_007`) tiré, levier sur DN, tirette, pomper | `vue INSTRUMENT_TRAIN`, puis la pose du n° 17 | trois vertes. Sinon, noter : le jeu n'accepte peut-être pas cette commande |
| 44 | 20 000 ft, BLEED sur AUTO, puis OFF | `vue PILOTE_VFR` | cabine vers 5 600 ft ; sur OFF, elle monte et les alarmes viennent |

## H. Mesures à noter
| N° | Quoi | Comment |
|---|---|---|
| 45 | Images par seconde, copie 4 et 0.7.0 | même parking, même heure, même météo, `vue PILOTE_VFR`, 30 s chacune |
| 46 | Mémoire et appels de dessin | analyseur du SimObject, mode développeur. Calcul : environ 970 Mo si toutes les images étaient affichées en entier ; le jeu en charge moins au réglage du joueur |

**Déjà vus le 24/12, inutile de les refaire sauf doute** : liste au début du ch. 5 de `comportements/LISEZMOI.md` et de `g3000/A_ESSAYER.md`.
**Pas dans cette séance** : protections de vol, vitesses V, TAWS, poignée et verrous de la porte refaite.
