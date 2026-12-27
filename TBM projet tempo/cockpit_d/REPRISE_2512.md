# Reprise du cockpit détaillé, 25 décembre 2026, 6 h 25

L'utilisateur vient d'écrire : « Que tout les agents reprennent leur travail ». La pause est levée (`outils/PAUSE` enlevé). Chacun repart de la partie REPRISE en tête de son `JOURNAL.md`, puis de cette page.

## 1. Ce qui a changé depuis hier soir

- **Quinze auteurs refont le reste de l'avion** dans `refonte\` : moteur et capot, portes, trains, hélice, extérieur, cabine et sièges passagers. Ne rien écrire dans `refonte\`, `avion\`, `stable_070` ni `atelier\` ; les lire est permis.
- **Le PC est partagé.** Un régulateur endort les Blender sans fenêtre en trop : six à la fois pour tout le monde, deux quand le jeu est ouvert, les plus anciens d'abord. Un travail peut donc attendre son tour en silence. En pratique :
  - passer toujours par `outils/tour.sh`, avec une durée large (`DUREE=2400` ou plus) ;
  - un seul Blender à la fois par agent, et seulement quand un calcul sans Blender ne suffit pas ;
  - pas de rendu en grande taille pour une simple vérification.
- **Jeu** : j'y fais un essai de matières jusque vers 6 h 45. Personne d'autre que le coordinateur ne lance, ne ferme ni ne commande le jeu, et personne ne compile.

## 2. Le niveau demandé cette nuit par l'utilisateur

- « tout les objets 3d doit atteindre un niveau très détaillé ».
- « tellement de qualité que je veux que mes siège soit comme ça (la qualité pas forcément la couleur) » : photo `pause_2412\retour_2512\cible_10_qualite_des_sieges.png`. Elle vaut aussi pour les deux sièges du poste.
- Tout en PBR 4K, adapté à MSFS 2024.

## 3. Matières communes avec la cabine

La cabine et le poste se voient ensemble : même cuir, mêmes coutures, même garniture, même moquette. Les matières communes sont prêtes dans `refonte\commun\` (`details\`, `bandes\`, `tole\`, réglages dans les `.json`) et leur mode d'emploi est dans `refonte\CONSIGNES_CABINE.md`. Si ta zone porte du cuir, de la garniture, du ciel ou de la moquette, reprends ces grains et ces coutures à la même échelle, et les mêmes teintes. Le reste de tes cartes 4K ne change pas.

Trois pièges trouvés cette nuit :

- l'exporteur officiel n'écrit jamais la force du grain (`detailNormalTexture.scale`) : après l'export, `refonte\avion\src\grain_force.py <dossier des modèles>` la remet d'après le nom de l'image `TBM960_DETAIL_*` ;
- l'exporteur réécrit les fiches `.png.xml` : les reposer après chaque export ;
- `+NOREDUCTION` et `+NOREDUCE` n'ont aucun effet ; `+QUALITYHIGH` marche.

## 4. Raccords avec la refonte

- **Porte pilote** : refaite par `refonte\porte_pilote` (garniture, bague de poignée, voyants, fente arrière). Le poste s'arrête au bord intérieur du cadre.
- **Parois et plafond de la cabine** : `refonte\cabine_parois`. Moquette et sol : `refonte\cabine_meubles`.
- Le fuselage est coupé en quatre modèles : FUSELAGE, EMPENNAGE, PORTES, CABINE. L'intégration finale du poste se fera avec ce découpage.

## 5. Ordre

1. comportements : zones de clic, tout de suite, car l'intégration les attend.
2. coque, volants, plafond, sieges, planche_cotes, planche_centre, console : finir les formes, puis un seul passage complet en 4K chacun.
3. socle : passe de contrôle du code écrit hier et jamais exécuté, puis assemblage quand les sept zones sont livrées.
4. integration : copie 3 bis dès que les zones de clic et les cartes de coque, volants et plafond sont là. Ne pas compiler : prévenir le coordinateur.
5. g3000 : ses derniers contrôles, puis les défauts d'écran relevés hier (partie 4 de `pause_2412\REPRISE.md`).

## 6. À rendre

Le `JOURNAL.md` tenu à l'heure, des images avant et après de sa zone dans son dossier `images`, et à la fin un compte rendu court : ce qui est fait, ce qui a été contrôlé et comment, ce qui reste faux ou estimé.

## 25/12, 7 h 10 : ce que le jeu a montré (planche d'essai, soleil à 34°)
Ces résultats priment sur les anciens cahiers.
- **Grain des cuirs, garnitures, ciel, cuir perforé, moquette** : la carte de détail marche, sans rien ajouter aux sommets. Un alpha de sommet à 0 efface le grain à cet endroit. La force est lue : à 1,0 le grain du cuir est un peu gros à 30 cm ; viser 0,5 à 0,7 pour un cuir fin comme sur la photo cible, avec les plis peints dans le relief.
- **Vernis** : abandonné. Il rend le noir gris et pâlit le rouge. Garder la peinture standard, rugosité 0,12.
- **Bandes H et N, vis, joints, étiquettes** : elles marchent, sans rectangle autour. Sur du blanc, les vis restent discrètes : ne pas compter sur le relief seul pour une vis qui doit se voir à 2 m.
- **Glace des feux** : la couleur du verre teinte ce qu'on voit au travers. Une couleur sombre éteint le feu. `verre_feu` est maintenant clair (.93 .95 .97, alpha .04) dans `msfs.py`. Même règle pour tout verre de feu, de lampe ou d'instrument.
- **Boudins de dégivrage** : rugosité 0,20.
- **Ombre peinte par la couleur des sommets** : elle marche.
- **Taille des images** : au réglage de textures du joueur, le jeu réduit chaque image de moitié, quoi qu'on écrive dans la fiche. Un détail d'un pixel disparaît : une gravure, une lettre ou une couture doit faire au moins deux pixels de large, trois si elle doit se lire.
- **Rubans et lampes de cabine** : 500 cd/m² éblouit déjà la nuit ; viser 150 à 300, avec une couleur chaude, et laisser l'intensité suivre le bouton.


## 25/12, 8 h 35 : attendre sans fatiguer le PC (tous les agents)
Les boucles d'attente prenaient la moitié du processeur : 50 petits programmes lancés par seconde. Règles :
- une boucle qui guette un journal dort **20 s au moins** entre deux regards (`sleep 20`), avec un seul `grep` par tour ; jamais deux boucles sur le même fichier ;
- mieux : lancer le calcul long en arrière-plan et attendre sa notification, sans boucle ;
- ne jamais relancer un calcul déjà en file.

## 25/12, 8 h 55 : la file passe par ordre d'arrivée
`outils/tour.sh` fait passer la demande la plus ancienne en premier (billets dans `outils/file`). Une demande relancée garde sa place avec `ARRIVEE=0653` (heure de la première demande) devant la commande. Ne pas tricher sur l'heure. La coque utilise 0600 : elle passe devant, la copie 4 l'attend.
