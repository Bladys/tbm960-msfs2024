# Console, casier, bandeau du plafond : retours de la copie 6 (reprise du 26/12/2026, 23 h 50)

ETAT : les deux zones (console, planche_centre) sont RECUITES en 4096 et leur lumiere d'ensemble est refaite. Resultat regarde en grand sur un export d'essai prive (`essai2/`), pas dans le jeu. RIEN n'est exporte dans `cockpit_d/integration`, compile ni installe : le jeu montre toujours la copie 6. Cuissons faites simulateur ferme (tasklist verifie avant chaque etape).

## Ce qui est corrige (vu sur `planche.png` et les rendus de `repare/av` et `repare/ap`)
1. Soufflet. La tache etait l'ombre du levier AU REPOS cuite dans la lumiere d'ensemble. `lumiere_mobiles.py` cuit les pieces fixes sans les mobiles. Tache absente a REV, vers le quart de course, IDLE, entre IDLE et MAX, et MAX. Collerette au pied de la tige refaite (contour lisse, plus de polygone ni de pointes) ; essai de croisement tous les degres, de REV a MAX : 0.
2. Fente des volets : noir mat, fond ferme a 25 mm, lisere clair et dorures disparus.
3. Casier : volume unique de 25 cm. Tapis nervure supprime (il faisait un moire). Premiere cuisson de la reprise : plancher trop CLAIR en lumiere rasante ; matiere assombrie (27,28,29, rugosite .70) et relevement de lumiere baisse de .30 a .10, puis recuit. Grain regulier. La tablette y entre : 0 croisement sur sa course ; l'export neuf est bien reconnu par `integration/outils/tablette.py` (`casier_ouvert` = vrai).
4. Plafond : cadre blanc du haut remis en vue, lettres un peu agrandies (3,1 -> 3,3 et 2,0 -> 2,1 mm). Bord dentele : corrige par `borde_plafond.py` (5009 pixels, sans effet s'il est repasse), maintenant enchaine par `suite.sh export` entre l'export et l'integration (qui lie ensuite la meme carte dans `final/projet` et `final/essai`).

## Points du controle rejetes, et pourquoi
- « La collerette s'enfonce dans la toile » : faux. `heurts.py` sur l'ANCIEN maillage : aucun croisement a 5 angles. Le contour polygonal et les pointes, eux, etaient reels et sont corriges.
- « Collisions » CON_005/CONSOLE_DESSUS, SOL_001/PUITS, SOL_004/SOL_001, SOL_004/SOL_002 : fausses alertes. Le controle du socle essaie chaque axe seul, sans la translation liee du levier de volets ni la levee de la trappe. `trajets.py`, sur les vrais trajets et le maillage neuf : rien ne se touche. Les alertes restent donc dans `controle.json`.
- « CON_010 (selecteur) devrait etre ecarte de la lumiere » : non. Disque de revolution, creux seulement a l'interieur : son ombre est la meme a tout angle. SOL_002, elle, manquait vraiment et a ete ajoutee.
- « Loin de la lisibilite du 930 » : le 930 donne la qualite, le vrai 960 l'emporte ; sa fiche dit « interieur noir et profond ». Le casier reste donc sombre, volume lisible.
- Faces confondues de CON_001 (5 -> 72 au controle apres la collerette neuve) : voisins coplanaires, pas de superposition. `repare/confondues.py`, avec test de recouvrement : 0 paire de meme sens ; 6 de sens oppose (0,12 mm2 au plus), sans scintillement.
- « finitions inconnues : TBM960_IMMAT_POSTE » a la cuisson : deja la avant ; la plaque est ecrite par le jeu, sans image. Planche entiere comparee avant/apres a trois points de vue : rien d'autre que le casier n'a change.
- Fente : une photo du vrai 960 au flash montre des pieces vertes/dorees ; la consigne demande noir mat, suivie.

## Fichiers changes
Par la reprise :
- `cockpit_d/zones/console/outils/mobiles.py` (fonction `tige`) ; `brouillon/pieces_0.npz`, `pieces_1.npz`, `valeurs.json`, `trajets.json` ; tout `cockpit_d/zones/console/sortie/`
- `cockpit_d/zones/planche_centre/src/bandeau.py` (`logement`), `src/construit.py` (matiere `casier`, densite .40) ; tout `sortie/`
- `cockpit_d/socle/ensemble/console.*` et `planche_centre.*`
- ici : `lumiere_mobiles.py`, `suite.sh` (reecrit, passe par la file `bl`), `planche.py`, `planche.png`, `repare/`, `essai2/`
Par la premiere equipe : `console/outils/fixes.py`, `construit.py`, `plafond/src/superieur.py`, `donnees.py`, `plafond/sortie/gravures.json`, `integration/outils/tablette.py`.
Sauvegardes : `refonte/porte6/avant_montage/retours6_console_2/` (sources avant la reprise) et `retours6_console/` (sources avant la premiere equipe, `sorties/` des deux zones, `ensemble/` toutes les cartes de lumiere).

## A lancer (Git Bash)
    cd "/h/TBM 980/TBM 960/TBM projet tempo"
    bash refonte/retours_copie6/console/suite.sh            # etat : dit si tout peut partir a l'export
    bash refonte/retours_copie6/console/suite.sh export     # COORDINATEUR, simulateur ferme, quand TOUTES les zones sont pretes ; inclut le bord du plafond
Seulement si on retouche ces zones : `suite.sh cuit` (cuisson et lumiere, environ 4 min). Si quelqu'un passe `socle/ensemble.py` sur la console, la tache noire REVIENT : `suite.sh lumiere` (`etat` le detecte et bloque l'export).
La partie `export` de `suite.sh` n'a pas ete lancee ; ses morceaux ont ete essayes a part, sur copie. Si l'on exporte autrement, passer `borde_plafond.py` sur les cartes de l'export (`cockpit_d/integration/travail/jeu`), puis `SANS_EXPORT=1 TBM960_COPIE=final bash cockpit_d/integration/outils/reprend.sh`. Le passer seulement sur `final/projet` ne suffit pas : `final/essai` garderait les dents.
    venv/Scripts/python.exe -X utf8 -B refonte/retours_copie6/console/borde_plafond.py "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/travail/jeu/model/TBM960_COCKPIT_LOD0.gltf" "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/travail/jeu/texture/CKP_COQUE_ALBD.png" "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/travail/jeu/texture/CKP_COQUE_COMP.png" "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/travail/jeu/texture"

