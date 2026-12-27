# Assemblage de la refonte : ordre des étapes (commencé le 25/12/2026 à 3 h 32)

T = `H:/TBM 980/TBM 960/TBM projet tempo`. Tout se fait dans la copie de travail `T/refonte/avion` (et `T/refonte/atelier` pour ailes, trains principaux, cales), jamais dans `T/avion` ni dans le jeu avant l'étape 8. Chaque étape a sa preuve ; on ne passe à la suivante que si elle est bonne.

## Comment lancer (ajouté le 25/12 par l'équipe « raccords »)
Un seul programme fait les étapes 0 à 6 : `refonte/outils/assemblage.sh`.
```
S="H:/TBM 980/TBM 960/TBM projet tempo/refonte/outils/assemblage.sh"
bash "$S" liste          # les 39 étapes et celles qui sont faites
bash "$S" 0              # contrôles d'entrée, copie de sûreté, retouches gardées : AVANT toute pose
bash "$S" 1.4            # une seule étape ; « 1 » tout le chapitre ; « 1 reprend » saute ce qui est déjà réussi
bash "$S" 1.9 essai      # une pose sans rien écrire (1.9, 2.2, 2.7, 2.9, 3.3, 3.7)
```
- Il s'arrête au premier échec. Journal de chaque étape : `refonte/assemblage/journaux/<n>.log` ; suite des étapes : `assemblage.log`.
- Tout se fabrique dans `refonte/assemblage/`. La pose met d'abord de côté chaque fichier remplacé (`refonte/assemblage/remplaces`, et `refonte/avion/avant_moteur_<date>` pour le moteur). La copie de sûreté des modèles et des réglages est dans `refonte/assemblage/avant`.
- **`admis=NOM,NOM`** : à donner quand une équipe a retiré exprès un nœud ou une animation, ou changé exprès un comportement. Sans cela, la preuve s'arrête : c'est voulu. Le redonner à l'étape 6.8.
- **Sans `reprend`**, une étape demandée est refaite en entier, cuissons comprises (plusieurs heures pour 1.4 et 2.1). Après un arrêt, ajouter `reprend` : les planches déjà cuites sont gardées.
- Refaire une étape rend périmées celles qui en dépendent ; `reprend` les refait. Il ne voit pas une source changée : redemander alors l'étape par son numéro.
- **Essai rapide** (`ATLAS=1024`) : toujours dans un autre `base=`. Un dossier ne garde qu'une définition, et un essai n'est jamais posé dans `refonte/avion/projet`.
- Essai ailleurs que dans la copie de travail : `projet=<dossier> base=<dossier>`. Tout doit être dans `refonte`. La version stable est refusée, même par un chemin relatif ou un lien.
- Ce qui a été essayé, et ce qui ne l'a pas été : `raccords/COMPTE_RENDU.md`. **Aucune étape Blender n'a encore été lancée par ce programme.**

## 0. Entrée
Étapes 0.1 et 0.2.

Les zones suivantes ont rendu leur `COMPTE_RENDU.md` et leur `avant_apres.jpg` (lus et ouverts par le coordinateur) :
- [ ] portes : porte_cabine, porte_pilote, escalier_coffre
- [ ] moteur : barre_capot, tuyaux, cables_moteur, chaine_moteur (commande `outils/moteur_final.sh`)
- [ ] trains : train_avant, train_principal, helice_cales_tablette
- [ ] extérieur : peaux_vitrages, empennage_equipements, ailes
- [ ] cabine : sieges, cabine_parois, cabine_meubles
- [x] découpe en quatre modèles (`decoupe/COMPTE_RENDU.md`)
- [ ] Guinault : `atelier/gb23` (assemblage, `MECANIQUE.md`, contrôle)
- [ ] contre-examens 1 et 2 lus, corrections reportées

## 1. Fuselage
Étapes 1.1 à 1.9. Le dossier de fabrication est `refonte/assemblage/fus`.
1. Dessiner les étiquettes (`dessiner_fus.py`) et construire tous les modules (1.1) : `outils/construire_tout.py`, trois places.
2. Faces jamais vues : `outils/faces_vues.py <modules> <vues.npz> fils=6` (30 à 35 min seul), puis réunion `construire_fus.py … pieces= vues=`.
3. Cuire et peindre ABFQDCGPTS (jamais les lettres par défaut de la chaîne), 4096, ombres portes ouvertes et fermées comme aujourd'hui.
4. Étiquettes redessinées et rangées sur leur planche ; 1.5 s'arrête si une étiquette construite n'a pas de dessin. `f_finit`, `f_exporte` (quatre modèles), `verifier_export_fus.py` (1.5 à 1.7). Ce contrôle ne vaut que juste après l'export : `paquet.py` change ensuite l'écriture des câbles et la mesure devient fausse.
5. Contrôles : `controle_fus.py`, collisions, trous à tous les niveaux, animations identiques (`compare_modeles.py`) ; 1.8 ne lance que `controle_fus.py`, le reste se fait à la main. Pose et preuve que rien n'est perdu : 1.9.

## 2. Moteur, capot, hélice, train avant
Étapes 2.1 à 2.9. `outils/moteur_final.sh <dossier>` ; chaîne du train avant (étiquettes dessinées en 2.3 ; 2.6 met `TBM960_FUSELAGE.blend` à côté du train, sans quoi le ventre provisoire resterait sous la vraie peau ; tout export du train fait à la main doit avoir ce fichier à côté de lui) ; hélice d'après `helice_cales_tablette/COMPTE_RENDU.md`. Joint de peau capot / fuselage à z −1,88 en rayures de reflet.

