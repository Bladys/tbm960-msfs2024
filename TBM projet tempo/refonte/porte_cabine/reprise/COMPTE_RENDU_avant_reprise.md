# Porte cabine : compte rendu (25/12/2026)

Images : `avant_apres.jpg`, `images/t4_*` (essai complet 2048), `images/b23_*` (version finale, forme seule), `images/t4_c_ho|dh|hf.jpg` (photo réelle à côté du rendu).

## Fait
- **C1 garniture basse** : deux pièces moulées d'un seul tenant (`PC_GARNI_BAS`, `PC_GARNI_BOSSE`), renfoncement de l'escalier avec bossages, sangle, butoir ; coussin d'accoudoir cousu `[E]`.
- **C2 bord** : bande grise large striée et filet clair de 2 mm, chant noir, vis, ferrures arrière.
- **C3 bas** : structure noire continue (`PC_POUTRE`), trois crochets, gâches ; pan arrière d'environ 12 cm sur 7 après le dernier crochet, fermé par une joue noire nette.
- **C5 pointe** : dessous entièrement `noir_mat`, un trou de purge, rivets entiers.
- **Bas de porte** : beige par défaut. `TBM_PAROI_BASSE` = claire / sombre et `TBM_TABLETTES` = carbone / bois_sombre / bois_clair, comme `pieces_fus_cabine_meubles.py` : à régler ensemble.
- Levier, bouton, voyants et garnitures restent des pièces séparées. Le dedans est sur P ; sur D il reste tôle, baguette, feuillure, goussets, couronnes et charnière.

## Vérifié
| Contrôle | Résultat | Version |
|---|---|---|
| Triangles | 66 262 avant, 71 152 après (71 730 avec les étiquettes, plafond 72 000) | finale |
| Sommets | 74 759 avant, 63 431 après, soit 0,891 par triangle (1,128 avant) | finale |
| Trous (`controle_fus.py porte_cabine`) | aucun ; seul défaut signalé : son budget écrit à 67 000 | finale |
| Croisements (`collisions_fus.py`, min .04) | 24 couples, classés plus bas | finale |
| Niveau 1 à 47 % | 35 821 triangles, 40 724 sommets, écart .58 mm, aucun trou vu à 8 et 13 m | finale |
| Photos ho, dh, hf et 27 vues peintes | regardées en planche ; coins, crochets et bout arrière au même endroit que sur F-HAHF et N960DH | essai t4 |
| Bas sombre (`TBM_PAROI_BASSE=sombre`) | construit et rendu en forme seule (`images/sombre_*`) ; le coussin de l'accoudoir reste clair | finale |
| Groupes mobiles à l'identité, porte fermée | 59 sur 59 (`mouv_fus_porte_cabine.py` non modifié) | finale |

La version finale diffère de t4 d'une seule ligne de `champ_poutre` : t4 avait ouvert un creux au coin avant bas. Elle a été rendue en forme seule, **pas repeinte en 2048**. Dans `avant_apres.jpg`, la vue « coin avant bas » vient donc du tour 3, où ce coin est identique (0 point d'écart sur 47 197 testés).

## Croisements restants
- Voulus : 4 rotules de vérins (.28 à .36). D'avant la refonte : charnière / rebord (.20), poignée / cuvette (.04).
- **Vrai, petit** : crochet 3 / gâche, .04 po (1 mm) porte fermée, non corrigé.
- Probablement faux (pièces ouvertes, comptées par parité) : `PC_JOINT_PORTE`, `PC_CHANT_VIS`, `KARMAN_VIS_G` et `KARMAN_VIS_TETES_G`. Non prouvé pour les `KARMAN_VIS`.
- `PC_GARNI_HAUT` / `PC_REPERE_BANDES` (.34) : apparu quand la plaque du voyant est passée en triangle, contenu dans l'ancien volume ; sans doute faux, non prouvé.

## Non contrôlé
- Dans le jeu ; noms et animations du modèle exporté (`compare_modeles.py`) ; jours vus de la cabine porte fermée, tour final.
- Clarté de la bande grise face à la cible 105 à 116 : aucune mesure valable à éclairage égal.

## Faux ou estimé
- Crochets 50 à 87 mm trop loin du bord ; ouverture 102,5° au lieu de 107° ± 3 ; téton à téton 154 mm au lieu d'environ 190 `[E]`. Tout cela est dans le mouvement, laissé tel quel.
- À reprendre plus tard, visible seulement en gros plan : contour du coussin un peu anguleux, fin liseré noir sous le renfoncement, disque à peine visible autour des étiquettes (`pose_decor`, commun).

## Pour l'assembleur
1. Fichiers changés : `pieces_fus_porte_cabine.py` ; dans `pieces_fus_karman.py` (partagé avec un autre agent) seulement `coin_interieur`, `cloison_g`, `rivets_coin` (fonction nouvelle, hors de la liste du cahier) et leurs lignes de `pieces()`. Copies : `pieces_final.py`, `karman_final.py` ; départ : `avant/`.
2. Construire `porte_cabine`, `karman`, `escalier` ; cuire P, D, B, C, T ; peindre ; finaliser ; exporter ; `compare_modeles.py` ; `collisions_fus.py`. X, R, U et H sont les planches communes.
3. Porter à 72 000 le budget de `controle_fus.py`. Ajouter `poulie_brune` à `finitions.py` (remplacée par `rouge_brique`).
4. `karman` : 48 297 triangles pour 45 500 permis, et 4 pièces de carénage à bord ouvert (`KARMAN_CARENAGE_AV_*`, `DESSOUS_*`), hors de ma zone.
5. Pièces retirées : `PC_BOSSE`, `PC_JUPE`. Neuves : `PC_GARNI_BOSSE`, `PC_JOINT_PORTE`, `PC_GARNI_COUSSIN`, `PC_GARNI_COUSSIN_COUTURE`, `PC_GARNI_COUTURE`, `PC_TABLETTE_FILET`, `PC_COURONNE_CABINE`, `PC_LISERE`, `PC_FEUILLE_VIS`.
