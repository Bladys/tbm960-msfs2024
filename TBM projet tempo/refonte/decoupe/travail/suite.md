## Ce qui a été fait, point par point

1. **Quatre modèles en une exécution** (`exporter_fus.py`). La répartition tient dans une seule table, `src/decoupe.py`, lue par l'exporteur, les contrôles, les étapes après export et le paquet : une pièce mobile suit la commande qui l'anime, une pièce fixe suit son module. Aucune liste de noms de pièces. `fuselage.json` et `feux.json` gardent leur contenu ; chaque feu a en plus son module.
2. **Niveaux de détail.** Niveau 0 complet sans les faces jamais vues ; niveaux 1 à 3 allégés d'un seul coup par module, à l'erreur la plus petite, avec un outil écrit pour cela (`src/reduction.cs`, `src/loin.py`). Au niveau 3, les marches du pilote et les corps des vérins restent mobiles, et une pièce rare à l'image mais grande (le sac rouge de la soute) n'est plus retirée. Dernier niveau : une coque fermée des trois modules du dehors, coupée aux limites communes, donc sans trou ni fente ; vitres peintes en noir ; antennes absentes ; portes fermées.
3. **Sommets.** De 0,98 à 0,95 sommet par triangle au niveau 0 (le 1,08 du cahier était celui de l'avion entier). L'objectif de 0,75 n'est pas atteignable à l'export : les seuls îlots d'image imposent 0,85, les arêtes vives font le reste. Il faut le gagner dans les pièces, d'abord `MP_HAUT_MESH` (1,23), `ESCALIER_MESH` (1,13) et `PORTES_MESH` (1,09) : moins d'îlots, coutures posées sur les arêtes vives.
4. **Étapes après export.** Toutes lisent `decoupe.py` ; un second passage de `paquet.py` ne change aucun fichier.
5. **Paquet.** `attached_objects.cfg` des deux variantes identiques octet pour octet ; `systems.cfg`, effets, immatriculations et `texture.cfg` coupés par module ; textures toujours dans `TBM960_Fuselage/texture`.
6. **CABINE_PARE_SOLEIL.** L'étape perdue est bien `essai_2312/poste_060.py` : elle a sorti 13 pièces (9 796 triangles) vers TBM960_POSTE. L'exporteur les écarte maintenant lui-même à tous les niveaux, d'après `src/poste_simple.json`.
7. **Comportements.** Les 18 composants d'aujourd'hui, retouches comprises, répartis sans perte.

## Réponses aux messages du coordinateur

- **Cabine en quatre modules, planches C, G, S, K.** L'exporteur accepte le module `cabine` seul (maître d'aujourd'hui) ou les quatre (`jeux_fus.MODULES_CABINE`, `o["dedans"]`, `CABINE_PLAFONNIERS`).
- **`faces_vues` = 1.** Aucun calcul de visibilité, toutes les faces gardées au niveau 0. Une pièce absente ne gêne pas.
- **Planche F.** Rien n'est écrit en dur : les listes viennent de `jeux_fus.JEUX`.
- **Décalcomanies H et N.** Essayées avec `TOLE_JOINT` et `TOLE_RIVETS` : présentes aux niveaux 0, 1 et 2, jamais allégées, décollées de 0,4 mm en moyenne au niveau 1 et de 1,1 mm au niveau 2.
- **Essai d'ensemble.** Un maître composé avec dix modules déjà refaits (31 matières, toutes les planches sauf S et K) s'exporte et passe `verifier_export_fus.py`. Au niveau 0, PORTES y a 195 063 sommets : il resterait affiché jusqu'à 14 m en Medium. Limite à ne pas dépasser pour tenir 13 m en Medium : 214 000 sommets. Dans cet essai, la soute avant laisse voir au travers, au niveau 0 aussi : à regarder à l'assemblage du module coffre.
- **Seuil de 155,1.** Voir le calcul plus haut.
- **Dix noms.** Neuf sont dans PORTES, `KARMAN_PORTE_OXY_MESH` est dans FUSELAGE ; contrôle permanent `verifie_noms.py`.
- **`paquet.py` et `exporter_fus.py`** ne sont plus en travaux chez moi.

## Ce qui reste, ce qui est incertain

- Rien n'est vu dans le jeu. À y vérifier d'abord : clics sur les portes, câbles, éclairages des portes, distance réelle de chaque changement de niveau (Debug LODs), fuites de lumière par les faces retirées, fluidité.
- La règle « taille mesurée sur le dernier niveau » a été vue dans le jeu sur le poste de pilotage, pas sur un module extérieur.
- Le dernier niveau a deux ou trois matières, pas une : la tôle et les lampes, qui doivent s'allumer de loin. Une porte ouverte y paraît fermée (au-delà de 234 m en Medium).
- L'exporteur ignore les réglages par pièce `niv`, `part1` à `part3`, `petit1`, `garde` et `coutures` de `CONTRAT.md`.
- À refaire sur le fichier maître définitif : `tout.sh` entier.

## À reporter dans des fichiers que je n'ai pas touchés

- `livree_rs/outils/avion.py` (`MODULES`) et les filtres de modules de `peintre.py`, `livree.py`, `carte.py`, `amas`, `barre`, `blancs_noeuds`, `cotes_uv`, `eclat`, `filet`, `grille`, `grille_niv`, `ou_blanc`, `ou_uv` : ajouter `TBM960_EMPENNAGE`, `TBM960_PORTES`, `TBM960_CABINE`.
- `cockpit_d/integration/outils/lampes.py`, ligne 41 : les feux `CABINE_FEU_POSTE_D/G` et `CABINE_FEU_ACCES_D/G` sont maintenant dans `TBM960_Cabine/config/systems.cfg`.
- `tablette/integre_tablette.py`, étape 2 : inutile, la fente est taillée par l'exporteur ; suivre `src/fente_tablette.py` si le boîtier bouge.
- **Fiches de texture partagées.** L'exporteur officiel réécrit les `.png.xml` qui diffèrent des siennes, et ces fichiers sont liés en dur entre `refonte/avion/projet/texture` et tous les essais. Mon essai de 05:08 a ainsi remis à zéro sept fiches communes ; je les ai rétablies aussitôt. `exporter_fus.py` protège maintenant toutes les fiches et `paquet.py` remet la haute qualité ; les autres exporteurs (train, moteur) n'ont pas cette protection.

## Relancer

```
bash "H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/tout.sh"           export, contrôle, paquet deux fois, preuves, ce compte rendu
bash "H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/tout.sh" paquet    sans l'export
bash "H:/TBM 980/TBM 960/TBM projet tempo/refonte/decoupe/tout.sh" preuves   comparaisons, trous, images
```

Il s'arrête au premier contrôle en échec ; journaux dans `refonte/decoupe/journaux`.

## Fichiers modifiés

Dans `refonte/avion/src` : `decoupe.py`, `loin.py`, `reduction.*`, `seuils.py`, `sommets.py`, `poste_simple.json`, `fente_tablette.py` (nouveaux) ; `paquet.py`, `plein_format.py`, `films.py`, `anneaux.py`, `etiquettes_loin.py`, `cable_suspendu.py`, `baie_issue.py`, `vues.py`, `rayons.*`, `collisions/volumes.py`, `verifier_accord_textures.py`, `verifier_integration.py` ; dans `src/fuselage` : `exporter_fus.py`, `comportements_fus.py`, `verifier_export_fus.py`. Dans `refonte/avion/projet` : `model/`, `model_jeu/`, `paquet/`, `feux.json`, `fuselage.json`.

## À effacer un jour, avec précaution

`refonte/decoupe/projet`, `projet_tole` et `projet_futur` sont des essais. Le premier contient cinq **jonctions vers les vrais dossiers de textures** : les retirer d'abord une à une, jamais d'effacement récursif. Restent aussi `refonte/decoupe/projet/tmp_15544`, `tmp_46476` et `travail/reduction_46912_e.bin` : un contrôle de sécurité a refusé leur effacement, je n'ai pas insisté.
