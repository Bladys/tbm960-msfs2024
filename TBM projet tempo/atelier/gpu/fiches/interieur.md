# Module `interieur` (préfixe `INT_`, `VERIN_`, atlas `U`) : ce que l'on voit porte ouverte et à travers les grilles. Maximum 15 000 triangles

Un vrai groupe de parc 28 V continu alimenté en 400 V triphasé est un **transformateur-redresseur**. Faits à lire : tous les F (vrais chariots, surtout ITW GSE 1400 : composants, câblage, ventilateurs), C13, C14. Images : `chariot_itw1400_*.{jpg,png}`, `chariot_jetgo900_*.jpg`, `powervamp_brochure_*.png`, `chariot_powervamp_TRU2400.png`.

La porte gauche (`G.PORTE`, s 63 à 1618, h 896 au toit) s'ouvre vers le haut : l'intérieur doit être crédible et ordonné, comme une armoire électrique propre.
1. **Caisson** : plancher à h 690 (planche), cloison longitudinale vers lat −60, cloison devant (derrière le pupitre, s ≈ 260 en bas ; la poche du pupitre descend jusqu'à s ≈ 230 en haut) et cloison derrière (s ≈ 1330, devant le compartiment des ventilateurs) ; tôle zinguée `gpu_tole_int`, plis, vis ; le côté droit de la machine est simplement fermé par un fond noir.
2. **Transformateur** triphasé (trois colonnes bobinées `gpu_bobinage` + isolant, tôles magnétiques `gpu_transfo`, cornières, boulons, plots), le plus gros objet, au milieu bas.
3. **Redresseurs** : radiateur d'aluminium à ailettes avec six diodes de puissance ou deux modules, barres de cuivre `gpu_barre` percées et boulonnées M10, deux selfs, batterie de condensateurs bleus ou noirs, shunt, contacteur de sortie, fusibles.
4. **Commande** : carte verte sur entretoises avec composants simples, borniers, relais, disjoncteurs sur rail, faisceaux bien peignés avec colliers et presse-étoupes ; câbles de puissance 35 à 50 mm² vers la sortie avant (bouche de `G.SORTIE_CABLE`, vers l'intérieur).
5. **Ventilation** : derrière les grilles, deux ventilateurs axiaux Ø 250 à 300 mm face aux ouvertures (groupes `VENTILO_G`, `VENTILO_D`, un tour pour `ventilo` = 1), viroles, grilles de doigt, fond noir derrière tout ce qui resterait visible par les grilles en L et par la grille arrière.
6. **Vérin à gaz** de la porte : groupes `VERIN_CORPS` (parent CHARIOT) et `VERIN_TIGE` (parent PORTE), points `G.VERIN` ajustables, `G.vise` ; longueur fermée et ouverte crédibles (la tige sort, elle ne s'allonge pas) ; rotules et ferrures (la ferrure côté porte est faite par toi, sur la doublure).
7. **Éclairage** : réglette à diodes en haut du caisson (L), plaque signalétique (décor fait par `marquages` : prévois la surface plane `INT_PLAQUE`).
Rien ne traverse la coque, la façade ni la porte fermée : caisson utile |lat| ≤ 345, s 60 à 2030, h 690 à 1530.
`FEUX` : réglette (`interieur`).
