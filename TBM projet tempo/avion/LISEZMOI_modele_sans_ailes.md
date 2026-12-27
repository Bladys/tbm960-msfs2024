# TBM 960 pour MSFS 2024 : avion sans les ailes

Hélice avec son mécanisme et son cône séparé, moteur PT6E-66XT et son entourage, capot, train avant, fuselage complet avec ses portes, ses deux escaliers, son coffre, ses trappes, ses antennes et son empennage. Un groupe de parc Raystudio vient se brancher à la demande, et des cales se posent à la roue avant. Tout est assemblé et animé. Les ailes et le train principal ne sont pas encore dans ce paquet.

{{ETAT_PAQUET}}

Rien n'a encore été essayé dans le simulateur : les contrôles portent sur les fichiers, les formes et les mouvements. La liste des points à regarder au premier vol est plus bas.

## Essayer le paquet

1. Copier le dossier `paquet\Packages\rays-aircraft-tbm960-nez` dans le dossier `Community` de MSFS 2024, simulateur fermé. S'il y a déjà une ancienne copie, la remplacer.
2. Choisir l'avion : constructeur Daher, TBM 960, version « Sans ailes ». Trois livrées en plus : « Blanc neutre », « Cône noir » et « Noir intégral ».
3. Partir de préférence d'une **piste** : le moteur doit déjà tourner. S'il s'arrête, Ctrl+E le relance.
4. Depuis un parking, le vol commence à pied : Maj+C (touche par défaut) pour prendre les commandes, puis Ctrl+E.
5. Rester en vue extérieure : le poste et la cabine sont dessinés, mais aucun instrument ne marche, et il n'y a pas de son.

| À essayer | Comment |
|---|---|
| Porte de cabine et son escalier | au sol, clic sur la porte, ou Maj+E (touche par défaut) : poignée, porte, escalier, puis main courante, en 10 s |
| Porte pilote et son marchepied | au sol, clic sur la porte : poignée, porte, puis marchepied, en 10 s |
| Coffre avant | au sol, clic sur sa porte, à gauche devant la porte pilote ; sa lampe s'allume |
| Trappe de la prise de parc (GPU) | au sol, clic, en bas à gauche du capot. Elle s'ouvre aussi toute seule quand le groupe de parc habituel du simulateur se branche |
| Groupe de parc Raystudio | au sol, avion arrêté : ouvrir la trappe de la prise de parc, puis clic sur la prise. Le chariot arrive de l'avant, le câble se branche et l'avion est alimenté, en une vingtaine de secondes. Nouveau clic sur la prise : il se débranche et repart. Sur le chariot, on peut cliquer sur la porte du flanc, la fiche, les boutons marche, arrêt et arrêt d'urgence, le sélecteur et le sectionneur |
| Cales de la roue avant | au sol, avion arrêté : clic au pied de la roue avant pour les poser, clic sur une cale pour les enlever |
| Issue de secours | au sol, clic sur le panneau, à droite : il bascule, puis se pose sur les sièges avant |
| Porte de remplissage d'oxygène | au sol, clic, dans le carénage d'aile droit |
| Gouvernes de profondeur et de direction, compensateurs | commandes de vol habituelles |
| Phare de givre de la porte pilote | commande des feux d'aile |
| Immatriculation | celle choisie dans le simulateur s'écrit sur les deux flancs ; avec « Noir intégral », au pied de la dérive |
| Portes du capot | au sol, moteur arrêté (Ctrl+Maj+E) : clic sur une porte |
| Bouchon d'huile | clic, porte gauche ouverte à fond |
| Rentrée du train | **en vol**, touche G : au sol, la rentrée est bloquée comme sur l'avion |
| Direction de la roue | au sol, palonnier : 20° de chaque côté, comme sur l'avion ; le modèle peut tourner jusqu'à 28°, la limite au remorquage |
| Phare du train | commande des feux de roulage ou celle des phares d'atterrissage : l'avion n'a qu'un inverseur pour tout |
| Calage des pales | inversion au sol, puissance, et drapeau (commande `TOGGLE_FEATHER_SWITCHES` à associer à une touche). Le levier d'hélice n'a pas d'effet visible : le régime est toujours régulé à 1 925 tr/min |
| Vues fixes | caméras extérieures 20 à 25 : avion entier, portes et escaliers, coffre et prise de parc, train avant, cabine, queue |

Ne jamais enregistrer `model.cfg` ni `flight_model.cfg` depuis les éditeurs du simulateur, et revenir au menu principal avant de recompiler.

### À regarder au premier essai