## 3. Ailes, trains principaux, cales
Étapes 3.1 à 3.7.
- `integration_ailes.py` et `ailes_paquet.py` ont été faits une fois pour toutes : **ne pas les relancer**. L'étape 3.5 vérifie seulement que les quatre modules sont déclarés.
- `allonger_trappes.py` concerne le train avant : il est relancé en 2.6 et en 6.1, sans effet si les trappes ont déjà leur longueur.

## 4. Groupe de parc
L'étape 4.1 refuse tant que `atelier/gb23/assemble.sh <projet>` n'existe pas : il reste à écrire par l'équipe du Guinault.

Remplacer le module `attachments/Rays/TBM960_Groupe_Parc` par le Guinault (modèle, textures, comportements, son, textes). L'ancien reste dans `T/refonte/ancien_groupe_parc/`. Fichiers à reprendre : liste dans `pause_2412/memoire_technique.md`.

## 5. Textures
Étapes 5.1 à 5.3.
Tailles économes (voir `CAHIER_REFONTE.md`), drapeaux de qualité, tuiles et bandes communes (`TBM960_BANDES`, `_TOLE`, `_DETAIL_*`, `_MOQUETTE`, `_CARBONE`), poids total ≤ 1 100 Mo, visée 1 065, avec le cockpit fini (5.3 refuse au-dessus de 1 100 et signale au-dessus de 1 065).
Livrées : neutre, cône noir, noir intégral (chaînes de peinture), puis Raystudio N530VX : étape 5.2, avec les outils adaptés `refonte/livree/outils` (`livree.py` puis `pose.py`). Ne plus employer `T/livree_rs/outils` (il lit la version stable) ni `essai_2312/livree_060.py` (il écrit à travers les liens physiques).

## 6. Étapes d'après export
Étapes 6.1 à 6.8, dans cet ordre :
1. **6.1** : `retouches.py pose` (comportements ajoutés à la main à l'hélice, au capot et au moteur, que l'export effacerait), `allonger_trappes.py`, `lisse_metal.py`.
2. **6.2** : règle de lumière de la tablette. Elle est aussi dans la source `tablette/src/comportement.py`.
3. **6.3** : réglages coupés en quatre, extraits d'intégration.
4. **6.4 et 6.5** : `paquet.py` deux fois (allègement, anneaux, effets, films, étiquettes au loin, câble, issue, champ des peaux, plein format, `grain_force.py`, ressorts, qualité, verres, modèles du jeu). Le second passage ne doit rien changer.
5. **6.6** : `verifier_integration.py`. **6.7** : textures, noms, caméras. **6.8** : comparaison avec la copie de sûreté.

`vernis.py` est ABANDONNÉ après l’essai en jeu du 25/12 (le noir devient gris) : 0.1 refuse s'il est appelé quelque part. Dates des `.xml` des modèles espacées de 2 s (fait par `paquet.py`).

**Quand on retouche à la main un `.xml` de l'hélice, du capot ou du moteur** : lancer ensuite `retouches.py fige <projet> force`, sinon la retouche sera perdue à l'export suivant. Mieux : l'écrire dans `comportements.py`.
**Quand `comportements.py` change** : rien à lancer. L'étape 0.2 dit « A VOIR » pour chaque comportement que le prochain export apportera ; un comportement modifié (pas ajouté) doit être donné dans `admis=`. Si ce comportement avait aussi été retouché à la main (`HELICE_REGIME`, `SYS_*`), la pose s'arrête : il faut choisir l'une des deux versions, comme le message l'explique.

## 7. Contrôle contradictoire
Trois relecteurs neufs : fichiers et noms ; images avant / après aux distances 1, 3, 13, 40 m ; mouvements et zones de clic. Corriger, recommencer jusqu'à zéro défaut bloquant.

## 8. Compilation, installation, jeu
Le jeu doit être fermé et la personne connectée à Xbox. Copie de sûreté de la 0.7.0 d'abord. Installer par l'onglet « Installation TBM 960 ». Essai en jeu : portes, escalier, coffre, capot, issue, volets, trains, hélice, feux, Guinault branché, tablette, vol court ; images par seconde avant et après, même endroit, même météo.

## Décision mémoire et matières (coordinateur, 25/12, 9 h 20)
- L'avion entier arrive à environ 1 100 Mo d'images (calcul, 4096 affiché en entier). Plafond relevé à **1 100 Mo**, visée 1 065, **sans aucune perte visible** : le PBR 4K est la demande de l'utilisateur. Au réglage actuel du joueur, le jeu divise les images par deux dans chaque sens : environ le quart de ce poids.
- À faire à l'étape 5, chacune avec une image avant / après à 50 cm : carte métal-rugosité-ombre en 2048 pour les bandes, le dedans des portes, l'escalier et le coffre ; couleur de `TBM960_BANDES` dans un format plus léger ; les cartes du poste restent toutes en 4096. Si on voit une différence, on garde 4096.
- Matières : 99 avec la refonte, environ 76 après les fusions sûres (`raccords/FUSIONS_MATIERES.md`). Gain de vitesse presque nul : ne faire que les fusions sans risque pour l'allumage des lampes, les livrées et les transparences. 65 n'est plus un objectif ; on juge aux images par seconde mesurées en jeu.

## Immatriculation (utilisateur, 25/12, 9 h 45)
- Tout numéro affiché suit celui que le joueur entre dans le menu du jeu. Le panneau `Registration_Number` et la section `[VPainting]` de `panel.cfg` doivent se trouver dans le même module depuis la découpe du fuselage en quatre : à contrôler avant de compiler, puis en jeu.
- Exception actuelle : la livrée `Raystudio_N530VX` a son numéro dessiné dans l'image et rend le texte du jeu transparent.
