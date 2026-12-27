# TBM 960 pour MSFS 2024 : nez et train avant

Hélice avec son mécanisme de calage et son cône séparé, moteur PT6E-66XT avec son entourage, capot avec la prise d'air et les deux échappements, train avant complet avec tout son mécanisme.

**Le paquet est compilé.** Le compilateur du SDK (version 1.8.1) l'a construit sans erreur, et les fichiers produits ont été contrôlés un par un.

Rien n'a encore été essayé dans le simulateur : les contrôles portent sur les fichiers, les formes et les mouvements. La liste des points à regarder au premier vol est plus bas.

## Essayer le paquet

1. Copier le dossier `paquet\Packages\rays-aircraft-tbm960-nez` dans le dossier `Community` de MSFS 2024, simulateur fermé.
2. Choisir l'avion : constructeur Daher, TBM 960, version « Nez et train avant ». Deux livrées en plus : « Capot blanc » et « Cone poli ».
3. Partir de préférence d'une **piste** : le moteur doit déjà tourner. S'il s'arrête, Ctrl+E le relance.
4. Depuis un parking, le vol commence à pied : Maj+C pour prendre les commandes, puis Ctrl+E.
5. Rester en vue extérieure : il n'y a ni cabine, ni ailes, ni son.

| À essayer | Comment |
|---|---|
| Portes du capot | au sol, moteur arrêté (Ctrl+Maj+E) : clic sur une porte |
| Bouchon d'huile | clic, porte gauche ouverte à fond |
| Rentrée du train | **en vol**, touche G : au sol, la rentrée est bloquée comme sur l'avion |
| Direction de la roue | au sol, palonnier : 20° de chaque côté, comme sur l'avion ; le modèle peut tourner jusqu'à 28°, la limite au remorquage |
| Phare du train | commande des feux de roulage ou celle des phares d'atterrissage : l'avion n'a qu'un inverseur pour tout |
| Calage des pales | inversion au sol, puissance, et drapeau (commande `TOGGLE_FEATHER_SWITCHES` à associer à une touche). Le levier d'hélice n'a pas d'effet visible : le régime est toujours régulé à 1 925 tr/min |

Ne jamais enregistrer `model.cfg` ni `flight_model.cfg` depuis les éditeurs du simulateur, et revenir au menu principal avant de recompiler.

### À regarder au premier essai

- L'avion est dans la liste, et le vol se charge.
- Les roues touchent le sol : le train avant est dessiné, les deux roues principales ne le sont pas encore.
- Le sens du calage : en passant au drapeau, les pales doivent s'effacer dans le vent.
- Le clic sur les portes et le bouchon. S'il ne prend pas bien, ajouter un maillage de collision invisible.
- La jambe du train : les trappes s'ouvrent, la jambe descend et se verrouille, l'amortisseur s'enfonce au toucher.
- Le phare : les huit optiques s'allument, et le faisceau suit la jambe.
- La fenêtre des moteurs du mode développeur : `InletCover` doit rester à 0.
- Les vues extérieures 12 et 19 doivent être identiques. Sinon :
  - seule la 19 est bien placée : dans `cameras.cfg`, mettre `Origin = "Center"` aux caméras 12 à 18, et recopier dans `InitialXyz` la position « Avion » écrite dans leur commentaire ;
  - seule la 12 est bien placée : supprimer la caméra 19.
- Le comportement de l'hélice en vol : la documentation n'accepte que 2, 3 ou 4 pales, donc `propeller_blades = 4`. Le modèle en a bien 5.

### Durée de manœuvre du train

Le manuel du TBM 960 ne la donne pas. Le paquet utilise 5,4 s pour la sortie et 5,6 s pour la rentrée, mesurées sur une vidéo de TBM 850 sur vérins. Le manuel du TBM 980 annonce environ 35 s pour la séquence complète. Pour changer : `common\config\flight_model.cfg`, lignes `point.0` à `point.2`, douzième et treizième valeurs.

## Recompiler

```powershell
powershell -ExecutionPolicy Bypass -File "H:\TBM 980\TBM 960\paquet\compiler.ps1"
```

Le script copie le projet dans un dossier au chemin sans espace (le compilateur échoue sinon ; c'est `tbm960_compilation`, dans le dossier temporaire de Windows, qu'on peut effacer ensuite), lance le compilateur du SDK, attend la fermeture du simulateur, contrôle le résultat et le recopie dans `paquet\Packages`. Le simulateur doit être fermé avant de commencer.