- L'avion est dans la liste, et le vol se charge.
- La roue avant touche le sol. L'arrière semble flotter : c'est normal, les roues principales ne sont pas dessinées.
- Les portes : le clic les ouvre, l'escalier et le marchepied se déplient après la porte, et rien ne reste en l'air à la fermeture.
- L'immatriculation se lit dans le bon sens des deux côtés : blanche sur la livrée 960, noire sur la livrée « Blanc neutre ». Si elle ne se voit pas, remplacer `[TBM960_IMMAT_COULEUR]` par `white` dans `attachments\Rays\TBM960_Fuselage\panel\panel.cfg`.
- Livrée « Noir intégral » : l'immatriculation doit être blanche au pied de la dérive, suivre la gouverne quand elle tourne, et ne plus se voir sur les flancs. Sur les autres livrées, rien ne doit être écrit au pied de la dérive. Si ce n'est pas le cas, régler les trois paramètres `TBM960_IMMAT_...` : valeurs générales dans `panel.cfg`, valeurs de la livrée dans `liveries\Rays\Noir_Integral\livery.cfg`.
- Les vitres de cabine : bleu sombre sur les livrées normales, claires sur « Noir intégral » (image `TBM960_HUBLOTS_ALBD.png`, dont la transparence règle la teinte).
- Le groupe de parc : il s'arrête à gauche de l'avion, roues au sol, le câble entre dans la prise, l'écran passe à 28 V et l'avion est alimenté. Il disparaît dès que l'avion roule. Si le clic sur la prise ne fait rien, mettre la variable `L:1:TBM960_GPU_DEMANDE` à 1 avec les outils du mode développeur. Il n'a pas de son.
- Les cales : elles touchent le pneu, et l'avion ne bouge pas frein de parc desserré. Elles se servent de l'état « cales » du simulateur, qui d'après sa documentation retient vraiment l'avion. Si le clic ne prend pas : mode développeur, `Debug`, `Aircraft`, `Covers And Chocks`, avion immobile et moteur arrêté. Elles s'enlèvent aussi avec la prévol rapide.
- Les feux du fuselage se voient de jour : dans la version 0.2.0, ils étaient beaucoup trop faibles.
- Le cône d'hélice est tourné d'environ 3° vers la droite et 1° vers le bas, comme sur l'avion. S'il était mal placé : dans `presets\Rays\TBM960_Nez\config\attached_objects.cfg`, section `[SIM_ATTACHMENT.0]`, supprimer la ligne `attach_to_node` et remettre `attach_offset=0,0,-1.10`. L'hélice est alors droite.
- Le sens du calage : en passant au drapeau, les pales doivent s'effacer dans le vent.
- Le clic sur les portes et les trappes. S'il ne prend pas bien, ajouter un maillage de collision invisible.
- La jambe du train : les trappes s'ouvrent, la jambe descend et se verrouille, l'amortisseur s'enfonce au toucher.
- Le phare : les huit optiques s'allument, et le faisceau suit la jambe. Le feu de queue blanc et ses éclats s'allument avec les feux de navigation et les feux à éclats.
- Si aucune lampe ne s'allume, regarder d'abord l'état des interrupteurs au chargement du vol (feux de navigation, éclats, roulage) : le poste n'a pas de boutons, tout passe par les touches du simulateur.
- La fenêtre des moteurs du mode développeur : `InletCover` doit rester à 0.
- Les vues extérieures 12 et 19 doivent être identiques. Sinon :
  - seule la 19 est bien placée : dans `cameras.cfg`, mettre `Origin = "Center"` aux caméras 12 à 18 et 20 à 25, et recopier dans `InitialXyz` la position « Avion » écrite dans leur commentaire ;
  - seule la 12 est bien placée : supprimer la caméra 19.
- Le comportement de l'hélice en vol : la documentation n'accepte que 2, 3 ou 4 pales, donc `propeller_blades = 4`. Le modèle en a bien 5.

### Durée de manœuvre du train

Le manuel du TBM 960 ne la donne pas. Le paquet utilise 5,4 s pour la sortie et 5,6 s pour la rentrée, mesurées sur une vidéo de TBM 850 sur vérins ; les roues principales, encore invisibles, prennent 10 s. Le manuel du TBM 980 annonce environ 35 s pour la séquence complète. Pour changer : `common\config\flight_model.cfg`, lignes `point.0` à `point.2`, douzième et treizième valeurs. Les durées des portes sont dans le même fichier, section `[INTERACTIVE POINTS]` : la première valeur est 1 divisé par la durée en secondes.

## Recompiler

```powershell
powershell -ExecutionPolicy Bypass -File "H:\TBM 980\TBM 960\paquet\compiler.ps1"
```

Le script copie le projet dans un dossier au chemin sans espace (le compilateur échoue sinon ; c'est `tbm960_compilation`, dans le dossier temporaire de Windows, qu'on peut effacer ensuite), lance le compilateur du SDK, attend la fermeture du simulateur, contrôle le résultat et le recopie dans `paquet\Packages`. Le simulateur doit être fermé avant de commencer.

Une petite fenêtre Xbox « Microsoft Flight Simulator 2024 » peut s'ouvrir au début. Si elle reste sur « Connexion en cours... », rien ne se compile et le script s'arrête tout seul au bout de deux minutes et demie. Il faut alors se connecter dans cette fenêtre, ou la fermer, puis relancer.

- Les fichiers de `paquet\PackageSources` sont remplis par `source\paquet.py`, qui décale aussi leurs dates : le compilateur tire l'identifiant des animations de la date du fichier XML, à la seconde près.
- La silhouette de l'avion dans les menus (`thumbnail_shape.png`) manque encore. Elle se fait dans le simulateur, mode développeur, outil Aircraft Capture Tool, type TopLeft, 1920 × 1080 ; l'image va dans `common\thumbnail`, puis il faut recompiler.

## Contenu

