# Questions ouvertes de la cabine

Chaque ligne donne ce qui manque et ce que je propose de faire en attendant. Rien ici ne bloque la modélisation.

## 1. À faire choisir

| question | pourquoi elle se pose | proposition |
|---|---|---|
| De quelle couleur sont les sièges de l'avion de référence ? | Toutes les images les montrent sous des housses noires TBM DAHER. Les parois sont LIGHT SAND et BEIGE GRAY, la moquette LIGHT BROWN. | Cuir LIGHT SAND, ruban BONE, sangles SOFT MOON : beige comme le poste. Autre choix cohérent : BEIGE GRAY, ruban ELEPHANT, sangles OATMEAL. |
| Met-on les housses noires ? | L'avion de référence les porte, la cabine de série ne les a pas. | Pas de housse ; la garder comme variante visible ou cachée. |
| Panneau central du plafond : cuir ou carbone ? | Le carbone y est une option à 8 600 $. Sur l'avion de référence il est en cuir clair [P]. | Cuir LIGHT SAND. |

## 2. Introuvable en public

| ce qui manque | ce que j'ai cherché | proposition |
|---|---|---|
| Cotes officielles des sièges, du couloir, des tablettes | manuel, guides, presse, annonces : aucune cote | Prendre les mesures du chapitre 1 (± 20 mm). |
| Course et crans des sièges dans les rails | le manuel montre les rails, sans chiffre | Crans de 25,4 mm ; 100 mm de réglage pour la banquette. |
| Angles des dossiers | manuel : « réglable », sans chiffre ; un dossier vu à 29° | 12° à 32° pour les intermédiaires ; 12° en arrière à 75° en avant à l'arrière. |
| Ordre des gestes de la table, et place de la table pliée derrière le panneau | panneau et table vus fermés et ouverts, jamais entre les deux | Panneau 0,6 s, table qui se couche 1,0 s, battant arrière qui se déplie 0,9 s : 2,5 s en tout. |
| Durée de fermeture de la porte par le moteur | rien d'écrit ; je n'ai regardé que des images fixes, aucune vidéo en mouvement | 8 s, avec un ralentissement au bout. Reprendre la durée de la porte extérieure si elle est déjà réglée. À vérifier dans la vidéo de référence, de 1200 à 1650 s. |
| Durée de descente de l'escalier | pareil | 3 s, amorti. |
| Passage de clair à foncé d'un hublot | Gauzy et Daher ne donnent pas de temps | 3 s, progressif. |
| Bras officiels des masques, de l'extincteur et des petits équipements | le manuel renvoie à une liste sur le portail client MyTBM.aero (PIM p. 600), fermé au public | Bras calculés sur la place de la pièce, champ `bras_centre_in` du JSON. |
| Place de la trousse de secours | le manuel ne la nomme pas | Tiroir du meuble bas gauche, avec une petite étiquette verte à croix blanche. |
| Rôle de la sacoche noire sous les sièges intermédiaires | vue sur deux avions, jamais nommée | La modéliser fermée ; sans doute un gilet de sauvetage. |
| Dessin des tiroirs et des portes des meubles bas du 960 | le guide montre des volumes, pas l'avant ouvert | Garder ceux du modèle, porte en carbone. |

## 3. À vérifier sur une photo de plus

| point | état | où regarder |
|---|---|---|
| Pieds des sièges arrière, profondeur du caisson garni, dessous de table | noir sur noir, ou une seule vue : ± 40 mm | `images/20_aopa_siege_arriere_porte.jpg`, `images/02_fhahf_paroi_droite.jpg` |
| Porte-gobelet rabattable et accoudoir de la paroi gauche | cotés sur une seule photo, ± 40 mm | `images/21_guide_london.jpg`, `images/28_reference_vers_avant.jpg` |
| Porte-casques des sièges intermédiaires, et deux liseuses | le guide promet un porte-casque par place, le manuel six liseuses ; les photos montrent deux porte-casques et quatre liseuses | n'en modéliser que ce qui se voit ; `images/01_fhahf_vers_avant.jpg`, `images/30_guide_porte_casque.jpg` |
| Bout avant et profondeur de la pochette iPad | caché par le siège ; je le suppose symétrique de l'arrière (a −189), et 40 mm de profondeur | `images/02_fhahf_paroi_droite.jpg`, `images/22_guide_atacama.jpg` |
| Cinq ou sept prises USB | cinq au guide, sept dans des annonces avec grand meuble | cinq pour notre avion |
| Objet noir en haut de l'arche, à gauche (x 16,8 à 19,0 ; y 18 à 23 ; a −246) | vu sur N960MR seulement, non reconnu ; peut-être une sangle du filet [E] | ne pas le modéliser |
| D'où à où Daher compte 4,05 m | une hypothèse redonne 4,07 m : écrans à cloison arrière | sans effet sur le modèle |

## 4. Écarts trouvés dans le modèle actuel

Ils sont listés au chapitre 1.5 de `faits_cabine.md` : panneau de plafond trop large, écran de confort à déplacer de 16 mm et 33 mm, trappes à masques, pièce `CABINE_TABLE` qui est en fait la pochette à documents, vraie table et son panneau absents, pattes de teinte trop loin du verre, troisième paire de bouches d'air qui est en fait celle des porte-casques, pictogramme « défense de fumer » placé comme sur l'avion du guide et non comme sur l'avion de référence, sièges à refaire.
