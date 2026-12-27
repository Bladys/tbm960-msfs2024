# RETOUR DE L'UTILISATEUR SUR LA COPIE 6 (26/12, 22 h 00) : dix photos + « fais une examen par toi-même »
Photos : `refonte/retours_copie6/photo_01.png` … `photo_10.png`. NÔTRES (défauts) : 01, 02, 03. 930 (modèle de qualité à atteindre, à comprendre sans rien copier : ni maillage, ni image, ni texte) : 04 à 10.
Nos vues au même endroit, lumière du ciel seule (= à l'ombre, comme en jeu) : `n1 n2 n4 n7 o3 o5 o6 o7 o9 o10 .jpg` ; planches `n_a.png`, `o_a.png`, `zoom_a.png`.

## Causes déjà PROUVÉES (coordinateur)
- A. Photo 02, grandes taches sombres sur la paroi du copilote : l'OMBRE CUITE (canal rouge de TBM960_CABINE_PAROIS_COMP) a été calculée avec l'ancienne coque simple (atlas « K ») encore dans la scène de `cuire_fus.py`. Preuve : `c2.png`. À corriger par le coordinateur (OMBRENT sans K, recuisson C, P, G, S, T).
- L'occulteur (COCKPIT_OCCULTEUR) est HORS DE CAUSE (`occ_m2.png`).
- Mes contrôles d'avant noyaient l'ombre cuite sous un soleil sans ombre : utiliser désormais `refonte/porte6/vue_ciel.py`.
## Zones
1. CASQUETTE (équipe casquette) : photo 03 = notre bout gauche : déchiré, coupé net, grain étiré, facettes, gros grain ; il flotte devant le montant. Modèle : 06 et surtout 08 (grand lobe lisse, mat, qui s'arrondit puis descend en s'effilant le long de la planche, bout rond, posé contre le montant). Les DEUX bouts. Sources : `cockpit_d/zones/coque/`.
2. PORTE PILOTE (équipe porte) : photo 07 : de l'œil du pilote, la prise de main se LIT sur le montant (creux moulé côté vitre dont on voit la joue et la fente) et l'étiquette HANDLE HERE est grande, face au pilote, juste au-dessus. Chez nous (`o7.jpg`) étiquette minuscule, à moitié tournée vers la vitre, creux invisible, silhouette ondulée. Garder : creux côté vitre, doux, peu volumineux (demandes de l'utilisateur, `refonte/porte6/DEMANDE_PRISE_DE_MAIN.md`). Photos 04, 06 : coin bas de porte lisse d'un seul tenant. Photo 10 : le bas du montant/seuil porte un capot rembourré ; chez nous (`o10.jpg`) le mécanisme de l'échelle est à nu devant le siège. Aussi : les deux petites marques noires sous l'accoudoir du copilote (photo 02, vers x 900-980, y 600-635) et la fente noire irrégulière au-dessus de l'accoudoir (`m2.jpg`).
3. CONSOLE ET CASIER (équipe console) : photo 01 : tache noire déchiquetée sur le soufflet du levier (ombre cuite du levier au repos, restée quand il bouge ?), parois dorées dans la fente des volets, fente nue ; photo 05 : casier du 930, profond et lisible (joues, plancher, fond) ; le nôtre (`o5.jpg`) est plat, avec une marche inexpliquée. Photo 09 : bandeau du plafond du 930, comparer au nôtre (`o9.jpg`), corriger seulement ce qui est moins bien fini.

## Trouvé en plus par le contrôle automatique (coordinateur, 22 h 20) : `refonte/porte6/ombres.py`, images `ombres/c6_*.jpg`, `ombres/vue1.png` (rouge = trop sombre alors que la forme est dégagée)
- Preuve de la correction A : `preuve/preuve.png` (cuisson d'essai 1024 sur le processeur, sans K : la paroi redevient claire).
- Ceintures des sièges pilotes (zone sieges) : ombre cuite presque noire sur toute la sangle → à recuire sans le dossier collé dessous, ou à borner.
- Deux ovales sombres au plafond au-dessus des masques, intérieur des logements de masque, haut du montant central, embouts des pare-soleil, flancs près des pédales (CKP_COQUE__GARNITURE), bas de paroi : revoir après la recuisson sans K ; ce qui reste vient des zones du poste (coque, plafond, sièges).
- Le contrôle n'est qu'un repère : dans un creux fermé loin de l'œil (fond des pédales) le rouge peut être juste.

## Zone 1, AJOUT DE L'UTILISATEUR à 22 h 45 (bloquant) : photo_11.png, bosse du dessus de casquette mal fondue (trait en triangle) + grain trop gros et trop brillant
Détail, causes et résultat attendu : `refonte/retours_copie6/casquette/DEMANDE_BOSSE.md`. Le contrôle REFUSE la casquette si la bosse montre encore une ligne de raccord ou si le grain n'a pas été repris.

## Zone 2, AJOUT DE L'UTILISATEUR à 22 h 55 (bloquant) : photo_12.png (modèle) et photo_13.png (nôtre), fente d'air du coin de la vitre de porte + bords doux
Détail et place confirmée sur deux vrais 960 : `refonte/retours_copie6/porte/DEMANDE_FENTE.md`. Le contrôle REFUSE la porte si la fente n'épouse pas l'arrondi de la vitre ou si le coin garde une arête vive.
photo_12.png montre aussi le bout de casquette attendu en zone 1 : lobe large, arrondi, qui descend en s'effilant et finit rond vers le milieu du panneau latéral.

## LECTURE OBLIGATOIRE POUR LES TROIS ZONES (23 h 20) : vrai 960 filmé en 4K, donné par l'utilisateur
`refonte/porte6/refs/video_n1253c/FICHE.md` et ses 25 images. Elle l'emporte sur le 930. Zone 1 : points 6 à 9. Zone 2 : points 1 à 5, 11, 14 (dont la prise de main du copilote, qui manque chez nous). Zone 3 : points 10 et 12. Le contrôle compare à ces images et refuse ce qui s'en écarte visiblement. Le mot « bloquant » vaut pour les points 1, 2, 3, 6, 8 et 9.

## Zone 2, REMARQUES DU COORDINATEUR sur `porte/planche.png` (23 h 25), bloquantes pour le contrôle et la réparation
1. **Prise de main du pilote : REFUSÉE en l'état.** La planche montre une poche creusée dans la FACE INTÉRIEURE du montant. L'utilisateur a dit : « elle devait être vers la vitre et pas de l'intérieur », « adouci et largement moins volumineux ». Le vrai 960 (images 02 et 24) lui donne raison : aucune ouverture dans la face intérieure, seulement un bossage doux qui dépasse sous le bord de l'ouverture, vers la vitre ; le creux des doigts est derrière, côté vitre. Cotes en proportions : FICHE.md, point 1. L'étiquette HANDLE HERE reste, sur la face intérieure au-dessus du bossage, entière et lisible depuis le siège, plus petite que sur la planche (sur la photo 07 elle prend moins de la moitié de la largeur du montant).
2. **Prise de main du copilote : à ajouter**, FICHE.md, point 2.
3. **Fente d'air** : encore vue par la tranche, donc encore mal placée. Appliquer `porte/DEMANDE_FENTE.md` et FICHE.md, point 3 (plaque en gélule accolée au joint de la vitre, qui suit le coin).
4. **Voyants verts** : plus petits, à fleur, sans grosse bague (FICHE.md, point 4), et les garder RAYÉS VERTS : sur la planche « après » ils sont devenus gris.
5. Bons, à garder : plaque des limites, prises casque du copilote, capot devant l'échelle.

## Zone 4 (23 h 30) : ombres enregistrées, équipe à part, `refonte/retours_copie6/lumiere/DEMANDE_LUMIERE.md`. Les trois autres équipes ne touchent ni à `cuire_fus.py`, ni à `cuissons.sh`, ni à `cockpit_d/socle/ensemble.py`.

## Remarques du coordinateur sur les planches de 0 h 23 (pour le contrôle et la reprise)
- Porte : prises de main au bon endroit, à garder. Mais la nôtre dépasse d'environ 10 % de la longueur du bord oblique contre 6 % sur le vrai (image 24), et ses coins sont plus secs : la réduire et l'adoucir (« largement moins volumineux », dit l'utilisateur). Même chose côté copilote. Étiquette HANDLE HERE : la redresser pour qu'elle se lise depuis le siège.
- Casquette : déchirure et ligne de la bosse disparues, à garder. Bout gauche encore plus maigre que sur le vrai (image 04) : le lobe du haut doit être plus large et plus rond avant de descendre. Grain : invisible sur la vue « après », vérifier qu'il existe bien (petits galets doux, image 13), une surface toute lisse ferait plastique.
