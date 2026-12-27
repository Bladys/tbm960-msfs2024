# Livrée Raystudio N530VX : outil adapté aux nouveaux modèles (25/12/2026)

L'outil adapté est dans `refonte/livree/outils`. C'est une copie : l'ancien (`livree_rs/outils`) n'a pas changé. Il lit `refonte/avion/projet` (modèles et images). Il écrit seulement dans `refonte/livree`, sauf deux scripts qui écrivent dans le projet : `pose.py` et `cone_noir.py`.

## 1. La commande à lancer à l'assemblage

    bash "/h/TBM 980/TBM 960/TBM projet tempo/refonte/livree/tout.sh" pose

- À lancer quand les modèles **et** `texture.NOIR_INTEGRAL` sont définitifs : la livrée est peinte par-dessus le noir intégral.
- Elle commence par remettre dans le noir intégral le cône et l'hélice de CONE_NOIR (`cone_noir.py`), s'ils diffèrent. Il n'y a plus rien à lancer à la main avant.
- Sans le mot `pose`, elle fait et contrôle tout sans toucher au projet. Si le cône ou l'hélice ne sont pas à jour, elle s'arrête et le dit.
- Elle s'arrête au premier échec. Journaux : `refonte/livree/journaux`. Après un arrêt : `tout.sh pose depuis=3` reprend à l'étape 3.
- Si `NOIR_INTEGRAL` est refait après la livrée, `pose.py` le voit et refuse de poser : il faut refaire la livrée.

**Alertes.** Quand une reprise, une étiquette ou un décor ne trouve plus sa pièce, l'outil écrit une ligne `ALERTE`. `tout.sh` la montre, et `pose.py` refuse de poser. Il faut corriger la boîte ou le nom dans `noirs.py` ; si l'alerte est normale, relancer avec `tout.sh pose depuis=6 alertes_vues`. C'est probable avec les modules finaux, si une équipe a renommé ou retiré une pièce.

