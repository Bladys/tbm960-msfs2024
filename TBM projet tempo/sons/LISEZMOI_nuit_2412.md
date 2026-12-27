# Sons du TBM 960

30 sons fabriqués par calcul (numpy), sans enregistrement, sans son d'un autre avion et sans Wwise : 13,0 Mo.
Personne ne les a encore écoutés : ils sont jugés sur des mesures (`essai\controles.txt`, `essai\vol_spectre.png`).

## Ajouter au paquet
1. Copier tout `sortie\sound\` (30 wav et `sound.xml`) dans `Rays_TBM960_Nez\common\sound\`.
2. Copier `sortie\preset_sound\sound.xml` dans `Rays_TBM960_Nez\presets\Rays\TBM960_Nez\sound\sound.xml`. Ce fichier vide est exigé par la page « Modular SimObject Merging » ; son contenu exact :
   `<?xml version="1.0" encoding="UTF-8"?><SoundInfo Version="1.0" AutoMerge="1"></SoundInfo>`
3. `aircraft.cfg` : rien à changer. `sound = ""` désigne le dossier `sound`.
4. Après compilation, vérifier que les 30 wav sont dans le paquet : la page de structure ne cite que `sound.xml` et `PC.PCK`.

## Fichiers (Ko)
| Fichiers | Ko | Emplacement | Rôle |
|---|---|---|---|
| helice_int, helice_ext | 953 + 953 | Propeller | Hélice : hauteur selon le régime, volume selon le couple |
| combustion_int, combustion_ext | 617 + 617 | Combustion | Grondement et échappement, selon Ng |
| turbine_int, turbine_ext | 529 + 529 | JetWhine | Sifflement à 16 fois Ng, joué en permanence |
| helice_libre | 529 | NonCombustion | Pales qui ralentissent, moteur éteint |
| demarreur_int, demarreur_ext | 441 + 441 | Starter | Démarreur-génératrice |
| allumage_int, allumage_ext | 249 + 249 | CombustionStart | Allumage |
| extinction_int, extinction_ext | 240 + 240 | Shutdown | Extinction |
| vent_int, vent_ext | 794 + 794 | custom_misc_sound_01, 02 | Vent relatif, selon la vitesse indiquée |
| inversion_int, inversion_ext | 794 + 794 | custom_misc_sound_03, 04 | Manette derrière le ralenti |
| pompe_carburant | 353 | custom_misc_sound_05 | Pompe auxiliaire (Pump.1) |
| volets_moteur | 353 | custom_misc_sound_06 | Volets en mouvement |
| train_mouvement, train_verrou | 353 + 65 | custom_misc_sound_07, 08 | Train en mouvement, verrous aux deux bouts |
| porte_ouverture, porte_fermeture | 161 + 86 | custom_sound_01 à 04 | Porte de cabine et porte pilote |
| roulement_int, roulement_ext | 617 + 617 | GROUND_ROLL | Roulement, selon la vitesse au sol |
| toucher_gauche, _droit, _avant | 94 chacun | LEFT, RIGHT, CENTER_TOUCHDOWN | Toucher de roue, muet à l'arrêt |
| alarme_decrochage | 168 | STALL_WARNING | Deux coups et vibreur de manche |
| alarme_survitesse | 132 | OVERSPEED_WARNING_SOUND | Trois notes montantes |

Volets, train et portes suivent la position réelle : ils restent justes si les animations sont accélérées.

## Sûr, d'après la documentation officielle
Emplacements, sections, attributs, variables, format des wav, volume (50 = -3 dB), fichier vide du preset.

## À vérifier dans le jeu
- La voie wav est dite « ancienne, non recommandée » ; des développeurs l'emploient dans MSFS 2024, sans garantie écrite.
- Un claquement au premier déclenchement d'un son est un défaut connu du simulateur (forum officiel, fil 18232, ouvert).
- Le moment où le moteur passe à « marche » n'est pas documenté : les courbes sont faites pour les deux cas plausibles.
- Hauteur limitée de 0,5 à 2 (forum, fil 17960) : sous 500 tr/min, l'hélice garde un grondement fixe à 42 Hz.
- Inversion : suppose que la variable de la manette devient négative.
- Estimés : timbres, niveaux des petits bruits, distances (30, 15 et 8 m), motifs des alarmes. Le manuel ne décrit que des voix (« Stall, Stall », « Overspeed, Overspeed »), pas de klaxon : j'en ai gardé le rythme.

## Refaire ou régler (depuis `TBM projet tempo`)
- `venv\Scripts\python.exe -X utf8 sons\src\faire_sons.py` refait les wav et les deux `sound.xml` (4 s, résultat identique à chaque fois).
- `venv\Scripts\python.exe -X utf8 sons\src\verifier_sons.py --variantes` contrôle tout et refait le vol d'essai (30 s).
- Tout trop fort ou trop faible : `GAIN_GENERAL_DB` dans `faire_sons.py` (essayé de -6 à +6 dB). Un seul son : sa ligne dans la liste `SONS` (niveaux en LUFS).
- `outils\essai_fautes.py` met le vérificateur à l'épreuve : 16 fautes volontaires, toutes vues.
