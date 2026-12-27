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

## Interrupteurs (en haut de `integre.py`, ou en argument)

| Réglage | Effet |
|---|---|
| `ESSAI = True` (`sans_essai`) | fait aussi le paquet d'essai à son propre nom |
| `ANCIEN_POSTE = False` (`ancien`) | `True` : l'avion 0.7.0 tel quel |
| `G3000 = True` (`sans_g3000`) | `False` : nos trois écrans actuels sur les nouvelles vitres |
| `CABINE = "auto"` (`garde_cabine`, `retire_cabine`) | les pièces du poste simple partent du fuselage dès que la coque est livrée |
| `ECLAIRAGE = True` | `False` : sans les 16 lampes du poste ; les feux de cabine restent ceux de la 0.7.0 |
| `SONS_DES_COMMANDES = True` | `False` : sans les bruits de boutons |
| `ALLEGE = False` (`allege`) | `True` : 26 cartes de l'extérieur passent de 4096 à 2048, environ 143 Mo de moins en mémoire |
| `TAILLE_MAX = {"COMP": 2048}` | cartes COMP du poste ramenées à 2048 dans la copie (les originaux 4K ne bougent pas) |

Pendant une compilation, `integre.py` ne touche pas au paquet d'essai : il reconnaît le compilateur. Le fichier `essai/GELE` fait la même chose à la main.

**Sons** : le `sound.xml` du préréglage remplace celui de `common` (essayé dans le jeu). Tout son nouveau est donc posé dans les deux, et `controle.py` vérifie qu'aucun ne manque au préréglage.

## Pièces retirées de l'ancien poste

Seulement dans la copie du fuselage, aux cinq niveaux de détail. La peau, les vitres et l'arrière de la cabine sont identiques au bit près. Bilan complet dans `travail/cabine/bilan.json`.

- **En entier** : planche, casquette, cadres et écrans, pylône, commandes, disjoncteurs, coffret de plafond, palonniers, trappe du train de secours, sièges des pilotes, harnais, masques, accoudoir droit, bras des pare-soleil, extincteur, vis, parois du poste, plafonniers du poste et de l'accès, garniture de la porte pilote avec son bouton, son levier et ses deux anneaux, habillage et dégivrage du pare-brise, cadres intérieurs de la vitre droite.
- **Coupées à la jonction** (152,4 pouces en arrière du nez pour les parois et le plancher, 168,4 pour le plafond) : arche, bouches d'air, garnitures hautes, murs bas, plafond, plancher, rails, tablettes. Un petit retour ferme la marche vers la peau.
- **Inscriptions** : celles de l'ancienne planche, du plafond, de la console et de la porte. Celles de la peau restent.
- **Encadrement de la porte pilote** : poussé derrière la nouvelle garniture là où il passait devant. Ses gâches et ses vis, qui la perçaient, sont retirées ; les charnières et les vis du bas restent.
- **Gardées exprès** : le marchepied replié au pied de la porte, visible dedans comme sur l'avion réel.

## Ce qui est prouvé hors du jeu

`controle.py` relit la copie entière. Il vérifie que :

- chaque nœud, animation, circuit et effet cité existe, et que les identifiants sont uniques ;
- les vitres des écrans sont plates, à l'endroit, aux bonnes proportions, et dégagées depuis l'œil du pilote ;
- chaque vue rapprochée cadre ses commandes ;
- la tablette ne traverse rien, dans ses deux positions et pendant sa course ;
- aucune pièce de l'ancien poste ne passe devant le nouveau, vue des places de l'équipage (`outils/restes.py`) ;
- aucun nom de la 0.7.0 ne reste dans le paquet d'essai ;
- aucune fonction de l'ancien poste n'est perdue (`parite.md`).

## Ce qui ne se verra qu'en jeu

- Les clics : zones, sens, bulles d'aide.
- L'allumage des écrans et des greffons du G3000, le courant et les disjoncteurs.
- Les lampes, leur force et la lisibilité de nuit.
- Les sons du G3000 (voix de synthèse provisoires).
- Les vibrations de la planche et la fluidité.

## Ce qui n'est pas encore là

Voir les lignes « ATTENTION » de la dernière exécution (`journaux/reprend.txt`) : elles nomment les zones encore sans leurs cartes 4K et les pièces non livrées.