**Avec `refonte/outils/assemblage.sh`** : l'étape 5.2 fait déjà le principal (`livree.py`, `pose.py`, `pose.py sec`). Lancer l'une ou l'autre, pas les deux ; `tout.sh` ajoute le comptage, le contrôle des fichiers et la planche avant / après.
- J'y ai ajouté une ligne : l'étape 2.9 (pose de l'hélice) lance maintenant `cone_noir.py`. Sans elle, les étapes 5.1 et 5.2 s'arrêtaient. L'ancien fichier est gardé dans `essais/reprise/avant/assemblage.sh`.
- Une alerte arrête aussi 5.2. Pour l'accepter : `RS_ALERTES_VUES=1` devant la commande.

**Durée** : **50 min** le 25/12 à midi, PC partagé (comptage 23 s, livrée 31 min, contrôles 1 min 20, planche avant / après 17 min, pose 10 s). Plus tôt dans la matinée, PC plus chargé : environ 1 h 15, et 1 h 17 pour l'étape 5.2. PC au repos : non mesuré. Il faut environ 4 Go libres sur H: pendant la planche avant / après ; `sans_vues` la saute.

## 2. Ce qui a changé dans l'outil

| Sujet | Changement |
|---|---|
| Modules | EMPENNAGE, PORTES et CABINE ajoutés partout où l'outil listait ou filtrait les modules. La liste vient de `decoupe.py` : une seule table à tenir |
| Pièces fixes | l'ancien `FUSELAGE_MESH` est suivi dans FUSELAGE, EMPENNAGE, PORTES et CABINE |
| FUSELAGE_MI | ajoutée aux flancs, au noir et aux marges |
| PUITS_PRINCIPAL | copiée depuis le noir intégral avec sa fiche, comme toute planche nouvelle ; reconnue dans les comptages |
| Antidérapant de l'aile | retrouvé par sa place sur l'avion, plus par des coordonnées d'image |
| Pales | accepte l'image de matière en 2048 de la nouvelle hélice ; s'arrête si la disposition des pales a changé |
| Garde-fou | `livree.py` s'arrête si deux pièces occupent le même endroit d'une planche du décor (`partages.py`) |
| Noirs | nouveau `noirs.py` (chapitre 4) |
| Cône noir | `cone_noir.py` recopie CONE et HELICE dans le noir intégral ; appelé par `tout.sh pose` et par l'étape 2.9 de l'assemblage ; `livree.py` s'arrête s'ils diffèrent |
| Alertes | ce que l'outil ne trouve pas est écrit dans `sortie/Raystudio_N530VX.alertes.txt` ; `pose.py` refuse de poser tant qu'il en reste |
| Pose | `pose.py` remplace `essai_2312/livree_060.py`, qui écrivait à travers les liens durs et aurait modifié d'autres dossiers |
| Mémoire | chaque gros calcul attend la fin d'un essai dans le jeu et de la mémoire libre |

## 3. Preuves, sur les modèles actuels découpés

**Mêmes images.** L'outil lancé sans les nouveaux noirs (`RS_SANS_NOIRS=1`), comparé à la livrée en place : 54 fichiers des deux côtés, 48 identiques. Les 6 autres ne diffèrent que hors des pièces, dans les marges des planches. **Aucun texel différent sur une pièce.** Journal : `essais/compare_fidele.log`.

**Rien d'oublié** (`essais/compte_noeuds.log`) :
- 1 599 308 triangles dans les modèles lus, 1 599 308 vus par l'outil ;
- 439 783 triangles sur les planches du décor, tous dans le lot du peintre ;
- 182 couples pièce / planche avant la découpe, tous retrouvés, aucun disparu. Un seul est nouveau : le mécanisme interne du moyeu (`PROP_INTERNE_MESH`), qui n'était pas dans la copie de comparaison. L'outil ne le lit pas, et ses faces ne touchent pas la partie des pales ;
- plusieurs pièces ont moins de triangles qu'avant : le compte rendu de la découpe l'explique par les faces jamais vues qu'elle a retirées.

**Planche avant / après** : `essais/avant_apres.jpg` (profil gauche, profil droit, dessus, queue, portes ouvertes, bas de la porte cabine, volets sortis, trois quarts avant). Bandes, lettres, R et N530VX sont au même endroit. Les différences visibles viennent des reprises du chapitre 4.

**Modèles réexportés** : une autre équipe a réexporté FUSELAGE, EMPENNAGE, PORTES et CABINE dans la copie de travail le 25/12 à 12 h 07, pendant mon calcul. La livrée de `sortie` a été peinte avec les modèles d'avant ; la planche avant / après montre les nouveaux. Contrôle refait dessus : 1 621 699 triangles lus, 1 621 699 vus, « rien d'oublié », aucune planche partagée. Les nombres ci-dessus sont ceux d'avant 12 h 07.

**Chaîne entière** : l'essai d'`assemblage.sh` (étape 5.2) a fait tourner l'outil du début à la fin sur un projet d'essai : 14 fichiers posés, puis 0 au second passage.

**Planche du milieu** : FUSELAGE_MI n'existe pas encore dans le projet. Essai sur `refonte/decoupe/projet_futur` : les bandes passent sans coupure de FUSELAGE_AV à FUSELAGE_MI puis FUSELAGE_AR, des deux côtés (`essais/futur_mi.png`, milieu en bleu pour le repérer).

**Nouvelle hélice** : emblème et trait jaune essayés sur les images de `essais/helice` : bien placés (`essais/helice_nouvelle.png`).

## 4. Les noirs et la rugosité

Chaque reprise est définie par sa place sur l'avion. Une pièce déjà sombre à la source ne change pas ; les bandes et les lettres ne sont jamais couvertes. Résultat sur les modèles actuels :

| Reprise | Avant | Après |
|---|---|---|
| Bande sous le bord, retour avant et nervure avant de la porte cabine | gris 97 à 123 | noir 30, sans métal |
| Intérieur du carénage fixe, apprêt | clair, environ 180 | noir 30 |
| Lèvre des deux portes | environ 165 | **gris 110**, pas noir : le CONTRAT ch. 9 demande 105 à 116 |
| Fentes de volets, d'ailerons, d'aérofreins ; bielles 2, 3 et 4 | environ 190 | presque noir, ombres gardées |
| Anneau de la nacelle radar, tout le tour (a -131,6 à -129,2), sa tranche en métal nu comprise | 197 à 207 | noir 30, sans métal |
| Joint gris entre la nacelle et l'aile (a -144,4 à -129) | 137 | noir 30 |
| Socles de mèches | 220 | noir 30 |
| Pieds d'antennes | 225 | noir 30 |
| Peinture noire de la SOUTE | rugosité .13 | .31 |

- **À savoir : les antennes du ventre deviennent noires en entier**, pas seulement leurs pieds. Elles étaient blanches dans la livrée actuelle. Le CONTRAT dit que la livrée du joueur s'en occupe. Pour revenir au blanc : retirer la ligne « pieds d'antennes » de `REPRISES` dans `noirs.py`.
- **Anneaux du bas arrière de la porte pilote : laissés gris clair, contre la demande.** Ils sont clairs sur le vrai avion : `portes/CAHIER.md` (P10, ligne 26, et tableau des teintes, ligne 58) et `contre_examen_1/CAHIER.md` (ligne 57). Le CONTRAT n'en parle pas : la première version de ce compte rendu le citait à tort. Pour les assombrir : vider `CLAIR_MAX` dans `noirs.py` (écrire `{}`) ; ils prendraient le gris 110 de la lèvre. L'anneau de `COCKPIT_COQUE` appartient au cockpit : hors livrée.
- **Hublot de la porte cabine** : sa marche garde son gris clair (137), comme les autres hublots. La première version l'assombrissait par erreur avec la lèvre (16 242 texels) ; contrôlé sur la livrée finale : 0 texel changé.
- **Restent clairs exprès autour de la nacelle radar** : les vis et les files de points de métal (78 petites pièces, dont 72 en métal), les vis peintes en gris du dessous et du bord d'attaque.
- Aucun vernis n'est posé.
- Relevé des teintes par livrée : `noirs.py releve`.

**Contrôle de l'anneau, refait sur la livrée finale** (script du contrôleur, `raccords/controle_livrees/anneau.py`) : 512 faces claires sur VOILURE avant, 0 après, sur toute la largeur. Aucune vis noircie : les 78 petites pièces ont les mêmes teintes avant et après. Images : `essais/anneau_radar.jpg` (livrée en place, première version, version corrigée). Les quelques points clairs qui restent sur le cercle, côté fuselage, sont la fente du modèle (chapitre 6, point 8), pas de la peinture.

**Ce qui a changé par rapport à la première version de l'outil** : 48 fichiers sur 54 identiques octet pour octet ; seules les planches VOILURE, MECANISME_AILE et OUVRANTS changent (couleur et matière).

## 5. Les cinq livrées

Dans `refonte/outils/assemblage.sh`, une étape **peint** dans un dossier de fabrication et une autre **pose** dans le projet. Il faut les deux : sans la pose, les images du projet ne changent pas.

| Groupe | Planches | Peindre | Poser |
|---|---|---|---|
| Peau | FUSELAGE_AV, FUSELAGE_MI, FUSELAGE_AR, EMPENNAGE, OUVRANTS, ETIQUETTES ; pour la base seulement : CABINE_PAROIS, CABINE_MEUBLES, PORTES_INT, ESCALIER_COFFRE, SIEGES | `1.5` | `1.9` |
| Capot | CAPOT ; pour la base seulement : MOTEUR, ALENTOUR, CAPOT_INT, GAUFRE, TAMIS | `2.1` | `2.2` |
| Soute | SOUTE ; pour la base seulement : TRAIN, ROUE | `2.4` | `2.7` |
| Hélice | HELICE, CONE | `2.8` | `2.9` |
| Aile | AILE, VOILURE, MECANISME_AILE, TRAIN_PRINCIPAL, PUITS_PRINCIPAL, AILE_ETIQUETTES | `3.2` | `3.3` |

| Livrée | Commande (`S` = `refonte/outils/assemblage.sh`) | Planches à redonner |
|---|---|---|
| base (`texture`) | `bash "$S" 1.5 1.9 2.1 2.2 2.4 2.7 2.8 2.9 3.2 3.3` | toutes celles du premier tableau (couleur, matière, relief) |
| BLANC_NEUTRE | `bash "$S" 1.5 1.9 2.1 2.2 2.4 2.7 3.2 3.3` | peau, capot, soute, aile (couleur et matière) ; ETIQUETTES et AILE_ETIQUETTES (couleur) |
| CONE_NOIR | `bash "$S" 2.8 2.9` | CONE, HELICE |
| NOIR_INTEGRAL | la commande de la base ; `2.9` y recopie CONE et HELICE de CONE_NOIR | celles de BLANC_NEUTRE, plus CONE et HELICE |
| RAYSTUDIO_N530VX | `bash refonte/livree/tout.sh pose`, ou `bash "$S" 5.2` | exactement la liste de NOIR_INTEGRAL, HUBLOTS comprise (contrôlé par `pose.py`) |

- Ces commandes supposent que les modèles et les cuissons sont déjà faits dans `refonte/assemblage` (étapes `0`, `1.1` à `1.8`, `2.3` à `2.6`, `3.1`). Sinon, lancer les chapitres entiers : `bash "$S" 0`, puis `bash "$S" 1 2 3 reprend`.
- `2.1` et `2.8` refont toute la fabrication, cuissons comprises : c'est long. Avec `reprend`, une étape déjà réussie est sautée.
- Une même passe de peinture fait la base, le blanc et le noir ensemble. Les poses posent aussi les modèles.
- HUBLOTS (une teinte unie) et les aperçus d'immatriculation sont dessinés par `1.5` mais aucune étape ne les pose : ceux du projet restent. Pour HUBLOTS, j'ai vérifié que la teinte du projet est celle que la source dessine, en base et en noir.
- PUITS_PRINCIPAL n'existe pas encore dans le projet ; elle n'aura de version blanche et noire que si elle porte de la peau peinte.

Ces commandes, sauf celle de Raystudio, sont lues dans les scripts : **non essayées** par moi.

## 6. Ce qui reste

1. **Mise à plat commune des planches.** Dans `projet_futur`, chaque équipe a gardé sa propre disposition : 71 % des texels d'OUVRANTS et 1,4 % d'EMPENNAGE servent à deux pièces. Le décor y sortait au mauvais endroit sur les portes. La reconstruction commune du fuselage doit régler cela ; sinon `livree.py` s'arrête et le dit.
2. **Non essayé** : l'outil sur les modules finaux, et les vraies images FUSELAGE_MI et PUITS_PRINCIPAL.
3. **`tout.sh pose` a réussi d'une seule traite** (50 min, 0 alerte, 14 fichiers posés, 0 au second passage), sur un projet d'essai fait de liens durs (supprimé ensuite ; journal `essais/reprise/tout_pose.log`) où j'avais abîmé exprès le cône du noir intégral : il l'a remis. Les livrées de `refonte/avion/projet` n'ont pas été touchées. **Non essayé** : `tout.sh pose` sur `refonte/avion/projet` ; `alertes_vues` jusqu'à la pose ; l'étape 2.9 entière d'`assemblage.sh` avec sa nouvelle ligne (la ligne et le contrôle 5.1 ont été essayés ensemble sur un petit dossier : 5.1 échoue sans elle, passe avec).
4. **Non essayé** : la livrée dans le jeu.
5. **Vignettes** : celles de la livrée en place sont reprises, pas refaites. Elles montreront l'ancien avion.
6. **À la source** : le fond de la case de roue principale (`PUITS_PRINCIPAL`) et les pièces des planches PORTES_INT et ESCALIER_COFFRE ne sont pas repeints par la livrée.
7. **Attention, liens durs** : `peindre_moteur.py`, `peindre_train.py` et `etiquettes_fus.py` enregistrent directement sur le fichier existant. S'il est partagé avec un autre dossier, l'autre change aussi. `assemblage.sh` l'évite en peignant dans ses propres dossiers ; `refonte/chaine.sh`, lui, peint dans le projet.
8. **Fente dans l'aile actuelle** : entre l'anneau et l'arrière de la nacelle radar, côté fuselage, on voit au travers sur moins d'un millimètre (`essais/reprise/trait2.png`, en rose). C'est la forme du modèle, pas la peinture : à regarder par l'équipe des ailes.
9. **À savoir** : cet export de 12 h 07 a réécrit des fiches et trois petites images de `texture` à travers des liens durs (34 dossiers les partagent, essais des équipes compris). La version stable `TBM projet tempo/avion` n'est pas touchée : ses fichiers sont séparés.