## Reste
- Exporter, compiler, regarder dans le jeu : non fait, ce n'est pas a cette equipe.
- Inscriptions du plafond « trop pales » : A TRANCHER PAR L'UTILISATEUR. Couleur NON changee (blanc 206, le meme que tout le poste ; la photo 08 du vrai 960 les montre grises et discretes), taille un peu augmentee.
- Le plancher du casier parait encore gris moyen vu de face. Sans doute le reflet du ciel dans mon rendu (hypothese, pas prouvee). A juger dans le jeu.
- La tablette rangee est 5 mm au-dessus du plancher (cote de la source, non mesuree sur l'export), sans support : elle flotte un peu.
- Rendus d'essai : les pare-soleil y paraissent transparents ; leur teinte est posee plus tard par `integration/outils/retouches.py`.

## Pour l'equipe lumiere
`suite.sh` a change : sans argument il ne cuit plus, il affiche l'etat. `lumiere_mobiles.py` s'appelle toujours de la meme facon ; `SOL_002` ajoutee aux mobiles, casier releve de .10 au lieu de .30. Les formes et les mises a plat de console et planche_centre datent maintenant de 23 h 45 : une carte de lumiere cuite sur les anciennes sorties (copie 6) ne leur convient plus. `lumiere_mobiles.py` doit passer EN DERNIER sur ces deux zones.

## Reste (suite)
- Lisere et ombre en blocs autour des creux OXYGEN et des lampes du plafond : meme carte de la coque, NON corriges. Correction de fond : equipe coque, `cockpit_d/zones/coque/travail/haut.py`, `plafond_bloc`, « noir_mat » -> « creme » sur la tranche.
- Densite de texture de planche_centre : environ 2,5 % de moins qu'avant sur les autres pieces (GAU_009 7,22 -> 7,04 px/mm), invisible. Le casier est a 2,94 px/mm.
- Lumiere de reference du poste : 0,0558 -> 0,0546, soit environ 2 % sur toutes les zones a l'export, invisible.
- Clic sur le logement de la tablette : pas essaye en jeu.
- Meme defaut d'ombre de piece mobile possible sur les volants : non verifie.
- `essai2/projet` contient des liens vers les fichiers de l'integration : ne pas y ecrire sur place (on peut effacer le dossier).
