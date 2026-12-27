# Journal : hélice et cône, cales de roue, tablette

T = `H:/TBM 980/TBM 960/TBM projet tempo`. Dossier : `T/refonte/helice_cales_tablette/`. Essais : `T/refonte/essais/{helice,cales,tablette}/`.
Copies de départ : `avant/` (scripts d'hélice, atelier des cales, tablette, deux `finitions.py`, `exporter.py` de l'atelier).
Pour reprendre à ma place : lire d'abord les listes d'écarts, puis « Avancement » tout en bas.

## 1. Écarts à corriger, par importance pour l'œil

### Hélice et cône (photos : `ref/4ycod7.jpg` 960 noir de près, `ref/g6r4gp.jpg` nez de face, `ref/y3272o.jpg` face avant de pale, rendus officiels `refs/user/u10` à `u14`)
1. Dos des pales : blanchi par le soleil (rugosité 0,41 partout). Le vrai est noir mat, sans reflet.
2. Découpes du cône : dedans clair (aluminium nu, moyeu beige) et bord usé brillant. Vrai : noir dedans, bord net et sombre ; seule la jante de la cloison arrière reste claire.
3. Cône : brillant moucheté (rugosité 0,31 ± 0,05, couleur ± 18 %). Vrai : laque unie.
4. Rectangle pâle autour de l'emblème : la livrée recopie un carreau de peinture nuageuse. Peinture de base unie = plus de rectangle.
5. Moyeu : 31 762 triangles que rien ne laisse voir ; en échange, pied de pale, collier, contrepoids et fils un peu simples.
6. Bavures brunes derrière le bord du cône.
7. HELICE_INTERNE : 48 962 triangles qui ne servent nulle part.

### Cales (photo : `T/cales/recherche/vues_tbm/crops/F_n960sa_nez_x14.png`)
1. Bande orange sur toute la longueur ; vraie : les deux tiers, bout arrondi, plus orange que jaune.
2. Corde : 12 400 triangles sur 16 200.
3. Caoutchouc lisse et un peu brillant : grain moulé, arêtes usées, matité.

### Tablette
1. Aplats de couleur dans une image de 512 × 256, sans relief : vrai dépliage, jeu 2048.
2. Deux trous de 6 × 3 mm aux coins du dos.
3. 114 pièces minuscules (2 409 triangles) à fondre dans le relief.
4. Coque, tranche, haut-parleur, prise, joint du verre, mousse des griffes, vis : tout est à dessiner.

## 2. Dangers trouvés
- `refonte/avion/projet/texture/*.png` : fichiers à **12 liens physiques** (dont les copies stables). Écrire dedans les change tous. Toujours écrire à côté puis `os.replace`. `peindre.py` d'hélice écrivait en place : corrigé.

## 3. Avancement

### 25/12 03:25 à 03:47, première passe d'écriture
- Hélice : `construire.py` (pièces internes retirées, squelette posé avant le rangement, triangles jamais vus retirés par `outils/vus.exe` à six calages puis contrôlés par 1 100 caméras, résultat gardé dans `faces_vues.npz`), `cuire.py` (laque unie, saleté divisée par quatre, occlusion avec le cône en place), `peindre.py` (devant satiné 0,40, dos mat 0,78, plus de nuages, COMP et relief en 2048, écriture à côté puis remplacement), `finaliser.py`, `exporter.py` (plus de HELICE_INTERNE, coque du cône replacée par `UV_CONE`). Première construction en cours.
- Cales : ruban orange de 200 mm sur 300, corde d'un seul tube à trois lobes (5 760 triangles au lieu de 12 400 avant retrait des faces cachées), galbe et fils dans le relief, caoutchouc 0,72, saleté divisée par quatre. À construire.
- Tablette : `coque.py` (peau continue : plus de trou aux coins), 236 petites pièces fondues dans le relief, `cuit_tablette.py` (dépliage et cuisson depuis les pièces entières), `peint_tablette.py`. Premier passage de `fabrique_tablette.py` en cours.


### 25/12 03:47 à 05:50, premiers tours devant les images
- Hélice, premier modèle complet (essai e1) : dos des pales uni et mat au soleil (vu, `essais/vues/p3_e1.jpg`), devant et bord nickelé inchangés. Mécanisme encore trop lourd (57 000 triangles) : la règle « vu depuis une fraction des directions » gardait des faces de moins d'un dixième de millimètre à l'écran. Nouvelle règle, en pixels : 1 108 caméras à 25, 45 et 90 cm, six calages, une face reste si elle couvre 60 pixels en tout ; puis on retire et on rend toute face dont l'absence ouvrirait un jour. Résultat : 64 000 -> 32 332 triangles pour le mécanisme, 6 886 -> 5 521 pour les vis et la cloison du cône, aucun trou vu.
- Puis `allege()` dans `construire.py` : réunit les facettes d'une même surface tant que l'écart reste sous 0,1 à 0,5 mm selon la pièce, en gardant bords, matières et normales.
- Cales : reconstruites, bande orange aux deux tiers, corde ronde ; grain, filets de l'extrusion, traces de scie, arêtes blanchies ajoutés dans le relief et la couleur.
- Tablette : essais e1 à e3. Trouvé et corrigé : dalle et coque à facettes aux coins (contours plus fins), palette lue au mauvais endroit pour les matières 16 à 19, bascule rouge sans reliefs, + et - effacés. Trouvé et en cours : tirets clairs le long du filet de titane (les pièces d'origine cuites sous ma coque continue n'ont pas tout à fait la même forme : la coque se cuit maintenant sur elle-même).