Une petite fenêtre Xbox « Microsoft Flight Simulator 2024 » s'ouvre au début. Si elle reste sur « Connexion en cours... », rien ne se compile et le script s'arrête tout seul au bout de deux minutes et demie. Il faut alors se connecter dans cette fenêtre, ou la fermer, puis relancer.

- Les fichiers de `paquet\PackageSources` sont remplis par `source\paquet.py`, qui décale aussi leurs dates : le compilateur tire l'identifiant des animations de la date du fichier XML, à la seconde près.
- La silhouette de l'avion dans les menus (`thumbnail_shape.png`) manque encore. Elle se fait dans le simulateur, mode développeur, outil Aircraft Capture Tool, type TopLeft, 1920 × 1080 ; l'image va dans `common\thumbnail`, puis il faut recompiler.

## Contenu

| Élément | Rôle |
|---|---|
| `VISIONNEUR_TBM960_HELICE.html` | visionneur 3D : un seul fichier, à ouvrir dans un navigateur, sans connexion |
| `paquet\` | projet du SDK, script de compilation et paquet compilé |
| `TBM960_ENSEMBLE.blend` | hélice, moteur, entourage, capot et train assemblés |
| `TBM960_HELICE.blend`, `TBM960_MOTEUR.blend`, `TBM960_TRAIN.blend` | modèles de travail |
| `TBM960_HELICE_EXPORT.blend`, `TBM960_MOTEUR_EXPORT.blend`, `TBM960_TRAIN_EXPORT.blend` | niveaux de détail, prêts pour l'exporteur du SDK |
| `model\` | glTF et XML pour MSFS 2024 |
| `texture\`, `texture.BLANC_NEUTRE\`, `texture.CONE_POLI\` | textures et deux variantes |
| `integration\` | extraits de configuration (hélice, moteur, capot, train avant et son phare), pour monter ces modèles sur un autre avion |
| `rendus\` | images |
| `source\` | scripts qui ont tout construit, et contrôles |

Dans `TBM960_ENSEMBLE.blend`, l'objet `COMMANDES` ouvre les portes et le bouchon d'huile (0 à 100), fait tourner l'hélice (degrés) et manœuvre le train. Le calage des pales suit la ligne de temps : image = 90 moins l'angle, donc 70 pour le petit pas, 4 pour le drapeau, 99 pour l'inversion maximale.

## Écarts connus

Une relecture du modèle face aux photos, faite pièce par pièce, a trouvé ces écarts. Ils seront corrigés dans la version suivante.

| Élément | Écart avec l'avion |
|---|---|
| Portes du capot | ouvertes à 105° au lieu d'environ 86° |
| Axe de l'hélice et du cône | droit, alors que celui de l'avion est tourné d'environ 3° vers la droite et 1° vers le bas |
| Cône | trop court de 3 cm ; fente avec le capot de 6 mm au lieu de 12 |
| Livrée du démonstrateur | cône noir : celui de cet avion est poli (livrée « Cone poli ») |
| Pales | bande métallique au dos qui n'existe pas, dégivreurs trop larges, bandes blanches du bout trop usées |
| Échappement gauche | trop bas d'environ 1 cm ; coudes des deux échappements un peu trop gros |
| Écopes de côté | lamelles à fleur au lieu d'être en retrait |
| Compartiment moteur | arêtes du caisson de batterie, plénum, colliers et gaines annelées : détails à reprendre |
| Train | bague et bloc noir au collier de la jambe, gaines rouges et attaches du fond du puits |

## Cotes

Unité de travail : le pouce. Origine de tous les modèles : le centre du plan de calage des pales, sur l'axe de l'hélice.

### Valeurs officielles

| Élément | Valeur | Source |
|---|---|---|
| Hélice | Hartzell 5D31-NK366B1 / 86DB01B, 5 pales, 91 in (2,311 m) | manuel d'information pilote (PIM) du TBM 960 |
| Calages à la station 30 in | petit pas 19,5°, drapeau 86,1°, inversion maximale -9,3° | PIM |
| Bride d'hélice | 3,66 in derrière le plan des pales, 8 boulons sur un cercle de 4,25 in | certificat EASA de l'hélice |
| Moteur | longueur 1 726,8 mm, diamètre 481,8 mm | certificat EASA IM.E.008 |
| Moteur modélisé | longueur 1 728 mm, diamètre 480 mm | mesuré sur le modèle |
| Rapport de réduction | 14,92 (29 843 tr/min de turbine pour 2 000 tr/min d'hélice) | certificat EASA IM.E.008 |
| Axe de la roue avant | 2,275 m derrière la référence de l'avion | manuels des TBM 900, 910 et 930 ; celui du 960 ne la donne pas |
| Empattement | 2,914 m | PIM |
| Pneu avant | 5.00-5, gonflé à 6,5 bar | PIM |
| Tige visible de l'amortisseur avant | au moins 57 mm réservoirs pleins, 63 mm à moitié, sans passagers ni bagages | PIM |
| Braquage | 20° au palonnier ; 28° au plus avec le freinage différentiel ou au remorquage | PIM |
| Garde de l'hélice au sol | 0,207 m au moins | PIM |

### Train avant

| Repère | Modèle | D'où vient la mesure |
|---|---|---|
| Angle de rentrée | 106,25°, vers l'arrière | photos en vol et encombrement du puits, estimé |
| Course de l'amortisseur | 5,0 in à détendre, 2,3 in à enfoncer depuis la position posée | tige visible du manuel, reste estimé |
| Trappes | 87° à gauche, 82° à droite, menées par la jambe | photos |
| Phare | 8 optiques, à 0,67 m du sol, 46 mm à gauche de l'axe | photos du modèle 2024 et vidéo |
| Intensité du phare | 136 295 cd au plus | Daher, annonce du modèle 2024 |

La cinématique est calculée, pas dessinée à la main : la jambe tourne, le vérin suit sa longueur, le galet mène l'arbre des trappes, les compas suivent l'amortisseur et la direction se débraye quand la jambe rentre. Contrôle fait sur tout le mouvement, capot compris : aucune pièce n'en traverse une autre. Un effleurement de 1 mm reste à l'amortisseur de shimmy, à fond de braquage.

Espaces mesurés sur le modèle : 14 mm entre le pneu et la fourche, 18 mm entre le pneu rentré et les trappes, mais seulement 1,2 mm entre le pneu rentré et la ferrure du vérin (à augmenter).

Derrière les trappes fermées, le logement reste ouvert sur environ 14 cm : c'est ainsi sur l'avion, et la roue rentrée se voit par là.

### Compartiment moteur

Les grosses pièces ont été placées d'après cinq images de la vidéo dont la position de caméra a été calculée. L'écart restant est d'environ 1 cm. Caisson de batterie : batterie Concorde RG-380E/44, environ 12 × 10,25 × 10,25 in, sous une feuille isolante gaufrée.

### Prise d'air

| Repère | Valeur |
|---|---|
| Ouverture | 18,7 × 6,0 in (476 × 152 mm) |
| Bord supérieur | creusé de 1,25 in au milieu |
| Lèvre | nez à 2,31 in derrière l'ancien bord du cône, 2,1 in de long |

Écart quadratique moyen entre les courbes retenues et les images : 0,10 in sur le bord de l'ouverture. Vue de face officielle : 18,4 × 6,0 in.

### Capot et échappements

`s` est la distance derrière le plan a = -3,85 in, `y` la hauteur par rapport à l'axe de l'hélice, en pouces.

| Repère | Photo officielle | Trois vues Daher | Retenu |
|---|---|---|---|
| Centre de la découpe d'échappement | s 14,43, y 0,12 | s 13,65 | s 14,2, y 0,12 |
| Rayon de la découpe | 4,26 | 4,43 | 4,33 |
| Bord arrière de l'écope | s 22,3 à 22,7, y -3,34 à -11,24 | s 22,4, y -3,5 à -11,4 | s 22,35, y -3,4 à -11,4 |
| Pointe de l'écope | s 7 environ | s 6,4 | s 6,95 |

- Capot : 1 754 mm de l'anneau avant au joint du fuselage, 1 308 mm de large à ce joint.
- Porte droite : plus courte d'environ 5,5 cm à l'avant que la gauche. Le joint avant des portes est en biais, vu de dessus.
- Échappement droit : environ 6 cm plus long et moins écarté que le gauche (20° au lieu de 28°), **à 3 cm près**.
- Entrée encastrée sous l'échappement droit : 14 à 17 cm plus en arrière qu'à gauche, bout avant arrondi.
- Ventre : arrondi à 5 mm près.
- Loquets : deux par porte ; le second est tourné d'un demi-tour.
- Sortie d'échappement gauche : 194 × 156 mm à l'intérieur, tronquée à l'arrière.
- Livrée : celle du démonstrateur TBM 960, tracée d'après des photos de l'avion.

### Ce qui est estimé

- Hélice : épaisseur et cambrure des profils, vrillage près du pied, contrepoids, contour du moyeu, cloisons, bague de dégivrage, ressort, détails de la fourche.
- Compartiment moteur : la place des équipements qu'aucune image ne montre en entier (démarreur, radiateur d'huile, EEC, boîtier d'allumage), et presque tout ce qui se trouve du côté droit.
- Échappement droit : sur les deux photos de ce côté, un cache rouge masque la sortie.
- Bouchon d'huile, son chemin d'ouverture, et tubes de réchauffage de la lèvre : principe officiel, dessin estimé.
- Marquage du côté droit du capot : symétrique du gauche.
- Train : les biellettes et leviers de direction, la loi des trappes, l'angle exact jambe rentrée, l'amortisseur de shimmy, l'attache arrière du vérin, l'arrière du phare et son câblage, le départ de la grosse gaine rouge vers le haut, la couleur des parois du puits. Le reste du fond du puits vient de vidéos de TBM 900, et plusieurs pièces de photos de pièces de TBM 700.
- L'intérieur du moteur n'est pas modélisé, sauf ce qui se voit par les échappements.

## Modèles et comportements

| Objet attaché | Modèle | Textures |
|---|---|---|
| `TBM960_Helice` | `TBM960_HELICE` | `TBM960_HELICE_*`, `TBM960_CONE_*` |
| `TBM960_Capot` | `TBM960_CAPOT` | `TBM960_CAPOT_*` (dont `CAPOT_INT`) |
| `TBM960_Moteur` | `TBM960_MOTEUR` | `TBM960_MOTEUR_*`, `TBM960_ALENTOUR_*`, `TBM960_TAMIS_*`, `TBM960_GAUFRE_*` |
| `TBM960_Train` | `TBM960_TRAIN` | `TBM960_TRAIN_*`, `TBM960_SOUTE_*`, `TBM960_ROUE_*` |

`TBM960_HELICE_INTERNE` contient le piston, le ressort et la fourche, cachés par le cône. Il ne sert que pour une vue d'entretien cône déposé ; il n'est pas dans le paquet.

| Action | Fonctionnement |
|---|---|
| Hélice | sous 20 tr/min, version détaillée au cône séparé ; au-dessus, version d'un seul maillage et d'un seul matériau, comme le SDK le demande |
| Calage | les pales suivent `PROP BETA` : petit pas, drapeau, inversion |
| Portes du capot | clic sur la porte, au sol et moteur arrêté ; ouverture, puis pose de la béquille, en 3,3 s au total |
| Bouchon d'huile | clic, porte gauche ouverte à fond ; la porte ne se referme que bouchon remis |
| Moteur | affiché seulement si une porte est entrouverte, ou en partie quand le train est sorti. `L:1:TBM960_MOTEUR_TOUJOURS_VISIBLE` à 1 le montre sans le capot |
| Train | une seule animation : la première moitié sort la jambe et les trappes, la seconde enfonce l'amortisseur |
| Roue | tourne avec la vitesse au sol ; version floue au-dessus de 400 tr/min |
| Phare | optiques, glace et faisceau suivent le circuit `CircuitPhareTrain` ; la commande des phares d'atterrissage est recopiée dessus |

Les comportements sont dans la balise `CompileBehaviors` des fichiers `model\*.xml`, écrits par `source\comportements.py`. Le compilateur du SDK les accepte tels quels. S'ils ne réagissaient pas dans le simulateur, remplacer `CompileBehaviors` par `Behaviors` : ils seront alors lus au chargement.

### Monter ces modèles sur un autre avion

1. Copier les modèles avec leurs textures dans le projet (adapter le chemin et le nom de société) :

   ```powershell
   & "H:\TBM 980\TBM 960\integration\creer_les_attachments.cmd" "D:\MonProjet\PackageSources\SimObjects\Airplanes\MonTBM960" MaSociete
   ```

2. Recopier `integration\attached_objects_avion.cfg` dans le `config\attached_objects.cfg` de l'avion et y remplacer `MonTBM960` et `MaSociete`.
3. Recopier les lignes de `integration\engines_helice.cfg` dans la section `[PROPELLER]` de `engines.cfg`. Chaque valeur y est marquée officielle, calculée ou à régler.
4. Pour le train : `integration\train_flight_model.cfg` (point de contact de la roue avant), `integration\train_systems.cfg` et `integration\TBM960_PHARE_TRAIN.fx` (phare et ses deux circuits).
5. Placer les objets avec Live Edition. Départ calculé : 1,10 m derrière la référence de centrage officielle, à 5 cm près. Les quatre objets gardent toujours les mêmes valeurs.
6. Pour la visite prévol, `integration\navigation_graph_preflight_extrait.cfg` donne les noms à relier aux portes et au bouchon.

## Textures et livrées

Trois images par jeu : `ALBD` (couleur), `COMP` (occlusion, rugosité, métal), `NORM` (relief, convention DirectX).

| Jeu | Taille | Contenu |
|---|---|---|
| `TBM960_CAPOT` | 4096 | extérieur du capot, lèvre, échappements |
| `TBM960_CAPOT_INT` | 2048 | intérieur du capot |
| `TBM960_MOTEUR` | 4096 | moteur |
| `TBM960_ALENTOUR` | 4096 | équipements, gaines, structure |
| `TBM960_TAMIS` | 512 | tamis d'entrée d'air, avec transparence |
| `TBM960_GAUFRE` | 512 | feuille isolante gaufrée du caisson de batterie |
| `TBM960_HELICE` | 4096 | pales et mécanisme |
| `TBM960_CONE` | 2048 | cône |
| `TBM960_TRAIN` | 4096 | jambe, compas, vérin, direction, phare |
| `TBM960_SOUTE` | 4096 | puits, structure tubulaire, trappes |
| `TBM960_ROUE` | 2048 | pneu, jante, roue floue |

Pour peindre une livrée, partir de `texture.BLANC_NEUTRE\TBM960_CAPOT_ALBD.png` pour le capot et de `texture.BLANC_NEUTRE\TBM960_SOUTE_ALBD.png` pour le dessous et l'extérieur des trappes du train. Les deux côtés du capot ont chacun leur place : peau dans la moitié haute, nez en haut, côté gauche de l'avion à gauche de l'image, 25,5 pixels par pouce.

`texture.CONE_POLI\` donne un cône poli à la place du cône noir.

## Niveaux de détail

Triangles par niveau, avec le seuil d'affichage en % de la hauteur d'écran :

| Modèle | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Hélice (les deux versions) | 93 048 (60) | 35 631 (25) | 9 634 (8) | 3 052 (2) | 180 (0) |
| Capot | 105 241 (45) | 39 248 (18) | 10 473 (7) | 1 029 (2) | 354 (0) |
| Moteur | 539 161 (70) | 59 262 (36) | 20 858 (13) | 4 249 (3,5) | 82 (0) |
| Train avant | 185 537 (60) | 57 249 (28) | 12 828 (8) | 3 576 (2,5) | 1 362 (0) |

Le simulateur relève lui-même ces seuils selon le nombre de sommets de chaque niveau. Le premier niveau du moteur en a 614 453 : il ne s'affiche que de très près, portes ouvertes. Pour le train, les seuils réels sont d'environ 93, 28, 8 et 2,5 % de la hauteur d'écran en réglage High.

## Nœuds utiles

- `TBM960_HELICE` : `PROP_DETAIL` (avec `CONE_HELICE`, le cône séparé) et `PROP_ROTATION` ; animation `PROPELLER_PITCH`.
- `TBM960_CAPOT` : `CAPOT_FIXE` et `CAPOT_FIXE_2`, `PORTE_G`, `PORTE_D`, `TIRANT_G`, `TIRANT_D`, `TIGE_G`, `TIGE_D`, `AMORCE_FUSELAGE` (bande de raccord au fuselage) ; animations `CAPOT_PORTE_G`, `CAPOT_PORTE_D`.
- `TBM960_MOTEUR` : `ARBRE_HELICE`, `COMPARTIMENT_MOTEUR` (masqué capot fermé), `MOTEUR_PUITS` (ce qui se voit par le puits du train, trois maillages), `MOTEUR_OUVERTURES` (ce qui se voit par la prise d'air et les échappements), `BOUCHON_HUILE`, `ATTACH_POINT_Oil_Dipstick` ; animation `MOTEUR_BOUCHON_HUILE`. Les nœuds terminés par `_2` ou `_3` sont la suite du même maillage : le format limite chaque maillage à 65 535 sommets.
- `TBM960_TRAIN` : `TRAIN_MECANISME`, un nœud `TRAIN_...` par pièce mobile, `ROUE_DETAIL`, `ROUE_FLOUE`, `PHARE_TRAIN_DIODES`, `PHARE_TRAIN_LUMIERE`, `VENTRE_ARRIERE_MESH` (morceau de ventre provisoire) ; animations `TRAIN_AVANT`, `TRAIN_AVANT_DIRECTION`, `TRAIN_AVANT_ROUE`.

## Modifier ou reconstruire

Les scripts demandent Blender 5.2, l'exporteur du SDK MSFS 2024 et, pour les textures et les contrôles, Python avec `numpy`, `pillow` et `scipy`. La commande exacte est en tête de chaque fichier de `source\`.

| Étape | Hélice | Moteur et capot | Train avant |
|---|---|---|---|
| Cotes | `cotes.py` | `cotes_moteur.py` | `cotes_train.py` |
| Géométrie | `construire.py` | `construire_moteur.py` | `construire_train.py`, `pieces_train_*.py` |
| Étiquettes | dans `peindre.py` | `decors.py`, avant la construction | `dessiner_train.py`, avant la construction |
| Cuisson des textures | `cuire.py` | `cuire_moteur.py` | `cuire_train.py` |
| Peinture | `peindre.py` | `peindre_moteur.py` | `peindre_train.py`, `patine.py` |
| Modèle de travail | `finaliser.py` | `finaliser_moteur.py` | `finaliser_train.py` |
| Export MSFS | `exporter.py` | `exporter_moteur.py` | `exporter_train.py` |

Ensuite : `assembler.py`, `visionneur_donnees.py` puis `visionneur.py`, et `rendre.py` ou `rendre_train.py` pour les images.

Contrôles : `verifier_export.py`, `verifier_export_moteur.py`, `verifier_export_train.py`, `verifier_integration.py`, `verifier_paquet.py`, `verifier_trous.py`, `verifier_mouvements.py`, `verifier_assemblage.py`, `controle_train.py`, `collisions_train.py`.

- L'exporteur du SDK (8.4.1) s'arrête si Perforce n'est pas installé. `source\msfs.py` contourne ce défaut pendant l'export, sans modifier le SDK.
- Un export lancé à la main depuis Blender garde les comportements mais efface les commentaires des XML. `comportements.py` les remet.

## Sources

- [Vidéo de référence, visite avant vol du TBM 960](https://www.youtube.com/watch?v=V0XP2xJzegQ&t=1108s) (compartiment moteur 14:14 à 15:10, porte fermée 15:46, prise d'air 18:16, train 18:04, sortie d'échappement 19:31) et images fournies
- [Daher, page TBM 960 : trois vues et photos](https://www.tbm.aero/page/tbm960) et [tubes d'échappement du catalogue](https://www.tbm.aero/upgrade-catalog/upgrade/fiche/31)
- [Daher, manuel d'information pilote du TBM 960](https://www.tbm.aero/medias_front/documents/153549PIM-TBM-960.pdf), et manuels des TBM 900, 910, 930 et 980 publiés par Daher (place de la roue avant, durée de manœuvre du train)
- [AOPA, photo du TBM 960 modèle 2024 vu de face](https://www.aopa.org/-/media/Images/AOPA-Main/News-and-Media/Publications/Pilot-Magazine/2024/2411/Turbine/24_TBM_960_05.jpg), et photos des TBM 960 N961PG et F-HAHF sur Wikimedia Commons
- Vidéos de TBM 850 sur vérins (vitesse du train) et de TBM 900 (fond du puits), photos de pièces déposées de TBM 700 (fonderie de la jambe)
- [Pratt & Whitney Canada, dossier de presse PT6E-66XT](https://www.rtx.com/fr/prattwhitney/lp/pt6e-66xt-engine-press-kit)
- [Daher, annonce du TBM 960 modèle 2024 et de son phare](https://daher.com/en/dahers-latest-tbm-960-version-makes-its-u-s-air-show-debut-at-the-2024-sun-n-fun-aerospace-expo/)
- [EASA, certificat de type IM.E.008, qui couvre le PT6E-66XT](https://www.easa.europa.eu/en/downloads/7787/en) et [certificat de l'hélice](https://www.easa.europa.eu/en/downloads/22165/en)
- Hartzell, [manuel 486](https://hartzellprop.com/MANUALS/486-0000-A.pdf) et manuel 480
- [Batterie Concorde RG-380E/44, dimensions](https://ww2.txtav.com/Parts/PartSearch/PartsDetail/RG-380E-44)
- [Documentation du SDK MSFS 2024](https://docs.flightsimulator.com/msfs2024/retail/)
