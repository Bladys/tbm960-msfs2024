# Intégration du poste détaillé : mode d'emploi pour le coordinateur

Deux copies, refaites ensemble par `integre.py`. Rien n'est jamais écrit dans l'avion 0.7.0.

| Copie | Noms | Usage |
|---|---|---|
| `integration/essai/paquet` | paquet `rays-aircraft-tbm960-cockpit`, objet `Rays_TBM960_Cockpit`, pages sous `Rays/TBM960C/` | **l'essai dans le jeu, à côté de la 0.7.0** : un préréglage (sons du 930), une livrée (Raystudio N530VX) |
| `integration/projet` | ceux de la 0.7.0 | la vraie livraison, plus tard. C'est elle que les outils habituels contrôlent |

## Les commandes, dans l'ordre

`PY` = `"H:/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe" -X utf8 -B`, à lancer dans `cockpit_d/integration/`.

1. **Reprendre les zones** (5 minutes de travail, et jusqu'à 15 d'attente dans la file de calcul) :
   `bash outils/reprend.sh`
   Il fait l'export des zones telles qu'elles sont, la copie, la tablette, la parité, la recherche des vieilles pièces, puis `controle.py`. La dernière ligne doit être « RESULTAT : tout est conforme ».
   Séparément : `outils/exporte.py` (dans Blender, par `tour.sh`), `PY integre.py` (30 s), `PY controle.py` (2 min).
2. **Compiler l'essai**, simulateur fermé :
   ```
   powershell -ExecutionPolicy Bypass -File "H:\TBM 980\TBM 960\TBM projet tempo\cockpit_d\integration\essai\paquet\compiler.ps1" -Tout
   ```
   - Projet donné à `fspackagetool` : `TBM960_COCKPIT.xml`. L'outil refuse les espaces dans les chemins : le script recopie d'abord le paquet dans `%TEMP%\tbm960_cockpit_compilation`, puis lance
     `"C:\MSFS 2024 SDK\Tools\bin\fspackagetool.exe" "%TEMP%\tbm960_cockpit_compilation\TBM960_COCKPIT.xml" -nopause -outputtoseparateconsole -mirroring -rebuild`
   - **Sortie** : `H:\TBM 980\TBM 960\TBM projet tempo\cockpit_d\integration\essai\paquet\Packages\rays-aircraft-tbm960-cockpit` (à copier dans Community2024).
   - Ce dossier temporaire n'est pas celui de la 0.7.0 : les deux compilations ne se mélangent pas. Garder `-Tout` dès qu'une zone a livré des textures : sans lui, le compilateur saute une image changée dont la date est plus ancienne que la dernière compilation.
3. **Relire le paquet construit** : `PY controle.py compile`
4. Installer, puis relancer le jeu : il ne lit les cfg et `panel.xml` qu'à son démarrage.

### Outils ajoutés le 25/12

- `SANS_EXPORT=1 bash outils/reprend.sh` : tout refaire sur le dernier export, sans Blender.
- `outils/empreintes.py` (appelé par `controle.py`) : compare chaque carte livrée par les zones à celle de la copie ; détail dans `journaux/empreintes.txt`.
- Plaque d'immatriculation : `integre.py` ajoute `[VPainting03]` au `panel.cfg` du poste si la pièce `CEN_006_IMMAT` est livrée, et donne une alerte sinon.
- `ESSAI_COPIE_4.md` : les 67 gestes à faire en jeu, avec les poses de caméra.

## Intégration finale, sur la refonte

Le même outil part de `refonte/avion/projet`, fuselage en quatre modèles, et écrit tout dans `integration/final`. La copie d'essai n'est pas touchée. Sous bash, dans `cockpit_d/integration/` :

```
export TBM960_COPIE=final
PY integre.py sans_essai
PY outils/tablette.py ; PY outils/parite.py ; PY outils/restes.py
PY controle.py
```

- À lancer après l'étape 6 de `refonte/INTEGRATION.md` (étapes d'après export). L'export du poste est celui de `travail/jeu` : `bash outils/reprend.sh` le refait.
- Sans `sans_essai`, un paquet à compiler sous les noms d'essai est fait aussi dans `final/essai/paquet`.
- `TBM960_AVION=<dossier projet>` fait partir d'un autre avion. La coupe est reconnue toute seule (`outils/lieux.py`).
- Dans l'avion coupé, trois modules changent : `TBM960_Cabine` (intérieur, plafonniers, feux), `TBM960_Fuselage` (tours intérieurs du pare-brise et de la vitre droite) et le poste. `TBM960_Portes` et `TBM960_Empennage` restent tels quels. Les seuils d'affichage sont recalculés par `seuils.py` de la refonte.

### À voir à l'assemblage avec `cabine_parois`

