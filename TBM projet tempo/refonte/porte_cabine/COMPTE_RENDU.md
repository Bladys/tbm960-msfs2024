# Porte cabine : compte rendu de la reprise après jugement (25/12/2026, 17 h 50)

Images : `avant_apres.jpg` (départ de la refonte à gauche, version finale à droite), `images/r1_*`, `reprise/img/h1_*`. Tout vient de l'essai complet 2048 fait avec la source finale (`pieces_final.py`).

## Les 11 défauts du juge
| N° | Défaut | État |
|---|---|---|
| 1 | Plaque noire triangulaire, coin arrière bas | **Corrigé** : pièce retirée, le pan de garniture se ferme par un bout arrondi (`h1_g_coin_ar_30`, `h1_930_8`). Reste une petite encoche sur l'arête, vue à 30 cm. |
| 2 | Dessous de tablette vu à l'envers | **Corrigé** : tablette et filet sont deux volumes fermés ; rendu à une face sans trou (`h1_jeu_tablette_dessous`). |
| 3 | Coin avant bas de la niche déchiré | **Corrigé** : pied d'un seul tenant (`h1_g_coin_av_30`). Le bout du filet inox y dépasse un peu, visible à 30 cm. |
| 4 | Garniture basse : éventails, bossages ondulés | **Corrigé** : normales pondérées par les surfaces, bossages de même hauteur, bords nets (`h1_face_1m`, `h1_bas_1m`). |
| 5 | Poche d'accoudoir | **Corrigé** : poche creusée, gros bourrelet, coussin bombé cousu (`h1_accoudoir_30`). Coussin estimé. |
| 6 | Hublot « autocollant » | **Corrigé** : deux cadres emboîtés, joint noir, baie bombée (`h1_hublot_face`), pièce `PC_HUBLOT_CADRE`. |
| 7 | Sangle plate | **Corrigé** : textile de 2 mm avec dessous, boucle, deux attaches vissées (`h1_sangle_30`), pièce `PC_SANGLE`. |
| 8 | Ferrures du chant | **Corrigé** : platines satinées chanfreinées, vis dorées, galet bagué, poulie brune, câbles gainés (`h1_g_chant_ar_30`). |
| 9 | Croisements | **En partie corrigé, en partie réfuté, le reste laissé** : voir plus bas. |
| 10 | Bout arrière de la tablette | **Corrigé** : bout arrondi, garniture haute arrêtée sur la même ligne (`h1_tab_ar_30`). |
| 11 | Budget et noms | **Laissé** : 71 802 triangles sous le plafond validé de 72 000, mais `controle_fus.py` porte encore 67 000 (fichier commun). Karman : autre auteur. `PC_BOSSE` et `PC_JUPE` n'existent plus. |

## Croisements (n° 9)
- `collisions_fus.py` : 23 couples (25 chez le juge, 8 au départ). Il compte par parité et se trompe sur les pièces ouvertes.
- `reprise/croise.py` cherche les vraies intersections de triangles dans 13 positions de porte : 21 couples au départ, 29 chez le juge, **26 maintenant**.
- **Réfutés**, aucun triangle ne se coupe : `ESC_*` et `PC_DOIGT_AV` avec `PC_JOINT_PORTE`, `ESC_*` avec `PC_CHANT_VIS`, `KARMAN_VIS_G` et `KARMAN_VIS_TETES_G` avec rebord, joint et tôle, `PC_GARNI_HAUT` avec `PC_REPERE_BANDES` (`reprise/img/croise_final.txt`). Limite : une pièce entièrement enfermée dans une autre ne serait pas vue par ce test.
- **Corrigés** : crochet avec gâche, seuil et contremarche.
- **Restent, absents au départ** : gousset / rebord (.16 po au plus), joint / rebord et garniture haute / habillage haut (.04), cloison karman / tôle, joint / joint de porte, poignée / embase (.02), crochet / poutre (.005). Les autres existaient au départ : rotules, câbles, charnière, vérin avant / habillage haut (120 paires, 124 au départ).

## Vérifié sur la version finale
| Contrôle | Résultat |
|---|---|
| Triangles des pièces | 66 262 au départ, 71 152 chez le juge, 71 224 maintenant |
| Avec les étiquettes | 71 730 chez le juge, 71 802 maintenant (plafond 72 000) |
| Sommets | 74 759 au départ, 63 614 chez le juge, 64 043 maintenant, soit 0,899 par triangle |
| Trous (`controle_fus.py`) | aucun ; seul défaut signalé, le budget de 67 000 |
| Jour porte fermée, 5 vues | aucun pixel magenta |
| Rendu à une face, 3 vues | aucun trou vu |
| Photos ho, dh, hf | comparées à la photo sur l'essai précédent (g1), refaites et ouvertes sur la version finale (`reprise/img/r_*_cabine.png`) : forme générale en place |
| Mouvement | `mouv_fus_porte_cabine.py` identique au départ |

## Non contrôlé
- Dans le jeu ; noms et animations du modèle exporté ; niveaux de détail éloignés de la nouvelle version ; bas sombre (`TBM_PAROI_BASSE=sombre`) avec les nouvelles pièces.

## Faux ou estimé
- Estimés : coussin, largeur et attaches de la sangle, largeur des cadres du hublot, profondeur de la poche. Câbles gainés de noir à la demande du juge, alors qu'une photo réelle suggère de l'acier nu.
- Laissés, dans le mouvement : crochets 50 à 87 mm trop loin du bord ; ouverture 102,5° au lieu de 107° ± 3.

## Pour l'assembleur
1. Fichier changé par cette reprise : `pieces_fus_porte_cabine.py` seul (`karman`, `mouv` et `dessins` non touchés).
2. Construire `porte_cabine`, `karman`, `escalier` ; cuire P, D, B, C, T ; peindre ; finaliser ; exporter ; `compare_modeles.py` ; `collisions_fus.py`.
3. Demandes : budget à 72 000 dans `controle_fus.py` ; `poulie_brune` dans `finitions.py` (`bois_vernis` la remplace).
4. Karman, pour son auteur : 49 707 triangles pour 45 500 permis ; 4 carénages à bord ouvert (`KARMAN_CARENAGE_AV_*`, `DESSOUS_*`). Son fichier a changé à 15 h 42 ; cet essai contient cette version.