> **Coordinateur, 25/12, 7 h 10** : lire la fin de `refonte/CONTRAT.md` (« ce que le jeu a montré ») et relire `helice_cales_tablette/A_LIRE_MAINTENANT.md` avant le compte rendu ; dire dans le compte rendu ce qui a été appliqué.

### 25/12 06:54, reprise après l'arrêt pour changement de réglage
- Fichiers relus : `etape1.blend` de l'hélice (essai e2, 06:40) complet ; 51 115 triangles dans le fichier maître, donc 38 787 pour PROP_DETAIL : encore trop, et `corrige_construire3.py` (jugement triangle par triangle) n'avait pas été appliqué. Il l'est maintenant, avec un seuil de 200 pixels sur 240 millions au lieu de 60 (copie d'avant : `avant/construire_e2.py`).
- `outils/blj.sh` respecte aussi la file commune (`refonte/ATTENTE`).
- En file : `outils/file_2.sh` (faces vues e3, et matières de l'essai e2 en 2048 puis ses douze vues), `outils/file_tab.sh e4 up` (tablette), cales e5 en 2048 (essai_atelier, fin_cales.sh vxm, vues_cales.sh avant et e5).
- Contrat, 7 h 10 : le jeu réduit chaque image de moitié au réglage du joueur ; tout trait utile doit faire au moins deux pixels.
- 07:50 : faces vues e3 calculées (22 449 triangles du mécanisme au lieu de 32 332, aucun à rendre). Les étapes attendaient une place chacune : `outils/suite.py` les enchaîne maintenant dans un seul Blender (liste écrite par `outils/prepare_suite.py`, lancement par `suite <liste.json> <journal>` de `outils/blj.sh`). Suite 1 : cales e5 2048 + contrôles + vues avant et e5, tablette e4 cuisson + vues, hélice e3 complète + vues. Journal : `essais/suite_1.log`.
- 09:17 : première suite complète passée sans échec (22 étapes, un seul Blender ; `suite.py` reprend maintenant après un arrêt brutal, fichier `.fait`). Hélice e3 : 52 850 triangles au niveau 0 (81 053 avant), cales e5 : 11 461 par roue (16 144 avant), tablette e4 : 14 238 (16 963 avant).
- Images e3 / e4 / e5 ouvertes. Bon : dos des pales uni et mat, cône uni sans moucheté ni rectangle, coins du dos de la tablette refermés, bande orange aux deux tiers. Faux, corrigé ensuite : reflet cassé en bandes sur le bord poli (l'allègement couchait des normales vers le chanfrein : écart permis ramené de 24 à 6 degrés, `ANGLE` dans construire.py), rondelles des vis dentelées, filets de la tablette pointillés (9 % de normales prises sur la pièce voisine : remises à plat dans peint_tablette.py), arêtes des cales trop grignotées, nœuds de corde trop lourds.
- 09:30 : contrôles sans Blender : compare_modeles hélice, cales, tablette = 0 échec ; livrée N530VX refaite sur les nouvelles pales (livree_pales.py), emblème et trait jaune identiques à l'œil.
- 09:34 : `suite_2.json` en file : cales e6, tablette e5, hélice e4 (cuisson 4096), vues lointaines du niveau 1, recherche des trous.
- 10:42 : `suite_2.json` finie sans échec. Hélice e4 (cuisson 4096) : 52 993 triangles au niveau 0, 22 975 au niveau 1 ; vues du niveau 1 à 8, 10 et 13 m propres. Animation identique (0,0000 mm, 0,04 degré), jeu pale et cône 10,0 mm au plus serré, comme avant. Cales e6 : 8 519 par roue, arêtes adoucies.
- Trous : cales moins qu'avant ; tablette : les fentes signalées laissent voir le dos de la tablette 0,2 mm derrière (rien à l'œil) ; un vrai jour d'un pixel sous le bord de la vitre, fermé (tour du verre prolongé de 2,6 mm sous l'écran). Hélice : test refait avec le capot en place et la version tournante cachée.
- Reste vu et corrigé pour e5 : bandes vers l'avant du bord poli (la limite des faces cachées était simplifiée à 1,6 mm : `BORD` = 0,15 mm), dégivreur trop semblable à la pale (photo 4ycod7 : plus noir, reflet doux ; rugosité 0,48 devant, couleur 0,0165).
- 10:44 : `suite_3.json` en file : tablette e6, cales e7, hélice e5 (dernier tour).