- **Coupelle du masque du pilote** (`SIE_023_01`, paroi droite). Dans la 0.7.0, la paroi de cabine et le premier hublot droit entrent dedans ; on le voit masque retiré. Volume à laisser libre, en mètres dans le repère du modèle (x vers la gauche, y haut, z avant) : x -0,543 à -0,433 ; y 0,641 à 0,764 ; z -4,089 à -3,742. À vérifier avec la nouvelle paroi, masque retiré.
- **Lampes** : la règle des effets est dans `comportements/eclairage.md`, dernier chapitre. `outils/lampes.py` (`effets`) l'applique à n'importe quel avion de départ.
- **ITT** : `itt()` dans `integre.py` change une ligne de `TBM960_HELICE.xml`. Pour la source, `systemes/source.py`, ligne 117 : `exp(-dt / ((95 if L_VENTIL_T <= 0 else 12) if L_SYS_ITT_LENT > 60 else (1500 if L_VENTIL_T <= 0 else 120)))`.
- **Outils neufs du 25/12** : `outils/prend_socle.py` (prend l'export du socle sans Blender, puis `SANS_EXPORT=1 bash outils/reprend.sh`) et `outils/retouches.py` (pare-soleil fumés, tapis de la trappe).

## Interrupteurs (en haut de `integre.py`, ou en argument)

| Réglage | Effet |
|---|---|
| `ESSAI = True` (`sans_essai`) | fait aussi le paquet d'essai à son propre nom |
| `ANCIEN_POSTE = False` (`ancien`) | `True` : l'avion 0.7.0 tel quel |
| `G3000 = True` (`sans_g3000`) | `False` : nos trois écrans actuels sur les nouvelles vitres |
| `CABINE = "auto"` (`garde_cabine`, `retire_cabine`) | les pièces du poste simple partent du fuselage dès que la coque est livrée |
| `PORTE_PILOTE = "fuselage"` | porte pilote et cadre de l'avion ; `"poste"` : ancien essai avec la garniture de la coque (0.7.0 seulement) |
| `PRISES = True` | `False` : sans les zones de clic à part (`comportements/prises.json`) |
| `ECLAIRAGE = True` | `False` : sans les 16 lampes du poste ; les feux de cabine restent ceux de la 0.7.0 |
| `SONS_DES_COMMANDES = True` | `False` : sans les bruits de boutons |
| `ALLEGE = False` (`allege`) | `True` : 26 cartes de l'extérieur passent de 4096 à 2048, environ 143 Mo de moins en mémoire |
| `TAILLE_MAX` | dans la copie seulement : cartes COMP du poste ramenées à 2048. Tout le reste garde sa taille, les originaux ne bougent pas |

Pendant une compilation, `integre.py` ne touche pas au paquet d'essai : il reconnaît le compilateur. Le fichier `essai/GELE` fait la même chose à la main.

**Sons** : le `sound.xml` du préréglage remplace celui de `common` (essayé dans le jeu). Tout son nouveau est donc posé dans les deux, et `controle.py` vérifie qu'aucun ne manque au préréglage.

## Pièces retirées de l'ancien poste

Par `outils/cabine.py`, seulement dans la copie, aux cinq niveaux de détail. La peau, les vitres et l'arrière de la cabine sont identiques au bit près. Bilan complet dans `travail/cabine/bilan.json`.

- **En entier** : planche, casquette, cadres et écrans, pylône, commandes, disjoncteurs, coffret de plafond, palonniers, trappe du train de secours, sièges des pilotes, harnais, masques, accoudoir droit, bras des pare-soleil, extincteur, vis, parois du poste, plafonniers du poste et de l'accès, tours intérieurs du pare-brise et de la vitre droite, aérateur de la vitre droite.
- **Coupées à la jonction** (152,4 pouces en arrière du nez pour les parois et le plancher, 168,4 pour le plafond) : arche, bouches d'air, garnitures hautes, murs bas, plafond, plancher, rails, tablettes. Un petit retour ferme la marche vers la peau.
- **Inscriptions** : celles de l'ancienne planche, du plafond et de la console. Celles de la peau restent.
- **Gardées exprès** : la porte pilote entière et son cadre (garniture, levier, bouton, gâches, joues, seuil), le dégivrage du pare-brise, le marchepied replié au pied de la porte. La garniture d'essai de la coque ne sert plus : `POR_013` n'est plus qu'un axe sans forme, qui porte la bouche d'air orientable `GAU_034`. Elle est assise dans la bague de l'avion (`PP_BOUCHE_AIR`), dont la buse figée est retirée au niveau 0. `VITRE_PILOTE_AERATEUR` reste : c'est la sortie de désembuage de la glace, une autre pièce. Avant le 25/12, c'était l'inverse : la porte vue dans le jeu avait des jours et des pièces dorées en l'air.

## Ce qui est prouvé hors du jeu

`controle.py` relit la copie entière. Il vérifie que :

- chaque nœud, animation, circuit et effet cité existe, et que les identifiants sont uniques ;
- les vitres des écrans sont plates, à l'endroit, aux bonnes proportions, et dégagées depuis l'œil du pilote ;
- chaque vue rapprochée cadre ses commandes ;
- la tablette ne traverse rien, dans ses deux positions et pendant sa course ;
- aucune pièce de l'ancien poste ne passe devant le nouveau, vue des places de l'équipage (`outils/restes.py`) ;
- aucun nom de la 0.7.0 ne reste dans le paquet d'essai ;
- aucune fonction de l'ancien poste n'est perdue (`parite.md`) ;
- aucun nœud ni mouvement déjà exporté ne disparaît sans une raison écrite dans `outils/disparus.json` ;
- les 20 zones de clic à part sont à leur place, et chacune est citée par un comportement.

À part, `PY outils/jours.py` cherche les jours et la tôle nue autour de la porte pilote (5 minutes).

## Ce qui ne se verra qu'en jeu

- Les clics : zones, sens, bulles d'aide.
- L'allumage des écrans et des greffons du G3000, le courant et les disjoncteurs.
- Les lampes, leur force et la lisibilité de nuit.
- Les sons du G3000 (voix de synthèse provisoires).
- Les vibrations de la planche et la fluidité.

## Ce qui n'est pas encore là

Voir les lignes « ATTENTION » de la dernière exécution (`journaux/reprend.txt`) : elles nomment les zones encore sans leurs cartes 4K et les pièces non livrées.