| Élément | Rôle |
|---|---|
| `VISIONNEUR_TBM960.html` | visionneur 3D : un seul fichier, à ouvrir dans un navigateur, sans connexion |
| `paquet\` | projet du SDK, script de compilation et paquet compilé |
| `TBM960_ENSEMBLE.blend` | avion assemblé : hélice, moteur, entourage, capot, train, fuselage, avec le groupe de parc et les cales |
| `TBM960_HELICE.blend`, `TBM960_MOTEUR.blend`, `TBM960_TRAIN.blend`, `TBM960_FUSELAGE.blend`, `TBM960_GROUPE_PARC.blend`, `TBM960_CALES.blend` | modèles de travail |
| les mêmes noms avec `_EXPORT` | niveaux de détail, prêts pour l'exporteur du SDK |
| `model\` | glTF et XML pour MSFS 2024 |
| `texture\`, `texture.BLANC_NEUTRE\`, `texture.CONE_NOIR\`, `texture.NOIR_INTEGRAL\` | textures et trois variantes |
| `integration\` | extraits de configuration (hélice, moteur, capot, train avant et son phare, groupe de parc, cales), pour monter ces modèles sur un autre avion |
| `rendus\` | images : hélice, moteur et capot (01 à 21), train avant (22 à 38), avion complet dans `rendus\avion\` (livrée toute noire : a23 à a25 ; groupe de parc et cales : a26 à a30) |
| `source\` | scripts qui ont tout construit, et contrôles ; ceux du fuselage sont dans `source\fuselage\`, ceux du groupe de parc et des cales dans `source\atelier\` |

Dans `TBM960_ENSEMBLE.blend`, l'objet `COMMANDES` ouvre et ferme tout :

| Propriétés | Valeurs |
|---|---|
| `PORTE_CABINE`, `PORTE_PILOTE`, `COFFRE_AVANT`, `PRISE_DE_PARC`, `ISSUE_SECOURS`, `PORTE_OXYGENE` | 0 (fermé) à 100 (ouvert) ; les escaliers suivent leur porte |
| `PORTE_GAUCHE`, `PORTE_DROITE`, `BOUCHON_HUILE` | 0 à 100, portes du capot et bouchon |
| `DIRECTION`, `PROFONDEUR`, `COMPENSATEUR_DIRECTION`, `COMPENSATEUR_PROFONDEUR` | degrés |
| `TRAIN`, `AMORTISSEUR`, `BRAQUAGE`, `ROTATION_ROUE`, `ROTATION_HELICE` | train sorti à 100 ; amortisseur posé à 68 ; degrés pour les autres |
| `GROUPE_DE_PARC`, `CALES_DE_ROUE` | 0 (caché) ou 100 (affiché) |
| `PARC_DISTANCE`, `PARC_CABLE`, `PARC_PORTE`, `PARC_SELECTEUR`, `PARC_BOUTON_MARCHE`, `PARC_ARRET_URGENCE`, `PARC_SECTIONNEUR`, `PARC_VENTILATEUR` | 0 à 100. Mettre `PRISE_DE_PARC` à 100 avant de brancher avec `PARC_CABLE` ; `PARC_SELECTEUR` à 100 allume l'écran |

Le calage des pales suit la ligne de temps : image = 90 moins l'angle, donc 70 pour le petit pas, 4 pour le drapeau, 99 pour l'inversion maximale.

## Ce qui manque ou s'écarte de l'avion

| Élément | État |
|---|---|
| Ailes et train principal | pas faits. L'emplanture est fermée par une nervure verte avec les ferrures du longeron : l'aile viendra s'y fixer |
| Poste de pilotage | planche de bord, volants et sièges dessinés pour être vus par les portes et les vitres ; écrans éteints, boutons inertes, pas de pilote |
| Longueur totale | 10,82 m au lieu de 10,736 m : la pointe du cône est environ 5 cm trop en avant, le cône de queue 4 cm trop en arrière |
| Dessous de la queue | trois avions photographiés diffèrent de 1 à 2 cm ; le modèle suit la moyenne |
| Toit, au droit de la porte de cabine | écart possible de 8 mm |
| Glace latérale droite | place connue à 1 ou 2 cm près |
| Porte du coffre grande ouverte | 1 à 2 cm d'écart sur son bord avant |
| Vitres de cabine | bleu foncé, teinte fixe ; sur l'avion, elle se règle |
| Plafond, au-dessus de la soute arrière | un peu trop bas |
| Gouverne de direction, à fond à droite (35°) | son pied effleure le carénage de la queue, sur 2 mm |
| Placards | trois placards d'options du manuel ne sont pas posés : n° 4 (grand filet à bagages), n° 31 (porte-manteau) et n° 33 (guide de boucle de ceinture) |
| Moteur, partie arrière | environ 5 cm plus en avant que sur les vues officielles de Pratt & Whitney : c'est là que la vidéo la montre |
| Moteur, inclinaison | l'hélice et le cône sont inclinés comme sur l'avion, le moteur est resté droit |
| Compartiment moteur | quelques gaines rouges trop lisses, plaque du compresseur un peu courte, bas de l'alternateur 8 mm trop haut |
| Portes ouvertes vues de loin | à partir du troisième niveau de détail : escalier incomplet, fines fentes claires autour des portes ; rien de cela de près |

## Cotes

Unité de travail : le pouce. Origine de tous les modèles : le centre du plan de calage des pales, sur l'axe de l'hélice.

### Valeurs officielles et modèle

| Élément | Avion | Modèle | Source |
|---|---|---|---|
| Longueur | 10,736 m | 10,82 m | manuel d'information pilote (PIM) du TBM 960 |
| Hauteur | 4,355 m, avion à plat et amortisseurs détendus ; 3,89 à 4,0 m pour les avions garés sur les photos | 3,96 m, avion posé | PIM ; photos |
| Envergure du plan horizontal | 4,988 m | 4,986 m | PIM |
| Hauteur de l'entrée de cabine | 1,19 m | 1,19 m | PIM |
| Empattement | 2,914 m | 2,914 m | PIM |
| Hélice | Hartzell 5D31-NK366B1 / 86DB01B, 5 pales, 2,311 m | 2,311 m | PIM |
| Calages à la station 30 in | petit pas 19,5°, drapeau 86,1°, inversion maximale -9,3° | identiques | PIM |
| Bride d'hélice | 3,66 in derrière le plan des pales, 8 boulons sur un cercle de 4,25 in | identique | certificat EASA de l'hélice |
| Moteur | 1 726,8 mm de long, 481,8 mm de diamètre | 1 728 mm, 480 mm | certificat EASA IM.E.008 |
| Axe de la roue avant | 2,275 m derrière la référence de l'avion | identique | manuels des TBM 900, 910 et 930 ; celui du 960 ne la donne pas |
| Pneu avant | 5.00-5, gonflé à 6,5 bar | 5.00-5 | PIM |
| Tige visible de l'amortisseur avant | au moins 57 mm réservoirs pleins, 63 mm à moitié | {{TIGE}} | PIM |
| Braquage | 20° au palonnier ; 28° au plus avec le freinage différentiel ou au remorquage | identique | PIM |
| Débattement de la profondeur | 30° à cabrer, 10° à piquer | identique | certificat de type EASA |
| Débattement de la direction | 35° à droite, 26° à gauche | identique | certificat de type EASA |

### Fuselage

Les formes viennent de sept photos dont la position de caméra a été calculée : cinq TBM 960 (F-HAHF sur deux photos, N330KT, N961PG, N960DH, OE-EMH) et une cellule nue en usine. Un point visible sur deux photos est placé à 1 cm près environ. Les vues du modèle ont ensuite été superposées aux photos, porte par porte.

| Repère | Modèle | D'où vient la mesure |
|---|---|---|
| Porte de cabine | ouverte à 102,5°, vers le haut | photos |
| Escalier de cabine | plate-forme au niveau du seuil, 2 marches et une main courante ; marche basse à 42 cm du sol | photos de F-HAHF et N960DH |
| Porte pilote | ouverte à 119°, vers l'avant | photos |
| Porte du coffre avant | ouverte à 112°, vers le haut | photos et vidéo (108 à 124°) |
| Trappe de la prise de parc | ouverte à 136°, vers le bas | photo et vidéo |
| Porte d'oxygène | ouverte à 100° | estimé |
| Issue de secours | bascule de 11°, puis se couche sur les sièges avant | manuel ; trajet calculé pour ne rien toucher |

### Train avant

| Repère | Modèle | D'où vient la mesure |
|---|---|---|
| Angle de rentrée | 106,25°, vers l'arrière | photos en vol et encombrement du puits, estimé |
| Course de l'amortisseur | 5,0 in à détendre, 2,3 in à enfoncer depuis la position posée | tige visible du manuel, reste estimé |
| Trappes | 87° à gauche, 82° à droite, menées par la jambe | photos |
| Phare | 8 optiques, à 0,67 m du sol, 46 mm à gauche de l'axe | photos du modèle 2024 et vidéo |
| Intensité du phare | 136 295 cd au plus | Daher, annonce du modèle 2024 |

La cinématique est calculée, pas dessinée à la main : la jambe tourne, le vérin suit sa longueur, le galet mène l'arbre des trappes, les compas suivent l'amortisseur et la direction se débraye quand la jambe rentre.

Espaces mesurés, pneu rentré : 17 mm jusqu'à la trappe droite, 21 mm jusqu'au vérin. À fond de braquage, deux biellettes de direction s'effleurent (moins de 1 mm).

Derrière les trappes fermées, le logement reste ouvert sur environ 14 cm : c'est ainsi sur l'avion, et la roue rentrée se voit par là.

### Compartiment moteur

Les grosses pièces ont été placées d'après des images de la vidéo dont la position de caméra a été calculée. L'écart restant est d'environ 1 cm. Caisson de batterie : batterie Concorde RG-380E/44, environ 12 × 10,25 × 10,25 in, sous une feuille isolante gaufrée.

### Prise d'air

| Repère | Valeur |
|---|---|
| Ouverture | 18,7 × 6,0 in (476 × 152 mm) |
| Bord supérieur | creusé de 1,25 in au milieu |

Écart quadratique moyen entre les courbes retenues et les images : 0,10 in sur le bord de l'ouverture. Vue de face officielle : 18,4 × 6,0 in.

### Groupe de parc

Le dessin suit les planches 4K du dossier « GPU TBM SERIES ». Elles se contredisent sur quelques cotes ; voici ce qui est retenu.

| Repère | Modèle | D'où vient la valeur |
|---|---|---|
| Longueur, largeur, hauteur | 2 060 × 1 180 × 1 380 mm ; anneaux et arceau dépassent, jusqu'à 1 560 mm | planches : 2 060 × 1 050 × 1 380 ou 2 050 × 1 180 × 1 250 mm |
| Façade | un peu plus trapue que sur le dessin | le dessin est plus haut que sa cote écrite : tout ce qui dépasse 60 cm est réduit de 19 % |
| Câble | 6 m, deux brins sous gaine tressée noire à repères rouges | planche A et photo du groupe |
| Fiche côté avion | trois broches, type MS25488 | la prise de l'avion est du type MS3506 : le connecteur rond de 7 ou 10 broches du dessin n'y entrerait pas |
| Trappe de l'avion | s'ouvre vers le bas | photos du TBM 960 ; le dessin la montre vers le haut |
| Puissance écrite | 28 V, 400 A | dessin. Le manuel du TBM 960 demande 800 à 1 000 A pour démarrer le moteur : ce chariot est donc plutôt un groupe d'entretien |

L'intérieur (transformateur, redresseur, contacteur, filtre, carte), le dessous et le dos de la porte sont inventés, d'après des groupes du commerce. L'essieu avant ne braque pas.

### Cales

Paire en caoutchouc du commerce : deux blocs striés de 300 × 155 × 130 mm, bande réfléchissante jaune, corde torsadée jaune et noire. C'est le produit le plus proche des paires photographiées sous les TBM 960 N960SA et D-FOXX. La forme suit la photo du fabricant à 2 mm près. La corde reste du côté extérieur de la roue, comme sur ces photos. Les cales des roues principales viendront avec le train principal.

### Capot, cône et échappements

`s` est la distance derrière le plan a = -3,85 in, `y` la hauteur par rapport à l'axe de l'hélice, en pouces.

| Repère | Photo officielle | Trois vues Daher | Retenu |
|---|---|---|---|
| Centre de la découpe d'échappement | s 14,43, y 0,12 | s 13,65 | s 14,2, y 0,12 |
| Rayon de la découpe | 4,26 | 4,43 | 4,33 |
| Bord arrière de l'écope | s 22,3 à 22,7, y -3,34 à -11,24 | s 22,4, y -3,5 à -11,4 | s 22,35, y -3,4 à -11,4 |
| Pointe de l'écope | s 7 environ | s 6,4 | s 6,95 |

- Capot : 1 749 mm de l'anneau avant au joint du fuselage, 1 303 mm de large à ce joint.
- Portes du capot : ouvertes à 86°, mesuré sur six images de la vidéo, à 1 ou 2° près. La porte droite est plus courte d'environ 5,5 cm à l'avant.
- Cône : 26,95 in de long, 9,92 in de rayon, fente d'environ 12 mm avec le capot.
- Axe de l'hélice et du cône : 3° vers la droite, 1° vers le bas, mesuré sur cinq avions (à 0,4° près).
- Échappement gauche : ajusté sur quatre photos et six images de la vidéo. Sortie de 194 × 156 mm à l'intérieur.
- Échappement droit : ajusté sur une seule photo, celle de N961PG.
- Livrée : dessin « Sirocco » du démonstrateur F-HAHF, relevé sur les photos.
- Livrée « Noir intégral » : d'après la photo d'un TBM tout noir. Lettres de la dérive d'environ 30 cm de haut, relevées sur cette photo, à 3 cm près.

## Ce qui est estimé

- **Hélice** : épaisseur et cambrure des profils, vrillage sous la station 11, contrepoids, cloisons, ressort, détails de la fourche, faisceaux de dégivrage.
- **Moteur** : la place des équipements qu'aucune image ne montre en entier (démarreur, radiateur d'huile, boîtier d'allumage), et presque tout le côté droit du compartiment. L'intérieur n'est pas modélisé, sauf ce qui se voit par les échappements.
- **Placard d'huile du capot** : les noms d'huiles sont reconstitués. Ne pas s'en servir comme référence d'entretien.
- **Bouchon d'huile et tubes de réchauffage de la lèvre** : principe officiel, dessin estimé. Retiré, le bouchon se pose sur le caisson de batterie : un endroit choisi, pas relevé.
- **Cône et col** : largeur de la tôle polie entre le cône et la prise d'air, lue sur la vidéo et une seule photo. Les cinq voiles noirs à l'intérieur du cône sont un choix, pour qu'on ne voie pas à travers par les découpes des pales.
- **Train** : loi des trappes, angle exact jambe rentrée, course du vérin (d'après le rapport du fabricant), durites, vagues du nez des trappes. Le fond du puits vient de vidéos de TBM 900 et quelques pièces de photos de TBM 700.
- **Porte de cabine et escalier** : tôle de seuil inclinée de 36°, position repliée de l'escalier, mécanisme et course des pênes, séparation sous la pointe du carénage d'aile.
- **Porte pilote** : forme des pênes, joue sombre des montants, logements du marchepied.
- **Coffre avant** : intérieur de la serrure, attaches du vérin, parois et plafond, colliers de la barre de remorquage. Le calculateur du moteur est là où le manuel le dit, mais sa forme est inventée. Même chose pour le fond du logement de la prise de parc et sa fiche.
- **Vitrage** : bas des encadrements intérieurs, coins arrière du panneau de la glace droite, trajet de l'issue de secours.
- **Équipements** : grille d'entrée d'air dynamique, profil de quelques antennes ; la trappe de la balise de détresse ne s'ouvre pas.
- **Carénages d'aile** : nervure, tuyaux et logement d'oxygène.
- **Cabine** : meubles bas, masques de l'équipage, cloison, filets, placards.
- **Empennage** : largeur du raccord entre le ventre et les quilles, chape haute de la direction, cuvette sous l'emplanture du plan horizontal.
- **Numéro de série** : place et taille mesurées, chiffres « 0000 » d'essai. Aucune immatriculation réelle dans les textures.
- **Durées et vitesses** des ouvrants : estimées d'après des vidéos. Intensités des feux de cabine, du coffre et du phare de givre : estimées.

## Modèles et comportements

| Objet attaché | Modèle | Textures |
|---|---|---|
| `TBM960_Helice` | `TBM960_HELICE` | `TBM960_HELICE_*`, `TBM960_CONE_*` |
| `TBM960_Capot` | `TBM960_CAPOT` | `TBM960_CAPOT_*` (dont `CAPOT_INT`) |
| `TBM960_Moteur` | `TBM960_MOTEUR` | `TBM960_MOTEUR_*`, `TBM960_ALENTOUR_*`, `TBM960_TAMIS_*`, `TBM960_GAUFRE_*` |
| `TBM960_Train` | `TBM960_TRAIN` | `TBM960_TRAIN_*`, `TBM960_SOUTE_*`, `TBM960_ROUE_*` |
| `TBM960_Fuselage` | `TBM960_FUSELAGE` | `TBM960_FUSELAGE_AV_*`, `TBM960_FUSELAGE_AR_*`, `TBM960_EMPENNAGE_*`, `TBM960_OUVRANTS_*`, `TBM960_CABINE_*`, `TBM960_ETIQUETTES_*` |
| `TBM960_Groupe_Parc` | `TBM960_GROUPE_PARC` | `TBM960_GPU_CAISSE_*`, `TBM960_GPU_CHASSIS_*`, `TBM960_GPU_PUPITRE_*`, `TBM960_GPU_ETIQUETTES_*` |
| `TBM960_Cales`, attaché au train avant | `TBM960_CALES_AVANT` ; `TBM960_CALES_GAUCHE` et `TBM960_CALES_DROITE` serviront aux roues principales | `TBM960_CALES_*` |

`TBM960_HELICE_INTERNE` contient le piston, le ressort et la fourche, cachés par le cône. Il ne sert que pour une vue d'entretien cône déposé ; il n'est pas dans le paquet.

| Action | Fonctionnement |
|---|---|
| Porte de cabine, porte pilote, coffre, issue de secours | chacun suit un point interactif du simulateur (`PorteCabine`, `PortePilote`, `CoffreAvant`, `IssueSecours`) : le clic et la touche des portes donnent le même mouvement. Au sol seulement |
| Prise de parc | la trappe suit la variable `L:1:TBM960_TRAPPE_GPU_OUVERTE` ou le branchement du groupe habituel du simulateur ; elle ne se referme pas tant qu'un câble est branché |
| Groupe de parc Raystudio | le clic sur la prise change `L:1:TBM960_GPU_DEMANDE`. Une suite automatique fait le reste : arrivée en 7 s, câble en 6 s, sélecteur, bouton marche, puis alimentation extérieure `GroupeParc` de l'avion. Il se retire si l'avion bouge ou quitte le sol, et s'efface quand le groupe habituel se branche |
| Cales | affichées quand `COVER ON:0` vaut 1, état officiel et commun aux trois roues. Le clic change cet état ; en vol, il repasse à 0 |
| Porte d'oxygène | variable `L:1:TBM960_TRAPPE_OXYGENE_OUVERTE` |
| Lampes de cabine et du coffre | allumées à l'ouverture des portes, éteintes à la fermeture ; elles utilisent les circuits des feux de reconnaissance et de logo, que le TBM 960 n'a pas |
| Gouvernes et compensateurs | suivent les braquages calculés par le simulateur, limités aux courses officielles |
| Hélice | sous 20 tr/min, version détaillée au cône séparé ; au-dessus, version d'un seul maillage et d'un seul matériau, comme le SDK le demande |
| Calage | les pales suivent `PROP BETA` : petit pas, drapeau, inversion |
| Portes du capot | clic sur la porte, au sol et moteur arrêté ; ouverture, puis pose de la béquille, en 3,3 s au total |
| Bouchon d'huile | clic, porte gauche ouverte à fond ; la porte ne se referme que bouchon remis |
| Moteur | affiché seulement si une porte est entrouverte, ou en partie quand le train est sorti. `L:1:TBM960_MOTEUR_TOUJOURS_VISIBLE` à 1 le montre sans le capot |
| Train | une seule animation : la première moitié sort la jambe et les trappes, la seconde enfonce l'amortisseur |
| Roue | tourne avec la vitesse au sol ; version floue au-dessus de 400 tr/min |
| Phare | optiques, glace et faisceau suivent le circuit `CircuitPhareTrain` ; la commande des phares d'atterrissage est recopiée dessus |

Les comportements sont dans la balise `CompileBehaviors` des fichiers `model\*.xml`, écrits par `source\comportements.py` et `source\fuselage\comportements_fus.py`. Le compilateur du SDK les accepte tels quels. S'ils ne réagissaient pas dans le simulateur, remplacer `CompileBehaviors` par `Behaviors` : ils seront alors lus au chargement.

### Monter ces modèles sur un autre avion

1. Copier les modèles avec leurs textures dans le projet (adapter le chemin et le nom de société) :

   ```powershell
   & "H:\TBM 980\TBM 960\integration\creer_les_attachments.cmd" "D:\MonProjet\PackageSources\SimObjects\Airplanes\MonTBM960" MaSociete
   ```

2. Recopier `integration\attached_objects_avion.cfg` dans le `config\attached_objects.cfg` de l'avion et y remplacer `MonTBM960` et `MaSociete`.
3. Recopier les lignes de `integration\engines_helice.cfg` dans la section `[PROPELLER]` de `engines.cfg`. Chaque valeur y est marquée officielle, calculée ou à régler.
4. Pour le train : `integration\train_flight_model.cfg` (point de contact de la roue avant), `integration\train_systems.cfg` et `integration\TBM960_PHARE_TRAIN.fx` (phare et ses deux circuits).
5. Pour le fuselage, prendre dans le paquet, dossier `SimObjects\Airplanes\Rays_TBM960_Nez` : la section `[INTERACTIVE POINTS]` de `common\config\flight_model.cfg`, les circuits et la prise de parc de `common\config\systems.cfg`, et le dossier `attachments\Rays\TBM960_Fuselage` (feux, effets et immatriculation).
6. Placer les objets avec Live Edition. Départ calculé : 1,10 m derrière la référence de centrage officielle, à 5 cm près. Tous les objets gardent les mêmes valeurs.
7. Pour la visite prévol, `integration\navigation_graph_preflight_extrait.cfg` donne les noms à relier aux portes et au bouchon.

## Textures et livrées

Trois images par jeu : `ALBD` (couleur), `COMP` (occlusion, rugosité, métal), `NORM` (relief, convention DirectX). « 4096 / 2048 » veut dire : couleur en 4096, les deux autres en 2048. Les étiquettes n'ont qu'une image de couleur, avec transparence.

| Jeu | Taille | Contenu |
|---|---|---|
| `TBM960_FUSELAGE_AV` | {{T_FUSELAGE_AV}} | peau de l'avant et du milieu |
| `TBM960_FUSELAGE_AR` | {{T_FUSELAGE_AR}} | peau de l'arrière et carénages d'aile |
| `TBM960_EMPENNAGE` | {{T_EMPENNAGE}} | dérive, plan horizontal, gouvernes, quilles, antennes |
| `TBM960_OUVRANTS` | {{T_OUVRANTS}} | portes, escaliers, coffre, trappes |
| `TBM960_CABINE` | {{T_CABINE}} | sièges, garnitures, planche de bord |
| `TBM960_ETIQUETTES` | {{T_ETIQUETTES}} | placards et marquages |
| `TBM960_HUBLOTS` | 64 | teinte unie des vitres de cabine |
| `TBM960_GPU_CAISSE`, `TBM960_GPU_CHASSIS`, `TBM960_GPU_PUPITRE` | 4096 / 2048 | groupe de parc : caisse, châssis et roues, pupitre et intérieur |
| `TBM960_GPU_ETIQUETTES` | 4096 | marquages du groupe, et image lumineuse de l'écran |
| `TBM960_CALES`, `TBM960_CALES_ETIQUETTES` | 2048 | cales et leur corde ; marquages |
| `TBM960_CAPOT` | 4096 | extérieur du capot, lèvre, échappements |
| `TBM960_CAPOT_INT` | 2048 | intérieur du capot |
| `TBM960_MOTEUR` | 4096 | moteur |
| `TBM960_ALENTOUR` | 4096 | équipements, gaines, structure |
| `TBM960_TAMIS` | 512 | tamis d'entrée d'air, avec transparence |
| `TBM960_GAUFRE` | 512 | feuille isolante gaufrée du caisson de batterie |
| `TBM960_HELICE` | 4096 | pales et mécanisme |
| `TBM960_CONE` | 2048 | cône |
| `TBM960_TRAIN` | 4096 | jambe, compas, vérin, direction, phare |
| `TBM960_SOUTE` | 4096 | puits, structure tubulaire, trappes du train |
| `TBM960_ROUE` | 2048 | pneu, jante, roue floue |

Pour peindre une livrée, partir des images de `texture.BLANC_NEUTRE\` : capot, dessous du train, fuselage, empennage et ouvrants y sont blancs, sans bandes, avec les joints et les vis. `texture.CONE_NOIR\` donne un cône noir satiné à la place du cône poli. `texture.NOIR_INTEGRAL\` peint tout l'avion en noir satiné, avec le cône et les échappements noirs et des vitres claires ; la lèvre d'entrée d'air et les vis restent en métal.

L'immatriculation n'est dans aucune texture : le simulateur l'écrit sur des films transparents, deux sur les flancs et deux au pied de la dérive (coupés en deux par la fente de la gouverne), réglés par `attachments\Rays\TBM960_Fuselage\panel\panel.cfg`. Sa couleur se choisit livrée par livrée, dans `livery.cfg` : section `[Panel_DynamicParameters]`, `param.0 = "TBM960_IMMAT_COULEUR,black"`. Celle de la dérive a deux réglages de plus, sa couleur (`TBM960_IMMAT_DERIVE_COULEUR`) et son échelle (`TBM960_IMMAT_DERIVE_ECHELLE` : 1 pour l'afficher, 0.001 pour la cacher). Les images `TBM960_IMMATRICULATION_..._APERCU_ALBD.png` ne servent qu'à Blender et au visionneur.

## Niveaux de détail

Triangles par niveau, avec le seuil d'affichage en % de la hauteur d'écran :

{{TABLE_LOD}}

Le groupe de parc et les cales ne sont affichés que sur demande ; ils s'ajoutent alors au total ci-dessous.

Le simulateur relève lui-même ces seuils selon le nombre de sommets de chaque niveau. Budget conseillé par le SDK pour l'avion entier, de près : 1 500 000 triangles ; {{BILAN_LOD}}

De très loin, l'avion garde environ {{SOMMETS_LOIN}} sommets, alors que le SDK en conseille 1 500 au plus : il reste reconnaissable, mais coûte un peu plus cher à afficher qu'un avion allégé à ce point.

## Nœuds utiles

- `TBM960_FUSELAGE` : {{NOEUDS_FUSELAGE}} ; animations {{ANIMATIONS_FUSELAGE}}.
- `TBM960_HELICE` : `PROP_DETAIL` (avec `CONE_HELICE`, le cône séparé) et `PROP_ROTATION` ; animation `PROPELLER_PITCH`.
- `TBM960_CAPOT` : `CAPOT_FIXE` et `CAPOT_FIXE_2`, `PORTE_G`, `PORTE_D`, `TIRANT_G`, `TIRANT_D`, `TIGE_G`, `TIGE_D` ; animations `CAPOT_PORTE_G`, `CAPOT_PORTE_D`.
- `TBM960_MOTEUR` : `ARBRE_HELICE`, `COMPARTIMENT_MOTEUR` (masqué capot fermé), `MOTEUR_PUITS` (ce qui se voit par le puits du train), `MOTEUR_OUVERTURES` (ce qui se voit par la prise d'air et les échappements), `BOUCHON_HUILE`, `ATTACH_POINT_Oil_Dipstick` ; animation `MOTEUR_BOUCHON_HUILE`.
- `TBM960_TRAIN` : `TRAIN_MECANISME`, un nœud `TRAIN_...` par pièce mobile, `ROUE_DETAIL`, `ROUE_FLOUE`, `PHARE_TRAIN_DIODES`, `PHARE_TRAIN_LUMIERE` ; animations `TRAIN_AVANT`, `TRAIN_AVANT_DIRECTION`, `TRAIN_AVANT_ROUE`.
- `TBM960_GROUPE_PARC` : `GROUPE_PARC_PLACE`, `CHARIOT`, `PORTE`, `CABLE`, `FICHE`, `ECRAN_ATTENTE`, `ECRAN_BRANCHE`, `ECRAN_SERVICE` ; animations `GPU_APPROCHE`, `GPU_CABLE`, `GPU_PORTE`, `GPU_SELECTEUR`, `GPU_BOUTON_MARCHE`, `GPU_ARRET_URGENCE`, `GPU_SECTIONNEUR`, `GPU_VENTILATEUR`.
- `TBM960_CALES_AVANT` : `CALES_DE_ROUE_MESH`, et deux zones de clic invisibles, `CALES_POSER` et `CALES_RETIRER`.

Les nœuds terminés par `_2` ou `_3` sont la suite du même maillage : le capot et le moteur sont découpés en morceaux de moins de 65 535 sommets, un choix de l'export et non une limite du format.

## Modifier ou reconstruire

Les scripts demandent Blender 5.2, l'exporteur du SDK MSFS 2024 et, pour les textures et les contrôles, Python avec `numpy`, `pillow` et `scipy`. La commande exacte est en tête de chaque fichier de `source\`.

| Étape | Hélice | Moteur et capot | Train avant | Fuselage (`source\fuselage\`) |
|---|---|---|---|---|
| Cotes | `cotes.py` | `cotes_moteur.py` | `cotes_train.py` | `cotes_fuselage.py`, `surface_fuselage.py` |
| Géométrie | `construire.py` | `construire_moteur.py` | `construire_train.py`, `pieces_train_*.py` | `construire_fus.py`, `pieces_fus_*.py` |
| Mouvements | `articulations.py` | `articulations.py` | `mouvement_train.py` | `mouvement_fus.py`, `mouv_fus_*.py` |
| Étiquettes | dans `peindre.py` | `decors.py`, avant la construction | `dessiner_train.py`, avant la cuisson | `dessiner_fus.py`, avant la construction |
| Cuisson des textures | `cuire.py` | `cuire_moteur.py` | `cuire_train.py` | `cuire_fus.py` |
| Peinture | `peindre.py` | `peindre_moteur.py` | `peindre_train.py`, `patine.py` | `peindre_fus.py`, `decoration.py`, `etiquettes_fus.py` |
| Modèle de travail | `finaliser.py` | `finaliser_moteur.py` | `finaliser_train.py` | `finaliser_fus.py` |
| Export MSFS | `exporter.py` | `exporter_moteur.py` | `exporter_train.py` | `exporter_fus.py` |

Le groupe de parc et les cales partagent un atelier, `source\atelier\commun\`, avec un dossier par famille de pièces (`gpu`, `cales`). La variable d'environnement `FAMILLE` choisit la famille. Ordre des programmes : `dessiner.py`, `construire_tout.py`, `cuire.py`, `peindre.py`, `etiquettes.py`, `finaliser.py`, `exporter.py`, `verifier_famille.py`, puis `source\assembler_famille.py` pour les ajouter à l'ensemble.

Ensuite : `assembler.py`, `visionneur_donnees.py` puis `visionneur.py`, et `rendre.py`, `rendre_train.py` ou `fuselage\rendre_fus.py` pour les images. L'export du train et du moteur tient compte du fuselage si `TBM960_FUSELAGE.blend` est là : la peau du fuselage remplace alors leurs raccords provisoires.

Contrôles : `verifier_accord_textures.py` (les textures vont-elles avec les modèles ?), `verifier_export.py`, `verifier_export_moteur.py`, `verifier_export_train.py`, `fuselage\verifier_export_fus.py`, `verifier_integration.py`, `verifier_paquet.py`, `verifier_trous.py`, `verifier_mouvements.py`, `verifier_assemblage.py`, `controle_train.py`, `collisions_train.py`, `fuselage\controle_fus.py`, `fuselage\collisions_fus.py`.

- L'exporteur du SDK (8.4.1) s'arrête si Perforce n'est pas installé. `source\msfs.py` contourne ce défaut pendant l'export, sans modifier le SDK.
- Un export lancé à la main depuis Blender garde les comportements mais efface les commentaires des XML. `comportements.py` les remet.

## Sources

- [Vidéo de référence, visite avant vol du TBM 960](https://www.youtube.com/watch?v=V0XP2xJzegQ&t=1108s) et images fournies
- [Daher, page TBM 960 : trois vues et photos](https://www.tbm.aero/page/tbm960) et [tubes d'échappement du catalogue](https://www.tbm.aero/upgrade-catalog/upgrade/fiche/31)
- [Daher, manuel d'information pilote du TBM 960](https://www.tbm.aero/medias_front/documents/153549PIM-TBM-960.pdf) ; manuels des [TBM 940](https://www.flythetbm.com/pims/pim_940.pdf), [TBM 980](https://www.tbm.aero/medias_front/documents/110923PIM-980.pdf), 900, 910 et 930
- [Daher, guide du TBM](https://huginnaviation.com/wp-content/uploads/2025/05/DAHER-TBM-Essential-Guide.pdf) et [guide des intérieurs](https://ras.de/wp-content/uploads/2025/01/tbm960-interior-guide.pdf)
- [EASA, certificat de type du TBM](https://www.easa.europa.eu/en/downloads/16508/en) (débattements des gouvernes), [certificat moteur IM.E.008](https://www.easa.europa.eu/en/downloads/7787/en) et [certificat de l'hélice](https://www.easa.europa.eu/en/downloads/22165/en)
- Photos de TBM 960 sur Wikimedia Commons : [OE-EMH](https://upload.wikimedia.org/wikipedia/commons/5/53/OE-EMH_-_Socata_TBM960_-_Aerodrome_d%27Aubenas_dec_2024.jpg), [F-HAHF](https://upload.wikimedia.org/wikipedia/commons/0/0b/Daher_TBM_960_%28F-HAHF%2C_cn_1409%29_%2810-20-2022%29.jpg) et [au salon EBACE 2023](https://upload.wikimedia.org/wikipedia/commons/1/17/EBACE_2023%2C_Le_Grand-Saconnex_%28EB237651%29.jpg), [N330KT](https://upload.wikimedia.org/wikipedia/commons/9/91/Daher_TBM_960_%28N330KT%2C_cn_1524%29_%284-9-2024%29.jpg), [N961PG](https://upload.wikimedia.org/wikipedia/commons/8/8c/Daher_TBM_960_%28N961PG%2C_cn_1523%29_%284-13-2024%29.jpg), [N960DH](https://upload.wikimedia.org/wikipedia/commons/e/e1/Daher_TBM_960_%28N960DH%2C_cn_1468%29_%287-29-2023%29.jpg), [N4MD](https://upload.wikimedia.org/wikipedia/commons/4/40/Daher_TBM_960_%28N4MD%2C_cn_1469%29_%2811-9-2024%29.jpg)
- [Reportage dans l'usine de Tarbes](https://thegoodlife.fr/the-good-factory-daher-entre-histoire-et-innovation/) (cellule nue)
- Vidéos : [portes et escaliers](https://www.youtube.com/watch?v=-LVYY-tjs-k), TBM 850 sur vérins (vitesse du train), TBM 900 (fond du puits) ; photos de pièces déposées de TBM 700
- [AOPA, photo du TBM 960 modèle 2024 vu de face](https://www.aopa.org/-/media/Images/AOPA-Main/News-and-Media/Publications/Pilot-Magazine/2024/2411/Turbine/24_TBM_960_05.jpg)
- [Pratt & Whitney Canada, dossier de presse PT6E-66XT](https://www.rtx.com/fr/prattwhitney/lp/pt6e-66xt-engine-press-kit)
- [Daher, annonce du TBM 960 modèle 2024 et de son phare](https://daher.com/en/dahers-latest-tbm-960-version-makes-its-u-s-air-show-debut-at-the-2024-sun-n-fun-aerospace-expo/)
- Hartzell, [manuel 486](https://hartzellprop.com/MANUALS/486-0000-A.pdf) et manuel 480
- [Batterie Concorde RG-380E/44, dimensions](https://ww2.txtav.com/Parts/PartSearch/PartsDetail/RG-380E-44)
- Groupe de parc : planches du dossier « GPU-Raystudio-4K » ; normes de la prise [MS3506](https://everyspec.com/MS-Specs/MS3/MS3000-MS3999/download.php?spec=MS3506C.014682.PDF) et de la fiche [MS25488](https://everyspec.com/MS-Specs/MS2/MS25000-MS25999/download.php?spec=MS25488F.014684.PDF) ; [ITW GSE](https://itwgse.com) pour l'intérieur
- Cales : [fiche du produit](https://tarmac-equipements.fr/produit/paire-de-cales-avion-en-caoutchouc-noir-30-cm-77-kg/), photos des TBM 960 [N960SA](https://www.flickr.com/photos/jersey-airport/52694295819/) et [D-FOXX](https://www.flickr.com/photos/markp51/55371983211/), et [documentation officielle des cales](https://docs.flightsimulator.com/msfs2024/retail/models-and-textures/modeling/aircraft/airframe/covers-chocks-and-pins/)
- [Documentation du SDK MSFS 2024](https://docs.flightsimulator.com/msfs2024/retail/)
