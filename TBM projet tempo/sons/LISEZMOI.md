# Sons du TBM 960

39 sons fabriqués par calcul, 24,5 Mo, dans `sortie\sound`. Aucun enregistrement n'est repris : les films du vrai avion ont seulement été mesurés.

## D'où viennent les réglages

| Ce qui a été mesuré | Valeur | Film |
|---|---|---|
| Hélice au décollage | 5 pales, 1 925 tr/min, note de base à 160 Hz | décollages vus de dehors et de la cabine |
| Hélice au roulage, puis en drapeau | environ 1 070 et 788 tr/min | démarrages vus de dehors |
| Compresseur | sifflements à 16 et 20 fois le régime Ng | TBM 940, de près |
| Démarreur | note à 9,64 fois Ng, de 497 à 1 118 Hz | TBM 940, de près |
| Bougies | une étincelle toutes les 0,28 s | TBM 940, de près |
| Allumage | 15 s après le démarreur, +7,5 dB en 0,2 s dans toutes les bandes | TBM 940, de près |
| Inversion | souffle large entre 700 et 2 800 Hz, environ 10 dB au-dessus du ralenti | atterrissage du TBM 960 |
| Ventilation de l'avionique | 101 tours par seconde, note à 1 215 Hz | poste du TBM 930 |

Les spectres relevés (29 bandes, 19 situations) sont dans `src\films.py`, avec le nom des films.

## Le mélange

- Trois couches d'hélice (ralenti, plein régime sans charge, charge selon le couple), le compresseur, la flamme et l'échappement. Chacune suit le régime, Ng ou le couple du simulateur : rien n'est minuté d'avance.
- En cabine, le grondement et le vent sont deux bruits différents, un par oreille : le son a de la largeur.
- Les niveaux suivent la page « Audio mixing standards » du simulateur et le TBM 930 d'Asobo, mesuré dans le jeu.

## Règles du jeu, essayées le 24 décembre 2026

- Sans `<WwisePackages><MainPackage Name="…"/></WwisePackages>`, aucun wav ne joue. Un fichier `.PC.PCK` vide à ce nom suffit à côté.
- Chaque famille (`custom_engine_sound_`, `custom_misc_sound_`…) n'a que 12 emplacements. À partir de 13, le son est muet, sans message.
- `Output` d'une courbe de volume est une puissance : 50 donne −3 dB, 10 donne −10 dB. La hauteur va de 0,3 à 2.
- `GEAR TOTAL PCT EXTENDED` va de 0 à 1, même demandé en pour cent.
- Les événements `STALL_WARNING` et `OVERSPEED_WARNING` de `<MiscellaneousSounds>` restent muets avec un wav. Les deux alarmes passent donc par `<SimVarSounds>` : `custom_sound_05` suit `STALL WARNING`, `custom_sound_06` suit `OVERSPEED WARNING`. Dans `systems.cfg`, `[STALL_WARNING] type` doit valoir 2 : à 0, l'avion n'a pas d'avertisseur.
- `Range` ne marche qu'avec `LowerBound`.
- `Panning` à −10000 ou 10000 envoie tout dans une oreille.
- Les emplacements `Propeller` et `Combustion` ne jouent que moteur allumé.
- Les boucles dont le volume suit le couple ne jouent qu'au-dessus de 900 tr/min d'hélice (`LANCEE`) : au démarrage, à bas régime, le couple du jeu passe par 15 à 37 % et les réveillait. `<Requires>` et `<Range>` n'existent que dans `<SimVarSounds>`, d'où leur place.
- Un wav mono sort 3,3 LU plus bas dans le jeu ; dehors, à la distance de la vue extérieure, les aigus perdent 2 à 5 dB. Les réglages en tiennent compte.
- Le jeu saute le premier dixième de seconde d'un son bref.
- Il faut recompiler, réinstaller et relancer le jeu pour entendre un changement.

## Deuxième version : les sons du 930

39 sons, 35 Mo, dans `sortie\sound_930` ; `faire_sons_930.py` les fabrique à partir de l'archive de l'utilisateur, gardée dans `archive_utilisateur_2412`. Les boucles de moteur et d'hélice viennent des prises du TBM 930 ; le démarrage est la bande de l'utilisateur, prise sur un vrai TBM 960 (`bande_demarrage.py`) ; inversion dehors, vent, train et alarmes sont ceux de la première version. `prises_930.py` allonge les prises à 12 s, les raccorde sans clic et rapproche leur couleur des films du 960. À ne pas diffuser : les prises viennent de l'avion d'Asobo, et la bande d'un film.

La bande est coupée à 6,8 s, au moment où la flamme prend. Le premier morceau part avec le démarreur, le second à l'allumage. Le moteur du jeu est calé dessus : le module `HELICE_REGIME` ouvre le carburant à 6,8 s, et `engines.cfg` suit la montée du régime mesurée dans la bande (raies à 10,9 et 16 fois la rotation). Le morceau de montée s'efface quand l'hélice passe de 900 à 1 110 tr/min, quand les boucles de ralenti ont pris le relais ; ce fondu est dans le fichier.

Un son réservé à une vue, joué une seule fois, est coupé pour de bon quand on change de vue (essayé dans le jeu). Les morceaux de bande jouent donc dans toutes les vues (`ViewPoint="All"`), et leur volume suit `CAMERA STATE` : 2 dans le poste, 3 et plus dehors. La montée part sur `L:1:TBM960_DEPART`, que `HELICE_REGIME` met à 1 de l'allumage au ralenti : elle reste muette quand l'avion apparaît moteur tournant.

## Refaire ou régler, depuis `sons\src`

- `..\..\venv\Scripts\python.exe -X utf8 faire_sons.py` refait les wav et `sound.xml` en 11 s.
- `simuler.py` calcule le mélange à 17 régimes et le compare aux films, sans lancer le jeu.
- `verifier_sons.py [dossier]` contrôle les fichiers.
- `faire_sons_930.py` refait la deuxième version ; `faire_sons_930.py simuler` la compare aux films.
- `rendu.py calcules|930 <variables du démarrage> <sortie.wav>` rend un démarrage complet hors du jeu, dehors puis dedans, pour comparer les deux versions à l'oreille.
- Copier ensuite `sortie\sound` dans `common\sound` des sources du paquet, puis lancer `essai_2312\variante_930.py`, qui refait le préréglage `TBM960_Sons930`.
- Un son trop fort ou trop faible : sa ligne dans la liste `SONS` de `faire_sons.py`. Les nombres négatifs sont des niveaux dans le jeu, en LUFS ; −3 de plus, c'est deux fois moins de puissance.
- Dans le jeu : `enregistreur\Ecoute.exe <numéro du processus> fichier.wav <secondes>` enregistre le son du simulateur seul, `en_jeu\compare_jeu.py` le compare au calcul.

La version précédente, faite avant ces mesures, est gardée dans `sortie\nuit_2412` ; sa notice est `LISEZMOI_nuit_2412.md`.
