# Sons du moteur et de l'hélice tirés du pack FTSiM+ (26/12/2026)

**Travail d'un tiers (pack FTSiM+ pour TBM 930 et 850) : usage privé sur ce PC. Ne rien publier ni redistribuer.** La même ligne est en tête de `sound.xml`.

État : fabriqué et contrôlé hors du jeu. Rien n'est posé dans les projets, rien n'est écouté dans le jeu.

## Contenu
- `sortie/wav/` : 34 wav `f_*.wav`, mono 16 bits 44,1 kHz, 41 Mo.
- `sortie/pose_source/` : `sound.xml` pour `refonte/avion/projet` (sans G3000 ni bruits de commandes, que `integre.py` ajoute) et `A_RETIRER.txt` (24 anciens wav).
- `sortie/pose_integration/` : le même, complet, pour un dossier déjà intégré.
- `sortie_trois_pales/` : variante avec les raies d'hélice laissées comme dans les pistes. Fabriquée, pas contrôlée en vol simulé.
- `ecoute/` : `ecoute_dedans.wav`, `ecoute_dehors.wav` (86 s chacun, vol raccourci), `comparaison_3_puis_5_pales.wav` (dedans 3 puis 5 pales, dehors 3 puis 5).
- `mesures/` : relevés, contrôles, `niveau_dans_le_temps.png`, `spectrogrammes.png`.

## Commandes (depuis `TBM projet tempo`, Python `venv/Scripts/python.exe -X utf8`)
- `sons_ftsim_2612/src/fabrique.py` refait `sortie/` (`pales=0` : la variante).
- `sons_ftsim_2612/src/verifie.py dedans`, puis `dehors`, puis `image` : vol simulé, écoute, image (environ une minute par vue).
- `sons_ftsim_2612/src/valide_xml.py` : contrôle du `sound.xml` par le vérificateur existant, avant et après.
- `sons_ftsim_2612/src/pose.py source <dossier sound>` montre ce qui serait posé ; ajouter `faire` pour poser.
- Niveaux et parts des pistes : listes `E_RAL`, `I_PUI`, `CROISIERE`, etc. dans `fabrique.py`.

## Ce que disent les pistes
- Les pistes 07, 09, 17 et 18 viennent d'une hélice à **trois pales** : raies à 1, 2, 4 et 5 fois la rotation sous le passage de pales. Avec f = 5 x tr/min / 60, on lirait 1 135 tr/min au lieu de 1 893.
- Chaque raie de pales est donc déplacée à sa place pour cinq pales (160,4 Hz à 1 925 tr/min), avec ses fluctuations. Le souffle et la turbine ne bougent pas.
- La piste 08 vient d'une autre prise (quatre pales à 1 412 tr/min, ou deux à 2 823 : non tranché). Elle sert de timbre de croisière.
- La piste 10 est très probablement la 19 filtrée : même dérive du régime tout au long, 1,7 % plus bas. Elle sert d'inversion dedans, que le LIRE-MOI dit absente.
- Démarrage : 01, 02, 03, 04 se suivent dedans, 12, 13, 14, 15 dehors (Ng 0 à 18 %, puis 52 %).

## Manques et remplacements
- Hélice lente (moins de 1 000 tr/min) : souffle des pistes 04, 15 et 16, haché par calcul au passage des cinq pales.
- Montée en régime : pistes 03 et 14 étirées sans changer la hauteur pour suivre notre Ng (23 s au lieu de 11), puis tenue par les pistes 04, 15 et 16.
- Arrêt : pistes 11 et 20 calées sur notre descente (4 % de Ng par seconde).
- Pleine puissance : la piste 18 est à Ng 80 % environ. Aucune piste à plus de 80 % n'a été identifiée.

## À vérifier dans le jeu
- Emplacement `Combustion` : quatre à cinq sons par vue. Les sons actuels en mettent quatre par vue sur `Propeller` ; `Combustion` n'est pas dans la version « sons du 930 » d'aujourd'hui.
- Son d'arrêt : ne doit pas partir quand l'avion apparaît, moteur tournant ou éteint.
- Vues changées pendant le démarrage et l'arrêt.
- Crépitement de la piste 12 (0,3 à 2,2 s après le démarreur, dehors) : il est dans la prise d'origine.
