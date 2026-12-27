# Journal : câbles, tresses, connecteurs, équipements, moteur PT6E-66XT

Repère : pouces, x vers la gauche de l'avion, y vers le haut, s vers l'arrière. [V] lu sur la vidéo du vrai 960, [E] estimé.

## Écarts à corriger, par importance pour l'œil (vrai / nous)
1. Compresseur et alternateur : aluminium moulé clair et granuleux, vraies vis / plastique bleu-gris lisse.
2. Câbles du démarreur : gros câbles noirs qui sortent des gaines rouges et vont aux bornes / quatre bouts coupés en l'air, quatre doublons courts sur les bornes.
3. Grosse tresse verte : maille fine, boucles serrées contre les gaines rouges, manchon gris étiqueté / rayures en biais, bout coupé à droite.
4. Bas gauche : gaine crème à bouche évasée d'où sortent des câbles noirs rayés / ruban plat à côté de la gaine, bouche absente.
5. Connecteurs : corps nickelé, bague moletée, joint bleu, manchon noir, attache bleue / cylindres lisses, parties effacées à l'export.
6. Démarreur, boîtier d'allumage, régulateur, passe-cloisons : morceaux effacés à l'export (coques ouvertes retournées).
7. Carter d'accessoires, réservoir d'huile, bouchon : formes justes mais lisses, peu de vis, bouchon à facettes.
8. Moteur avant (réducteur, bride C, régulateur d'hélice) : 58 000 triangles que personne ne voit.
9. Allumeurs et leurs câbles, sonde de couple, tube de bride C : bouts à 0,4 à 2 in l'un de l'autre.

## Mesures
- Couleurs du vrai : voir refonte/chaine_moteur/DEMANDES.md.
- Caméras video= de l'outil commun : décalées de 3,98 in en longueur, corrigées dans travail/regarde_cm.py ; superposition contrôlée sur 865d, 874, 877, 906.
- Triangles de départ par pièce : travail/compte_avant.json (essais) et tableau du compte rendu.

## Suivi
- 03:00 à 03:35 : lecture, images de départ (images/avant/), copie des sources (avant/), planches par pièce (images/avant/pieces/), atelier sans Blender (travail/atelier.py : triangles, coques ouvertes ou à l'envers, tubes), mesures de couleurs.

> **Coordinateur, 25/12, 7 h 10** : lire la fin de `refonte/CONTRAT.md` (« ce que le jeu a montré ») et relire `cables_moteur/A_LIRE_MAINTENANT.md` avant le compte rendu ; dire dans le compte rendu ce qui a été appliqué.

- 03:35 à 06:55 (prédécesseur) : toutes les fonctions de la zone réécrites en brouillon (`travail/neuf_*.py`, posées par `pose.py` sur la copie d'essai `essais/cables_moteur/src`), quatre tours devant les photos (`images/t1` à `t4`), construction complète et tri des faces vues à 06:16.
- 06:55 à 07:26 (reprise) : contrôles sans Blender. `bouts_cm.py` (bouts libres), `plis.py` (coudes anguleux), `chocs_cm.py` (câbles qui traversent une pièce), `sens.py` (coques à l'envers). Corrigé : fiche crème du compresseur en l'air, câbles rayés qui entraient dans la gaine rouge, bossage du retour d'huile. Demandes écrites dans `chaine_moteur/DEMANDES.md` ; réponse de la chaîne à 07:55 : teintes `or_support` et `or_verin` changées, dos du cône ajouté au tri des faces.
- 07:46 à 08:10, cinquième tour. La file d'attente de Blender étant pleine, nouvel outil `dessin_cm.py` : la forme seule, en 15 secondes, aux caméras des photos et en vue libre (`images/t5/d_*.jpg`, `m1` à `m3.jpg`). Toutes les vues obligatoires regardées. `caps_cm.py` cherche les disques de bout de câble qui restent visibles. Vu et corrigé : le grand faisceau du dessus commençait par un bout ouvert en l'air (il part maintenant d'une prise au sommet du boîtier d'accessoires [E]) ; la jonction avant du faisceau (s 18,3) était décalée de son manchon ; le câble blanc de la fiche droite de la grosse tresse ressortait du faisceau (manchon ajouté) ; trois drains sans écrou sur le carter ; manchons percés par leur câble dans les coudes serrés.

- 08:10 à 09:15 : fil n153 de l'alternateur refait plus bas, sous la courroie étroite, deux colliers. Rendus Blender du cinquième tour (`images/t5`). Premier transfert dans avion/src vers 09:10.
- 09:15 à 09:31 : câble blanc de la fiche droite qui perçait le côté de son manchon, corrigé. Construction complète : câbles 200 triangles et avant du moteur 29 au-dessus du budget, allégés (trois câbles à 10 côtés, silhouettes). Dernier transfert à 09:30.
- 09:31 à 10:07 : cuisson, peinture et rendus avec matières (`images/t6`), sixième tour. Des colliers semblaient manquer sur les tuyaux inox : défaut de l'outil d'image (début de nom), pas des pièces. Dernière construction : budgets tenus.
